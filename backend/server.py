from dotenv import load_dotenv
from pathlib import Path

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

import os
import asyncio
import base64
import logging
import random
import secrets as _secrets
from datetime import datetime, timezone, timedelta
from typing import List, Optional, Literal, Any, Dict

import bcrypt
import jwt
from bson import ObjectId
from fastapi import FastAPI, APIRouter, HTTPException, Request, Response, Depends
from fastapi.staticfiles import StaticFiles
from motor.motor_asyncio import AsyncIOMotorClient
from pydantic import BaseModel, EmailStr, Field

from starlette.middleware.cors import CORSMiddleware

from game_data import (STARTING_ROSTER, MARKET_FREE_AGENTS, MYSTERY_PACKS,
                       SHARDS_REQUIRED, DEFAULT_BELTS, BUYABLE_BELTS, BELT_TYPE_COST)
import game_engine as eng
from game_engine import (slugify, simulate_match, simulate_promo, apply_billing,
                         advance_stocks, sync_champions, belt_by_id, appearance_fee,
                         show_venue_cost, per_match_cost, MATCHES_REQUIRED_UNLOCK, PPV_INTERVAL,
                         update_momentum, compute_rankings)

# ---------------- Setup ----------------
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

PORTRAITS_DIR = ROOT_DIR / "static" / "portraits"
PORTRAITS_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="Bookerverse API")
api_router = APIRouter(prefix="/api")
JWT_ALGORITHM = "HS256"

SCRIPT_FEE = 3000  # cost to script a match finish


# ---------------- Auth helpers ----------------
def hash_password(p: str) -> str:
    return bcrypt.hashpw(p.encode(), bcrypt.gensalt()).decode()


def verify_password(p: str, h: str) -> bool:
    try: return bcrypt.checkpw(p.encode(), h.encode())
    except Exception: return False


def get_jwt_secret() -> str:
    return os.environ["JWT_SECRET"]


def create_access_token(uid: str, email: str) -> str:
    return jwt.encode(
        {"sub": uid, "email": email, "type": "access",
         "exp": datetime.now(timezone.utc) + timedelta(minutes=60 * 24)},
        get_jwt_secret(), algorithm=JWT_ALGORITHM)


def create_refresh_token(uid: str) -> str:
    return jwt.encode(
        {"sub": uid, "type": "refresh",
         "exp": datetime.now(timezone.utc) + timedelta(days=7)},
        get_jwt_secret(), algorithm=JWT_ALGORITHM)


def set_auth_cookies(response: Response, access: str, refresh: str):
    response.set_cookie("access_token", access, httponly=True, secure=False,
                        samesite="lax", max_age=60 * 60 * 24, path="/")
    response.set_cookie("refresh_token", refresh, httponly=True, secure=False,
                        samesite="lax", max_age=60 * 60 * 24 * 7, path="/")


async def get_current_user(request: Request) -> dict:
    token = request.cookies.get("access_token")
    if not token:
        h = request.headers.get("Authorization", "")
        if h.startswith("Bearer "): token = h[7:]
    if not token: raise HTTPException(401, "Not authenticated")
    try:
        p = jwt.decode(token, get_jwt_secret(), algorithms=[JWT_ALGORITHM])
        if p.get("type") != "access": raise HTTPException(401, "Bad token type")
        user = await db.users.find_one({"_id": ObjectId(p["sub"])})
        if not user: raise HTTPException(401, "User not found")
        user["id"] = str(user.pop("_id"))
        user.pop("password_hash", None)
        return user
    except jwt.ExpiredSignatureError: raise HTTPException(401, "Token expired")
    except jwt.InvalidTokenError: raise HTTPException(401, "Invalid token")


# ---------------- Models ----------------
class RegisterIn(BaseModel):
    email: EmailStr; password: str = Field(min_length=6)
    name: str = Field(min_length=1, max_length=40)
    promotion_name: str = Field(default="My Promotion", max_length=40)

class LoginIn(BaseModel):
    email: EmailStr; password: str

class BookShowIn(BaseModel):
    segments: List[Dict[str, Any]]

class UpgradeIn(BaseModel):
    wrestler_id: str
    stat: Literal["pop", "workrate", "charisma"]

class StockTradeIn(BaseModel):
    wrestler_id: str; shares: int

class ScoutIn(BaseModel):
    wrestler_id: str

class CostumeIn(BaseModel):
    wrestler_id: str; variant_index: int  # -1 = base

class ShopUnlockIn(BaseModel):
    item_type: Literal["costume"]
    target_id: str
    variant_index: Optional[int] = None

class OpenBagIn(BaseModel):
    pack_key: str

class CreateCustomIn(BaseModel):
    name: str = Field(min_length=1, max_length=24)
    archetype: str = Field(min_length=1, max_length=28)
    style: Literal["Powerhouse", "High-Flyer", "Technician", "Showman", "All-Rounder"]
    color: str = Field(default="#7C3AED", max_length=9)

class SignIn(BaseModel):
    wrestler_id: str

class BuyBeltIn(BaseModel):
    key: Optional[str] = None                  # preset belt key
    name: Optional[str] = Field(default=None, max_length=30)  # custom belt name
    type: Optional[Literal["singles", "tag"]] = None


