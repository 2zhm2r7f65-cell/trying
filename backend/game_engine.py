"""Bookerverse simulation engine: matches, promos, chemistry, feuds, billing, payouts."""
import re
import random
from collections import Counter

from game_data import (CHEMISTRY, TAG_TEAMS, INJURY_RISK, INJURY_TABLE,
                       OBJECTIVE_POOL)

PPV_INTERVAL = 4          # every 4th week is a PPV
MATCHES_REQUIRED_UNLOCK = 6  # harder: must book a wrestler 6 times to invest in their stock


def slugify(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def _pair(a: str, b: str):
    return tuple(sorted([a, b]))


def _feud_key(a: str, b: str) -> str:
    return "|".join(sorted([a, b]))


# ---------------- lookups ----------------
def _w(state, wid):
    return next((r for r in state["roster"] if r["id"] == wid), None)


def belt_by_id(state, bid):
    return next((b for b in state.get("belts", []) if b["id"] == bid), None)


def faction_of(state, wid):
    for f in state.get("factions", []):
        if wid in f.get("member_ids", []):
            return f
    return None


def _morale_factor(ws):
    """Average morale of a side -> small score swing (neutral at 60)."""
    if not ws:
        return 0.0
    avg_m = sum(w.get("morale", 60) for w in ws) / len(ws)
    return (avg_m - 60) / 10.0 * 1.6


def _faction_synergy(state, ws):
    """If a side has 2+ members of the same faction, they fight as one."""
    fids = [f["id"] for f in (faction_of(state, w["id"]) for w in ws) if f]
    if not fids:
        return 0.0, None
    fid, count = Counter(fids).most_common(1)[0]
    if count >= 2:
        fac = next((f for f in state.get("factions", []) if f["id"] == fid), None)
        return 3.2, (fac["name"] if fac else "Stable")
    return 0.0, None


def effective_stats(w: dict):
    pop, work, cha = w["pop"], w["workrate"], w["charisma"]
    idx = w.get("active_variant", -1)
    if 0 <= idx < len(w.get("variants", [])):
        v = w["variants"][idx]
        pop += v.get("pop_bonus", 0); work += v.get("work_bonus", 0); cha += v.get("charisma_bonus", 0)
    return max(1, pop), max(1, work), max(1, cha)


def appearance_fee(w):
    base = max(500, int(w["stock_price"] * 8))
    if w.get("is_champion"):
        base = int(base * 1.6)
    return base


def show_venue_cost(fans: int, is_ppv: bool) -> int:
    base = 2000 + int(fans * 2.5)
    return int(base * 2.4) if is_ppv else base


def per_match_cost(stip: str) -> int:
    return {"Singles": 1200, "Tag Team": 1800, "Triple Threat": 2200,
            "Title Match": 2500, "Steel Cage": 3500}.get(stip, 1500)


# ---------------- chemistry / tags / feuds ----------------
def _tag_synergy(side_ws):
    """Bonus if a side contains a known tag team."""
    slugs = [w["slug"] for w in side_ws]
    best = None
    for i in range(len(slugs)):
        for j in range(i + 1, len(slugs)):
            t = TAG_TEAMS.get(_pair(slugs[i], slugs[j]))
            if t and (best is None or t["bonus"] > best["bonus"]):
                best = t
    return best  # dict {label,bonus} or None


def _chemistry_between(side_wrestlers):
    """Best chemistry across opposing sides (sums positives, picks strongest)."""
    best = None
    for i in range(len(side_wrestlers)):
        for j in range(i + 1, len(side_wrestlers)):
            for a in side_wrestlers[i]:
                for b in side_wrestlers[j]:
                    c = CHEMISTRY.get(_pair(a["slug"], b["slug"]))
                    if c and (best is None or abs(c["bonus"]) > abs(best["bonus"])):
                        best = c
    return best


def _feud_bonus(state, side_wrestlers):
    """Returns (heat_bonus, label, primary_pair) for the top opposing pair's accumulated heat."""
    if len(side_wrestlers) < 2 or not side_wrestlers[0] or not side_wrestlers[1]:
        return 0.0, None, None
    a, b = side_wrestlers[0][0], side_wrestlers[1][0]
    key = _feud_key(a["slug"], b["slug"])
    heat = state.get("feuds", {}).get(key, 0)
    bonus = min(1.0, heat * 0.12)  # caps at +1.0 star with sustained feuds
    label = f"{a['name']} vs {b['name']} (Heat {heat})" if heat >= 2 else None
    return bonus, label, (a, b, key)


# ---------------- match simulation ----------------
def simulate_match(state, seg):
    sides_ids = [seg["side_a"], seg["side_b"]] + ([seg["side_c"]] if seg.get("side_c") else [])
    side_wrestlers = []
    side_scores = []
    for side in sides_ids:
        ws = [w for w in (_w(state, wid) for wid in side) if w]
        side_wrestlers.append(ws)
        if not ws:
            side_scores.append(0); continue
        stats = [effective_stats(w) for w in ws]
        avg = sum(p + wr + c for p, wr, c in stats) / (3 * len(stats))
        tag = _tag_synergy(ws)
        if tag:
            avg += tag["bonus"] * 6
        side_scores.append(avg + random.uniform(-12, 12))

    # winner (scripted finish overrides)
    scripted = seg.get("scripted_winner")
    if scripted is not None and 0 <= scripted < len(side_wrestlers) and side_wrestlers[scripted]:
        winner_idx = scripted
    else:
        winner_idx = side_scores.index(max(side_scores))
    winner_side = side_wrestlers[winner_idx]
    loser_sides = [s for i, s in enumerate(side_wrestlers) if i != winner_idx]

    all_ws = [w for s in side_wrestlers for w in s]
    avg_pop = sum(effective_stats(w)[0] for w in all_ws) / max(1, len(all_ws))
    avg_w = sum(effective_stats(w)[1] for w in all_ws) / max(1, len(all_ws))
    avg_c = sum(effective_stats(w)[2] for w in all_ws) / max(1, len(all_ws))

    chem = _chemistry_between(side_wrestlers)
    tag_a = _tag_synergy(side_wrestlers[0]) if side_wrestlers else None
    tag_b = _tag_synergy(side_wrestlers[1]) if len(side_wrestlers) > 1 else None
    feud_bonus, feud_label, feud_pair = _feud_bonus(state, side_wrestlers)

    base_q = (avg_w * 0.7 + avg_c * 0.3) / 20.0
    base_q += (chem["bonus"] if chem else 0)
    base_q += (tag_a["bonus"] if tag_a else 0) * 0.5 + (tag_b["bonus"] if tag_b else 0) * 0.5
    base_q += feud_bonus
    quality = max(0.5, min(5.0, base_q + random.uniform(-0.5, 0.6)))
    star = round(quality * 2) / 2

    crowd = random.choice([
        "The crowd is on their feet!", "Holy cow chants ring out!",
        "This is awesome! THIS IS AWESOME!", "The roof nearly comes off the building!",
        "Children gasp, adults pump fists.", "Stunned silence — then thunderous applause.",
    ])
    pbp = [f"Bell rings for the {seg['stipulation']} match."]
    if len(side_wrestlers) >= 2 and side_wrestlers[0] and side_wrestlers[1]:
        a, b = side_wrestlers[0][0]["name"], side_wrestlers[1][0]["name"]
        pbp += random.sample([
            f"{a} unloads a flurry of strikes on {b}.",
            f"{b} counters with a vicious suplex!",
            f"{a} climbs the turnbuckle and flies!",
            f"Near fall! The ref counts ONE... TWO... kickout!",
            f"{b} mounts a furious comeback to a roaring pop.",
        ], k=3)
    if chem and chem["bonus"] > 0:
        pbp.append(f"The {chem['label']} history adds white-hot intensity!")
    if feud_label:
        pbp.append(f"This grudge is boiling over — {feud_label}!")
    pbp.append(f"{', '.join(w['name'] for w in winner_side)} pick up the victory!")

    # ---- title transfer ----
    title_transferred = None
    belt = belt_by_id(state, seg.get("belt_id")) if seg.get("belt_id") else None
    if belt:
        winner_ids = [w["id"] for w in winner_side]
        if set(winner_ids) != set(belt.get("holder_ids", [])):
            prev_names = [(_w(state, h)["name"] if _w(state, h) else "?") for h in belt.get("holder_ids", [])]
            belt["holder_ids"] = winner_ids
            state.setdefault("title_reigns", {})
            for wid in winner_ids:
                state["title_reigns"][wid] = 0
            title_transferred = {"title": belt["name"], "from": ", ".join(prev_names) or "Vacant",
                                 "to": ", ".join(w["name"] for w in winner_side)}

    # ---- #1 contender match: winner earns a guaranteed shot + momentum ----
    contender_set = None
    cfor_id = seg.get("contender_for") or None
    cbelt = belt_by_id(state, cfor_id) if cfor_id else None
    if cbelt and winner_side:
        new_contender = winner_side[0]
        cbelt["contender_id"] = new_contender["id"]
        for w in winner_side:
            w["momentum"] = min(25, w.get("momentum", 0) + 6)
        contender_set = {"belt": cbelt["name"], "wrestler": new_contender["name"]}
        pbp.append(f"{new_contender['name']} is now the #1 CONTENDER for the {cbelt['name']}!")

    # ---- records + stock unlock progress ----
    for w in winner_side:
        w["wins"] += 1; w["matches"] += 1; w["lifetime_rating_sum"] += star
        if not w["stock_unlocked"] and w["matches"] >= w.get("matches_required_unlock", MATCHES_REQUIRED_UNLOCK):
            w["stock_unlocked"] = True
    for s in loser_sides:
        for w in s:
            w["losses"] += 1; w["matches"] += 1; w["lifetime_rating_sum"] += star
            if not w["stock_unlocked"] and w["matches"] >= w.get("matches_required_unlock", MATCHES_REQUIRED_UNLOCK):
                w["stock_unlocked"] = True

    # ---- feud heat grows between primary opponents ----
    if feud_pair:
        _, _, key = feud_pair
        state.setdefault("feuds", {})
        state["feuds"][key] = min(8, state["feuds"].get(key, 0) + 1)

    return {
        "type": "match",
        "stipulation": seg["stipulation"],
        "is_title_match": bool(belt),
        "belt_name": belt["name"] if belt else None,
        "scripted": scripted is not None,
        "participants": [[w["id"] for w in s] for s in side_wrestlers],
        "participant_names": [[w["name"] for w in s] for s in side_wrestlers],
        "winner_ids": [w["id"] for w in winner_side],
        "winner_names": [w["name"] for w in winner_side],
        "star_rating": star,
        "avg_pop": round(avg_pop, 1),
        "chemistry": chem["label"] if chem else None,
        "tag_team": (tag_a or tag_b or {}).get("label"),
        "feud": feud_label,
        "crowd": crowd, "play_by_play": pbp,
        "title_transferred": title_transferred,
        "is_contender_match": bool(cbelt),
        "contender_for": cbelt["name"] if cbelt else None,
        "new_contender": contender_set,
    }


def simulate_promo(state, seg):
    w = _w(state, seg.get("wrestler"))
    if not w:
        return None
    _, _, cha = effective_stats(w)
    mic = max(0.5, min(5.0, cha / 20.0 + random.uniform(-0.5, 0.6)))
    mic = round(mic * 2) / 2
    target = _w(state, seg.get("target")) if seg.get("target") else None
    lines = [
        f"{w['name']} grabs the mic to a thunderous reaction.",
        random.choice([
            "The promo cuts deep — the arena hangs on every word.",
            "A scathing war of words echoes through the building.",
            "Catchphrase delivered — the crowd erupts!",
        ]),
    ]
    if target:
        lines.append(f"{w['name']} calls out {target['name']}, lighting the fuse on their rivalry!")
        key = _feud_key(w["slug"], target["slug"])
        state.setdefault("feuds", {})
        state["feuds"][key] = min(8, state["feuds"].get(key, 0) + 1)
    fan_bump = int(mic * 12 + 8)
    return {
        "type": "promo",
        "wrestler_name": w["name"],
        "target_name": target["name"] if target else None,
        "topic": seg.get("topic", "Promo"),
        "mic_rating": mic,
        "fan_bump": fan_bump,
        "play_by_play": lines,
    }


# ---------------- billing / placement ----------------
def apply_billing(match_results):
    """Strategic placement: each match has an expected pop for its slot. Returns total bonus."""
    n = len(match_results)
    total = 0.0
    for pos, r in enumerate(match_results):
        expected = 60.0 if n <= 1 else 60.0 + (pos / (n - 1)) * 32.0
        fit = r["avg_pop"] - expected
        bonus = 0.0
        is_main = pos == n - 1
        if is_main:
            if fit >= 0:
                bonus += 0.4
            elif fit < -12:
                bonus -= 0.6
        elif pos == 0 and fit > 18:
            bonus -= 0.15  # wasting a huge star in the opener
        if r["star_rating"] >= 4.5:
            bonus += 0.5
        elif r["star_rating"] >= 4.0:
            bonus += 0.3
        elif r["star_rating"] < 2.0:
            bonus -= 0.4
        r["slot"] = "Main Event" if is_main else ("Opener" if pos == 0 else f"Match {pos + 1}")
        r["billing_fit"] = round(fit, 1)
        r["placement_bonus"] = round(bonus, 2)
        total += bonus
    return round(total, 2)


# ---------------- stocks ----------------
def advance_stocks(state, match_results):
    bumps = {}
    for r in match_results:
        for wid in r["winner_ids"]:
            bumps[wid] = bumps.get(wid, 0) + 4 + (r["star_rating"] - 2.5) * 2
        for side in r["participants"]:
            for wid in side:
                bumps[wid] = bumps.get(wid, 0) + (r["star_rating"] - 2.5) * 1.2
    for w in state["roster"]:
        drift = random.uniform(-2, 2)
        bump = bumps.get(w["id"], -0.8)
        new_p = max(5.0, round(w["stock_price"] + drift + bump, 2))
        w["stock_history"].append({"week": state["week"], "price": w["stock_price"]})
        if len(w["stock_history"]) > 52:
            w["stock_history"] = w["stock_history"][-52:]
        w["stock_price"] = new_p
        if w.get("is_champion") and w["stock_price"] < w["base_stock"] * 1.5:
            w["stock_price"] = round(w["stock_price"] * 1.05, 2)


# ---------------- champions sync ----------------
def sync_champions(state):
    for w in state["roster"]:
        w["is_champion"] = False
        w["title"] = None
    for belt in state.get("belts", []):
        for wid in belt.get("holder_ids", []):
            w = _w(state, wid)
            if w:
                w["is_champion"] = True
                w["title"] = belt["name"]


# ---------------- rankings & momentum ----------------
def update_momentum(state, match_results):
    """Track recent form: wins build momentum, losses sap it, everything decays toward 0."""
    winners, losers = set(), set()
    for r in match_results:
        wids = set(r.get("winner_ids", []))
        winners |= wids
        for side in r.get("participants", []):
            for wid in side:
                if wid not in wids:
                    losers.add(wid)
    for w in state["roster"]:
        m = w.get("momentum", 0)
        if w["id"] in winners:
            m += 3
        elif w["id"] in losers:
            m -= 2
        if m > 0:
            m -= 1
        elif m < 0:
            m += 1
        w["momentum"] = max(-15, min(25, m))


def ranking_score(w):
    matches = w.get("matches", 0)
    wins = w.get("wins", 0)
    losses = w.get("losses", 0)
    win_pct = (wins / matches) if matches else 0.0
    avg = (w.get("lifetime_rating_sum", 0) / matches) if matches else 0.0
    score = (wins - losses) * 4 + win_pct * 25 + w.get("momentum", 0) * 3 + avg * 8
    if w.get("is_champion"):
        score += 20
    return score


def compute_rankings(state):
    """Assign a 1-based rank to every signed wrestler by record + momentum + form."""
    signed = [w for w in state["roster"] if not w.get("is_locked")]
    signed.sort(key=ranking_score, reverse=True)
    for i, w in enumerate(signed):
        w["rank"] = i + 1
        w["rank_score"] = round(ranking_score(w), 1)
    for w in state["roster"]:
        if w.get("is_locked"):
            w["rank"] = 0
            w["rank_score"] = 0.0