# ---------------- Seed builders ----------------
def _new_wrestler(row, locked=False, source=None, slug_override=None):
    name, archetype, color, pop, work, cha, stock, unlocked, variants = row[:9]
    return {
        "id": _secrets.token_hex(8),
        "slug": slug_override or slugify(name),
        "name": name, "archetype": archetype, "color": color,
        "pop": pop, "workrate": work, "charisma": cha,
        "wins": 0, "losses": 0, "matches": 0,
        "lifetime_rating_sum": 0.0,
        "stock_price": float(stock),
        "base_stock": float(stock),
        "stock_history": [],
        "stock_unlocked": False,
        "is_champion": False, "title": None,
        "scout_cost": int(stock * 150),               # harder to scout
        "matches_required_unlock": MATCHES_REQUIRED_UNLOCK,
        "is_locked": locked,
        "unlock_reason": None,
        "variants": variants,
        "active_variant": -1,
        "owned_variants": [],
        "source": source,                              # None=starter | "market" | "mystery:<key>" | "custom"
        "shards": 0,
        "shards_required": SHARDS_REQUIRED,
        "signing_cost": 0,
        "momentum": 0,
        "rank": 0,
        "rank_score": 0.0,
    }


def _seed_roster():
    roster = [_new_wrestler(r) for r in STARTING_ROSTER]
    for r in MARKET_FREE_AGENTS:
        w = _new_wrestler(r, locked=True, source="market")
        w["signing_cost"] = 5000 + int(r[6] * 200)
        roster.append(w)
    for pack in MYSTERY_PACKS:
        for row in pack["members"]:
            roster.append(_new_wrestler(row, locked=True, source=f"mystery:{pack['key']}"))
    return roster


def _seed_belts(roster):
    name_idx = {w["name"]: w for w in roster}
    belts = []
    for b in DEFAULT_BELTS:
        champ = name_idx.get(b["champ"])
        belts.append({"id": _secrets.token_hex(6), "name": b["name"], "type": b["type"],
                      "holder_ids": [champ["id"]] if champ else [], "contender_id": None})
    return belts


def initial_game_state(uid: str) -> dict:
    roster = _seed_roster()
    belts = _seed_belts(roster)
    state = {
        "user_id": uid,
        "promotion_name": "My Promotion",
        "week": 1,
        "cash": 25000,
        "lifetime_earned": 0,
        "fans": 800,
        "tv_deal_level": 0,
        "tv_deal_income": 0,
        "roster": roster,
        "managers": [],                 # managers removed
        "belts": belts,
        "feuds": {},
        "title_reigns": {},
        "portfolio": {},
        "history": [],
        "pending_show": {"segments": []},
        "achievements": [],
        "achievement_keys": [],
        "stipulations_unlocked": ["Singles", "Tag Team", "Triple Threat", "Steel Cage"],
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    sync_champions(state)
    compute_rankings(state)
    return state


CUSTOM_STYLES = {
    "Powerhouse":  (82, 70, 74),
    "High-Flyer":  (74, 90, 62),
    "Technician":  (70, 92, 64),
    "Showman":     (86, 70, 90),
    "All-Rounder": (78, 78, 78),
}


def _ensure_packs(state) -> bool:
    """Backfill new structures onto existing saves. Returns True if changed."""
    changed = False
    state.setdefault("roster", [])
    state.setdefault("portfolio", {})
    state.setdefault("feuds", {})
    state.setdefault("title_reigns", {})
    if state.get("managers"):
        state["managers"] = []; changed = True
    else:
        state.setdefault("managers", [])
    if "pending_show" not in state or "segments" not in state.get("pending_show", {}):
        state["pending_show"] = {"segments": []}; changed = True

    for w in state["roster"]:
        if "slug" not in w:
            w["slug"] = slugify(w["name"]); changed = True
        for k, v in (("source", None), ("shards", 0), ("shards_required", SHARDS_REQUIRED),
                     ("signing_cost", 0), ("matches_required_unlock", MATCHES_REQUIRED_UNLOCK),
                     ("momentum", 0), ("rank", 0), ("rank_score", 0.0)):
            if k not in w:
                w[k] = v; changed = True

    for belt in state.get("belts", []):
        if "contender_id" not in belt:
            belt["contender_id"] = None; changed = True

    # belts: convert legacy championships dict if present
    if "belts" not in state:
        roster = state["roster"]
        if isinstance(state.get("championships"), dict) and state["championships"]:
            belts = []
            for name, wid in state["championships"].items():
                belts.append({"id": _secrets.token_hex(6), "name": name, "type": "singles",
                              "holder_ids": [wid] if wid else []})
            state["belts"] = belts
        else:
            state["belts"] = _seed_belts(roster)
        state.pop("championships", None)
        changed = True

    have_w = {w["slug"] for w in state["roster"]}
    for r in MARKET_FREE_AGENTS:
        if slugify(r[0]) not in have_w:
            w = _new_wrestler(r, locked=True, source="market")
            w["signing_cost"] = 5000 + int(r[6] * 200)
            state["roster"].append(w); changed = True
    for pack in MYSTERY_PACKS:
        for row in pack["members"]:
            if slugify(row[0]) not in have_w:
                state["roster"].append(_new_wrestler(row, locked=True, source=f"mystery:{pack['key']}"))
                changed = True

    sync_champions(state)
    compute_rankings(state)
    return changed


def _w(state, wid): return next((r for r in state["roster"] if r["id"] == wid), None)


# ---------------- Settle ----------------
def _award(state, key, title, desc):
    if key in state.get("achievement_keys", []): return
    state.setdefault("achievement_keys", []).append(key)
    state.setdefault("achievements", []).append({"week": state["week"], "title": title, "desc": desc, "key": key})


def settle_show(state, match_results, promo_results, used_ids, is_ppv, billing_bonus, scripted_count):
    matches_count = len(match_results)
    total_star = sum(r["star_rating"] for r in match_results)
    promo_star = sum(p["mic_rating"] for p in promo_results)
    promo_fans = sum(p["fan_bump"] for p in promo_results)
    had_title = any(r.get("is_title_match") for r in match_results)

    # REVENUE
    gate = 1500 + matches_count * 800 + int(total_star * 800) + int(state["fans"] * 3) + int(promo_star * 150)
    gate = int(gate * max(0.5, 1 + billing_bonus * 0.06))
    if is_ppv: gate = int(gate * 2.2)
    tv = state.get("tv_deal_income", 0)
    dividends = 0
    for wid, sh in state.get("portfolio", {}).items():
        w = _w(state, wid)
        if w: dividends += int(w["stock_price"] * 0.015 * sh)
    quality_purse = int(billing_bonus * 1500)  # may be negative

    # COSTS
    venue = show_venue_cost(state["fans"], is_ppv)
    match_costs = sum(per_match_cost(r["stipulation"]) for r in match_results)
    appearance = sum(appearance_fee(_w(state, wid)) for wid in used_ids if _w(state, wid))
    script_fees = scripted_count * SCRIPT_FEE
    total_costs = venue + match_costs + appearance + script_fees

    revenue = gate + tv + dividends + max(0, quality_purse)
    penalty = -min(0, quality_purse)
    profit = revenue - total_costs - penalty

    # PPV needs a marquee title match
    ppv_flop = is_ppv and not had_title
    if ppv_flop:
        profit -= 5000

    state["cash"] += profit
    if profit > 0: state["lifetime_earned"] = state.get("lifetime_earned", 0) + profit

    fan_growth = int(total_star * 50 + matches_count * 20 + promo_fans + billing_bonus * 40 - 80)
    if is_ppv and not ppv_flop: fan_growth += 150
    if ppv_flop: fan_growth -= 300
    state["fans"] = max(300, state["fans"] + fan_growth)

    for fans_req, level, income, title in [(5000, 1, 5000, "Local TV Deal"), (15000, 2, 20000, "National TV Deal"), (50000, 3, 75000, "Global Streaming Deal")]:
        if state["fans"] >= fans_req and state["tv_deal_level"] < level:
            state["tv_deal_level"] = level; state["tv_deal_income"] = income
            _award(state, f"tv_{level}", title, f"You crossed {fans_req:,} fans.")

    return {"gate": gate, "tv_income": tv, "dividends": dividends, "venue": venue,
            "match_costs": match_costs, "appearance_fees": appearance, "script_fees": script_fees,
            "quality_purse": quality_purse, "total_revenue": revenue, "total_costs": total_costs,
            "profit": profit, "fan_growth": fan_growth, "is_ppv": is_ppv, "ppv_flop": ppv_flop,
            "billing_bonus": billing_bonus}


# ---------------- Brute force ----------------
async def _record_login_attempt(ident: str, success: bool):
    now = datetime.now(timezone.utc)
    if success:
        await db.login_attempts.delete_many({"identifier": ident}); return
    await db.login_attempts.insert_one({"identifier": ident, "at": now.isoformat()})


async def _is_locked_out(ident: str) -> bool:
    cutoff = (datetime.now(timezone.utc) - timedelta(minutes=15)).isoformat()
    n = await db.login_attempts.count_documents({"identifier": ident, "at": {"$gte": cutoff}})
    return n >= 5


# ---------------- Auth endpoints ----------------
@api_router.post("/auth/register")
async def register(payload: RegisterIn, response: Response):
    email = payload.email.lower()
    if await db.users.find_one({"email": email}):
        raise HTTPException(400, "Email already registered")
    res = await db.users.insert_one({
        "email": email, "password_hash": hash_password(payload.password),
        "name": payload.name, "role": "user",
        "created_at": datetime.now(timezone.utc).isoformat(),
    })
    uid = str(res.inserted_id)
    state = initial_game_state(uid); state["promotion_name"] = payload.promotion_name
    await db.game_states.insert_one(state)
    set_auth_cookies(response, create_access_token(uid, email), create_refresh_token(uid))
    return {"id": uid, "email": email, "name": payload.name}


@api_router.post("/auth/login")
async def login(payload: LoginIn, response: Response, request: Request):
    email = payload.email.lower()
    ident = f"{request.client.host}:{email}"
    if await _is_locked_out(ident):
        raise HTTPException(429, "Too many failed attempts. Try again in 15 minutes.")
    user = await db.users.find_one({"email": email})
    if not user or not verify_password(payload.password, user["password_hash"]):
        await _record_login_attempt(ident, False)
        raise HTTPException(401, "Invalid email or password")
    await _record_login_attempt(ident, True)
    uid = str(user["_id"])
    if not await db.game_states.find_one({"user_id": uid}):
        await db.game_states.insert_one(initial_game_state(uid))
    set_auth_cookies(response, create_access_token(uid, email), create_refresh_token(uid))
    return {"id": uid, "email": email, "name": user.get("name", "Booker")}


@api_router.post("/auth/refresh")
async def refresh(request: Request, response: Response):
    rt = request.cookies.get("refresh_token")
    if not rt: raise HTTPException(401, "No refresh token")
    try:
        p = jwt.decode(rt, get_jwt_secret(), algorithms=[JWT_ALGORITHM])
        if p.get("type") != "refresh": raise HTTPException(401, "Bad token type")
        uid = p["sub"]
        user = await db.users.find_one({"_id": ObjectId(uid)})
        if not user: raise HTTPException(401, "User not found")
        set_auth_cookies(response, create_access_token(uid, user["email"]), create_refresh_token(uid))
        return {"ok": True}
    except jwt.InvalidTokenError:
        raise HTTPException(401, "Invalid refresh token")


@api_router.post("/auth/logout")
async def logout(response: Response, user=Depends(get_current_user)):
    response.delete_cookie("access_token", path="/")
    response.delete_cookie("refresh_token", path="/")
    return {"ok": True}


@api_router.get("/auth/me")
async def me(user=Depends(get_current_user)):
    return {"id": user["id"], "email": user["email"], "name": user.get("name", "Booker")}


# ---------------- Game endpoints ----------------
def _clean(s): s.pop("_id", None); return s


@api_router.get("/game/state")
async def get_state(user=Depends(get_current_user)):
    s = await db.game_states.find_one({"user_id": user["id"]})
    if not s:
        s = initial_game_state(user["id"]); await db.game_states.insert_one(s)
    elif _ensure_packs(s):
        await db.game_states.replace_one({"user_id": user["id"]}, s)
    return _clean(s)


@api_router.get("/shop/packs")
async def list_packs(user=Depends(get_current_user)):
    out = []
    for p in MYSTERY_PACKS:
        members = [{"name": row[0], "slug": slugify(row[0]), "archetype": row[1], "color": row[2]} for row in p["members"]]
        out.append({"key": p["key"], "name": p["name"], "color": p["color"],
                    "blurb": p["blurb"], "cost": p["cost"], "type": p["type"], "members": members})
    return {"packs": out, "shards_required": SHARDS_REQUIRED}


@api_router.get("/shop/belts")
async def list_buyable_belts(user=Depends(get_current_user)):
    return {"presets": BUYABLE_BELTS, "type_cost": BELT_TYPE_COST}


def _next_ppv_week(week):
    return ((week // PPV_INTERVAL) + 1) * PPV_INTERVAL


@api_router.post("/game/book-show")
async def book_show(payload: BookShowIn, user=Depends(get_current_user)):
    s = await db.game_states.find_one({"user_id": user["id"]})
    if not s: raise HTTPException(404, "No game state")
    _ensure_packs(s)
    clean_segments = []
    for seg in payload.segments:
        t = seg.get("type")
        if t == "promo":
            wid = seg.get("wrestler")
            w = _w(s, wid)
            if not w or w["is_locked"]: raise HTTPException(400, "Promo talent not signed.")
            clean_segments.append({"type": "promo", "wrestler": wid,
                                   "topic": seg.get("topic", "Promo"), "target": seg.get("target") or None})
        elif t == "match":
            sides = [seg.get("side_a", []), seg.get("side_b", []), seg.get("side_c", [])]
            for side in sides:
                for wid in side:
                    w = _w(s, wid)
                    if not w: raise HTTPException(400, f"Unknown wrestler {wid}")
                    if w["is_locked"]: raise HTTPException(400, f"{w['name']} is not signed yet.")
            if not seg.get("side_a") or not seg.get("side_b"):
                raise HTTPException(400, "Each match needs both sides filled.")
            belt_id = seg.get("belt_id") or None
            if belt_id:
                belt = belt_by_id(s, belt_id)
                if not belt: raise HTTPException(400, "Unknown championship.")
                need = 2 if belt["type"] == "tag" else 1
                for side in [seg.get("side_a", []), seg.get("side_b", []), seg.get("side_c", [])]:
                    if side and len(side) != need:
                        raise HTTPException(400, f"{belt['name']} ({belt['type']}) needs {need} per side.")
            contender_for = seg.get("contender_for") or None
            if contender_for:
                is_ppv_week = (s["week"] % PPV_INTERVAL == 0)
                if not is_ppv_week:
                    raise HTTPException(400, "#1 Contender matches can only be booked on PPV weeks.")
                cbelt = belt_by_id(s, contender_for)
                if not cbelt: raise HTTPException(400, "Unknown championship for contender match.")
                if belt_id:
                    raise HTTPException(400, "A match can't be both a title match and a #1 contender match.")
            sw = seg.get("scripted_winner")
            n_sides = 3 if seg.get("side_c") else 2
            if sw is not None and not (0 <= sw < n_sides):
                raise HTTPException(400, "Invalid scripted winner.")
            clean_segments.append({"type": "match", "stipulation": seg.get("stipulation", "Singles"),
                                   "side_a": seg.get("side_a", []), "side_b": seg.get("side_b", []),
                                   "side_c": seg.get("side_c", []), "belt_id": belt_id,
                                   "contender_for": contender_for,
                                   "scripted_winner": sw})
        else:
            raise HTTPException(400, "Unknown segment type.")
    if not any(seg["type"] == "match" for seg in clean_segments):
        raise HTTPException(400, "Add at least one match.")
    s["pending_show"] = {"segments": clean_segments}
    await db.game_states.update_one({"user_id": user["id"]}, {"$set": {"pending_show": s["pending_show"]}})
    return _clean(s)


@api_router.post("/game/advance-week")
async def advance_week(user=Depends(get_current_user)):
    s = await db.game_states.find_one({"user_id": user["id"]})
    if not s: raise HTTPException(404, "No game state")
    _ensure_packs(s)
    segments = s.get("pending_show", {}).get("segments", [])
    if not any(seg.get("type") == "match" for seg in segments):
        raise HTTPException(400, "Book at least one match first.")

    used_w = set()
    scripted_count = 0
    for seg in segments:
        if seg["type"] == "match":
            for wid in [*seg["side_a"], *seg["side_b"], *seg.get("side_c", [])]:
                used_w.add(wid)
            if seg.get("scripted_winner") is not None:
                scripted_count += 1
        elif seg["type"] == "promo":
            if seg.get("wrestler"): used_w.add(seg["wrestler"])

    is_ppv = (s["week"] % PPV_INTERVAL == 0)
    ordered_results = []
    match_results = []
    promo_results = []
    for seg in segments:
        if seg["type"] == "match":
            r = simulate_match(s, seg)
            match_results.append(r); ordered_results.append(r)
        else:
            r = simulate_promo(s, seg)
            if r: promo_results.append(r); ordered_results.append(r)

    billing_bonus = apply_billing(match_results)
    payout = settle_show(s, match_results, promo_results, used_w, is_ppv, billing_bonus, scripted_count)
    advance_stocks(s, match_results)

    # tick title reigns for current belt holders
    for belt in s.get("belts", []):
        for wid in belt.get("holder_ids", []):
            s["title_reigns"][wid] = s["title_reigns"].get(wid, 0) + 1
    sync_champions(s)
    update_momentum(s, match_results)
    compute_rankings(s)

    show_record = {"week": s["week"], "is_ppv": is_ppv, "results": ordered_results,
                   "payout": payout, "date": datetime.now(timezone.utc).isoformat()}
    s["history"].insert(0, show_record)
    if len(s["history"]) > 50: s["history"] = s["history"][:50]
    s["week"] += 1
    s["pending_show"] = {"segments": []}
    await db.game_states.replace_one({"user_id": user["id"]}, s)
    return {"state": _clean(s), "show": show_record}


@api_router.post("/game/upgrade")
async def upgrade(payload: UpgradeIn, user=Depends(get_current_user)):
    s = await db.game_states.find_one({"user_id": user["id"]})
    w = _w(s, payload.wrestler_id)
    if not w: raise HTTPException(404, "Wrestler not found")
    if w["is_locked"]: raise HTTPException(400, "Wrestler not signed yet.")
    cur = w[payload.stat]
    if cur >= 99: raise HTTPException(400, "Stat maxed.")
    cost = max(2500, 2500 + (cur - 60) * 400)
    if s["cash"] < cost: raise HTTPException(400, f"Need ${cost:,} cash.")
    s["cash"] -= cost; w[payload.stat] = min(99, cur + 2)
    await db.game_states.replace_one({"user_id": user["id"]}, s)
    return {"state": _clean(s), "cost": cost}


@api_router.post("/game/scout")
async def scout(payload: ScoutIn, user=Depends(get_current_user)):
    s = await db.game_states.find_one({"user_id": user["id"]})
    w = _w(s, payload.wrestler_id)
    if not w: raise HTTPException(404, "Not found")
    if w["is_locked"]: raise HTTPException(400, "Wrestler not signed.")
    if w["stock_unlocked"]: raise HTTPException(400, "Already scouted.")
    cost = w["scout_cost"]
    if s["cash"] < cost: raise HTTPException(400, f"Need ${cost:,} to scout.")
    s["cash"] -= cost; w["stock_unlocked"] = True
    await db.game_states.replace_one({"user_id": user["id"]}, s)
    return {"state": _clean(s)}


@api_router.post("/game/stock-trade")
async def stock_trade(payload: StockTradeIn, user=Depends(get_current_user)):
    s = await db.game_states.find_one({"user_id": user["id"]})
    w = _w(s, payload.wrestler_id)
    if not w: raise HTTPException(404, "Not found")
    if not w["stock_unlocked"]: raise HTTPException(400, "Stock locked. Scout or book this wrestler first.")
    price = w["stock_price"]; portfolio = s.get("portfolio", {})
    owned = portfolio.get(payload.wrestler_id, 0)
    if payload.shares > 0:
        cost = price * payload.shares
        if s["cash"] < cost: raise HTTPException(400, "Not enough cash.")
        s["cash"] -= cost; portfolio[payload.wrestler_id] = owned + payload.shares
    elif payload.shares < 0:
        sell = -payload.shares
        if owned < sell: raise HTTPException(400, "You don't own that many shares.")
        s["cash"] += price * sell; portfolio[payload.wrestler_id] = owned - sell
        if portfolio[payload.wrestler_id] == 0: del portfolio[payload.wrestler_id]
    else: raise HTTPException(400, "Shares must be non-zero.")
    s["portfolio"] = portfolio
    await db.game_states.replace_one({"user_id": user["id"]}, s)
    return {"state": _clean(s)}


@api_router.post("/game/equip-costume")
async def equip_costume(payload: CostumeIn, user=Depends(get_current_user)):
    s = await db.game_states.find_one({"user_id": user["id"]})
    w = _w(s, payload.wrestler_id)
    if not w: raise HTTPException(404, "Not found")
    idx = payload.variant_index
    if idx == -1 or idx in w.get("owned_variants", []):
        w["active_variant"] = idx
        if idx >= 0:
            _enqueue_variant(w, idx)  # make sure the attire art exists
    else:
        raise HTTPException(400, "Costume not owned.")
    await db.game_states.replace_one({"user_id": user["id"]}, s)
    return {"state": _clean(s)}


@api_router.post("/game/shop-buy")
async def shop_buy(payload: ShopUnlockIn, user=Depends(get_current_user)):
    s = await db.game_states.find_one({"user_id": user["id"]})
    w = _w(s, payload.target_id)
    if not w: raise HTTPException(404, "Wrestler not found")
    idx = payload.variant_index
    if idx is None or idx < 0 or idx >= len(w.get("variants", [])):
        raise HTTPException(400, "Invalid costume index.")
    if idx in w.get("owned_variants", []):
        raise HTTPException(400, "Already owned.")
    cost = w["variants"][idx]["unlock_cost"]
    if s["cash"] < cost: raise HTTPException(400, f"Need ${cost:,}.")
    s["cash"] -= cost
    w["owned_variants"] = w.get("owned_variants", []) + [idx]
    _enqueue_variant(w, idx)  # start drawing the new attire right away
    await db.game_states.replace_one({"user_id": user["id"]}, s)
    return {"state": _clean(s)}


@api_router.post("/game/open-bag")
async def open_bag(payload: OpenBagIn, user=Depends(get_current_user)):
    s = await db.game_states.find_one({"user_id": user["id"]})
    if not s: raise HTTPException(404, "No game state")
    _ensure_packs(s)
    pack = next((p for p in MYSTERY_PACKS if p["key"] == payload.pack_key), None)
    if not pack: raise HTTPException(404, "Unknown pack")
    if s["cash"] < pack["cost"]:
        raise HTTPException(400, f"Need ${pack['cost']:,} to open this bag.")
    s["cash"] -= pack["cost"]
    member = random.choice(pack["members"])
    slug = slugify(member[0])
    w = next((r for r in s["roster"] if r["slug"] == slug), None)
    if not w:
        w = _new_wrestler(member, locked=True, source=f"mystery:{pack['key']}"); s["roster"].append(w)
    if not w["is_locked"]:
        shares = 2
        w["stock_unlocked"] = True
        s.setdefault("portfolio", {})[w["id"]] = s["portfolio"].get(w["id"], 0) + shares
        pull = {"type": "shares", "name": w["name"], "slug": w["slug"], "color": w["color"], "shares": shares}
    else:
        w["shards"] += 1
        if w["shards"] >= w["shards_required"]:
            w["is_locked"] = False
            w["stock_unlocked"] = True
            attire = None
            if w.get("variants"):
                w["owned_variants"] = sorted(set(w.get("owned_variants", []) + [0]))
                w["active_variant"] = 0
                attire = w["variants"][0]["name"]
                _enqueue_variant(w, 0)
            pull = {"type": "signed", "name": w["name"], "slug": w["slug"], "color": w["color"], "attire": attire}
        else:
            pull = {"type": "shard", "name": w["name"], "slug": w["slug"], "color": w["color"],
                    "shards": w["shards"], "required": w["shards_required"]}
    await db.game_states.replace_one({"user_id": user["id"]}, s)
    return {"state": _clean(s), "pull": pull}


@api_router.post("/game/sign")
async def sign_wrestler(payload: SignIn, user=Depends(get_current_user)):
    """Sign a market free agent or a custom creation for cash."""
    s = await db.game_states.find_one({"user_id": user["id"]})
    w = _w(s, payload.wrestler_id)
    if not w: raise HTTPException(404, "Not found")
    if not w["is_locked"]: raise HTTPException(400, "Already signed.")
    if w.get("source") not in ("custom", "market"):
        raise HTTPException(400, "This talent can only be earned from mystery bags.")
    cost = w.get("signing_cost", 0)
    if s["cash"] < cost: raise HTTPException(400, f"Need ${cost:,} to sign.")
    s["cash"] -= cost; w["is_locked"] = False; w["stock_unlocked"] = True
    await db.game_states.replace_one({"user_id": user["id"]}, s)
    return {"state": _clean(s)}


@api_router.post("/game/create-custom")
async def create_custom(payload: CreateCustomIn, user=Depends(get_current_user)):
    s = await db.game_states.find_one({"user_id": user["id"]})
    if not s: raise HTTPException(404, "No game state")
    DESIGN_FEE = 5000
    if s["cash"] < DESIGN_FEE:
        raise HTTPException(400, f"Need ${DESIGN_FEE:,} design fee.")
    s["cash"] -= DESIGN_FEE
    pop, work, cha = CUSTOM_STYLES[payload.style]
    wid = _secrets.token_hex(8)
    pslug = f"custom-{wid}"
    row = (payload.name, payload.archetype, payload.color, pop, work, cha, 30, False, [])
    w = _new_wrestler(row, locked=True, source="custom", slug_override=pslug)
    w["id"] = wid
    w["signing_cost"] = 4000 + (pop + work + cha) * 60
    s["roster"].append(w)
    await db.game_states.replace_one({"user_id": user["id"]}, s)
    asyncio.create_task(_gen_one_portrait(payload.name, payload.archetype, payload.color, pslug))
    return {"state": _clean(s), "wrestler_id": wid}


@api_router.post("/game/buy-belt")
async def buy_belt(payload: BuyBeltIn, user=Depends(get_current_user)):
    s = await db.game_states.find_one({"user_id": user["id"]})
    if not s: raise HTTPException(404, "No game state")
    _ensure_packs(s)
    if payload.key:
        preset = next((b for b in BUYABLE_BELTS if b["key"] == payload.key), None)
        if not preset: raise HTTPException(404, "Unknown belt.")
        name, btype, cost = preset["name"], preset["type"], preset["cost"]
    elif payload.name and payload.type:
        name, btype, cost = payload.name.strip(), payload.type, BELT_TYPE_COST[payload.type]
    else:
        raise HTTPException(400, "Pick a preset belt or provide a custom name + type.")
    if any(b["name"].lower() == name.lower() for b in s.get("belts", [])):
        raise HTTPException(400, "You already have that championship.")
    if s["cash"] < cost: raise HTTPException(400, f"Need ${cost:,} for this belt.")
    s["cash"] -= cost
    s.setdefault("belts", []).append({"id": _secrets.token_hex(6), "name": name, "type": btype, "holder_ids": [], "contender_id": None})
    await db.game_states.replace_one({"user_id": user["id"]}, s)
    return {"state": _clean(s)}


@api_router.post("/game/reset")
async def reset_game(user=Depends(get_current_user)):
    fresh = initial_game_state(user["id"])
    await db.game_states.replace_one({"user_id": user["id"]}, fresh, upsert=True)
    return _clean(fresh)


# ---------------- Portrait generation ----------------
PORTRAIT_PROMPT_TEMPLATE = (
    "Saturday morning cartoon trading-card portrait of {name}, "
    "a {archetype} wrestling character. Bold black ink outlines, halftone dots, "
    "vibrant flat comic-book colors, dynamic action pose, head-and-shoulders, "
    "1980s arcade-cabinet style, centered on a {color} background, "
    "high-contrast, no photorealism, no text or words in the image."
)

# in-memory guard so the same image isn't generated twice concurrently
_inflight_portraits: set = set()


def _variant_path(slug: str, idx: int):
    return PORTRAITS_DIR / f"{slug}__v{idx}.png"


async def _gen_one_portrait(name: str, archetype: str, color: str, slug: str):
    out_path = PORTRAITS_DIR / f"{slug}.png"
    key = str(out_path)
    if out_path.exists() or key in _inflight_portraits:
        return
    _inflight_portraits.add(key)
    try:
        from emergentintegrations.llm.chat import LlmChat, UserMessage  # type: ignore
        chat = LlmChat(
            api_key=os.environ["EMERGENT_LLM_KEY"],
            session_id=f"portrait-{slug}",
            system_message="You generate cartoon character portraits as images.",
        )
        chat.with_model("gemini", "gemini-3.1-flash-image-preview").with_params(modalities=["image", "text"])
        prompt = PORTRAIT_PROMPT_TEMPLATE.format(name=name, archetype=archetype, color=color)
        _, images = await chat.send_message_multimodal_response(UserMessage(text=prompt))
        if images:
            data = base64.b64decode(images[0]["data"])
            out_path.write_bytes(data)
            logging.info(f"Saved portrait: {slug}")
    except Exception as e:
        logging.warning(f"Portrait gen failed for {slug}: {e}")
    finally:
        _inflight_portraits.discard(key)


async def _gen_variant_portrait(name: str, archetype: str, color: str, slug: str,
                                idx: int, variant_name: str):
    """Generate an alternate-attire portrait. Prefers image-editing from the base
    portrait so it's the SAME character wearing a different outfit/theme."""
    out_path = _variant_path(slug, idx)
    key = str(out_path)
    if out_path.exists() or key in _inflight_portraits:
        return
    _inflight_portraits.add(key)
    try:
        from emergentintegrations.llm.chat import LlmChat, UserMessage, ImageContent  # type: ignore
        base_path = PORTRAITS_DIR / f"{slug}.png"
        # ensure a base portrait exists first (best reference for consistency)
        if not base_path.exists():
            _inflight_portraits.discard(key)
            await _gen_one_portrait(name, archetype, color, slug)
            _inflight_portraits.add(key)
        chat = LlmChat(
            api_key=os.environ["EMERGENT_LLM_KEY"],
            session_id=f"variant-{slug}-{idx}",
            system_message="You generate cartoon character portraits as images.",
        )
        chat.with_model("gemini", "gemini-3.1-flash-image-preview").with_params(modalities=["image", "text"])
        if base_path.exists():
            b64 = base64.b64encode(base_path.read_bytes()).decode()
            text = (
                f"Redraw THIS SAME wrestling character, but now wearing the "
                f"'{variant_name}' attire / costume / theme. Keep the same face and identity. "
                f"Saturday morning cartoon trading-card style, bold black ink outlines, halftone dots, "
                f"vibrant flat comic-book colors, dynamic action pose, head-and-shoulders, centered on a "
                f"{color} background. Change ONLY the outfit, gear and color theme to clearly match "
                f"'{variant_name}'. High contrast, no photorealism, no text or words in the image."
            )
            msg = UserMessage(text=text, file_contents=[ImageContent(b64)])
        else:
            prompt = PORTRAIT_PROMPT_TEMPLATE.format(
                name=f"{name} in {variant_name} attire", archetype=archetype, color=color)
            msg = UserMessage(text=prompt)
        _, images = await chat.send_message_multimodal_response(msg)
        if images:
            out_path.write_bytes(base64.b64decode(images[0]["data"]))
            logging.info(f"Saved variant portrait: {slug} v{idx} ({variant_name})")
    except Exception as e:
        logging.warning(f"Variant portrait gen failed for {slug} v{idx}: {e}")
    finally:
        _inflight_portraits.discard(key)


def _enqueue_variant(w: dict, idx: int):
    """Kick off background generation of a wrestler's owned attire portrait if missing."""
    if 0 <= idx < len(w.get("variants", [])) and not _variant_path(w["slug"], idx).exists():
        vn = w["variants"][idx].get("name", f"Variant {idx + 1}")
        asyncio.create_task(_gen_variant_portrait(w["name"], w["archetype"], w["color"], w["slug"], idx, vn))


def _all_portrait_rows():
    rows = list(STARTING_ROSTER) + list(MARKET_FREE_AGENTS)
    for pack in MYSTERY_PACKS:
        if pack["type"] == "wrestler":
            rows += list(pack["members"])
    return rows


async def _portrait_worker():
    for row in _all_portrait_rows():
        await _gen_one_portrait(row[0], row[1], row[2], slugify(row[0]))
        await asyncio.sleep(0.5)


@api_router.get("/portraits/status")
async def portraits_status():
    rows = _all_portrait_rows()
    have = sum(1 for r in rows if (PORTRAITS_DIR / f"{slugify(r[0])}.png").exists())
    return {"total": len(rows), "ready": have, "url_prefix": "/api/portraits/img"}


@api_router.get("/game/portrait-status")
async def game_portrait_status(user=Depends(get_current_user)):
    """Readiness of portraits for the signed roster + their owned attires."""
    s = await db.game_states.find_one({"user_id": user["id"]})
    if not s:
        return {"ready": 0, "total": 0, "pending": []}
    total = 0
    ready = 0
    pending = []
    for w in s["roster"]:
        if w.get("is_locked"):
            continue
        total += 1
        if (PORTRAITS_DIR / f"{w['slug']}.png").exists():
            ready += 1
        else:
            pending.append(w["slug"])
        for idx in w.get("owned_variants", []):
            total += 1
            if _variant_path(w["slug"], idx).exists():
                ready += 1
            else:
                pending.append(f"{w['slug']}__v{idx}")
    return {"ready": ready, "total": total, "pending": pending[:40]}


@api_router.post("/game/portraits-ensure")
async def portraits_ensure(user=Depends(get_current_user)):
    """Queue background generation for any missing base/attire portraits on the signed roster."""
    s = await db.game_states.find_one({"user_id": user["id"]})
    if not s:
        raise HTTPException(404, "No game state")
    queued = 0
    for w in s["roster"]:
        if w.get("is_locked"):
            continue
        if not (PORTRAITS_DIR / f"{w['slug']}.png").exists():
            asyncio.create_task(_gen_one_portrait(w["name"], w["archetype"], w["color"], w["slug"]))
            queued += 1
        for idx in w.get("owned_variants", []):
            if not _variant_path(w["slug"], idx).exists():
                _enqueue_variant(w, idx)
                queued += 1
    return {"queued": queued}


app.mount("/api/portraits/img", StaticFiles(directory=str(PORTRAITS_DIR)), name="portraits")


# ---------------- Startup ----------------
@app.on_event("startup")
async def startup_event():
    await db.users.create_index("email", unique=True)
    await db.game_states.create_index("user_id", unique=True)
    await db.login_attempts.create_index([("identifier", 1), ("at", -1)])

    admin_email = os.environ.get("ADMIN_EMAIL", "admin@example.com")
    admin_password = os.environ.get("ADMIN_PASSWORD", "admin123")
    existing = await db.users.find_one({"email": admin_email})
    if existing is None:
        await db.users.insert_one({
            "email": admin_email, "password_hash": hash_password(admin_password),
            "name": "Admin", "role": "admin",
            "created_at": datetime.now(timezone.utc).isoformat(),
        })
    elif not verify_password(admin_password, existing["password_hash"]):
        await db.users.update_one({"email": admin_email},
                                  {"$set": {"password_hash": hash_password(admin_password)}})

    asyncio.create_task(_portrait_worker())


@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()


app.include_router(api_router)

frontend_url = os.environ.get("FRONTEND_URL", "http://localhost:3000")
app.add_middleware(CORSMiddleware, allow_credentials=True,
                   allow_origins=[frontend_url, "http://localhost:3000"],
                   allow_methods=["*"], allow_headers=["*"])

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
