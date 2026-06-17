# Bookerverse Upgrade Plan (plan.md)

## 1) Objectives
- Add **deeper gameplay loops**: injuries, contracts + morale, factions/stables, weekly objectives, and a draft.
- Deliver **real AI portraits for all wrestlers**, including **custom-created** wrestlers.
- Make **alternate attires visually distinct** (equipping an attire changes the portrait shown).
- Preserve all existing systems (booking, promos, belts, PPV cadence, shop/gacha, stocks, history) and keep the **retro comic** UX.

---

## 2) Implementation Steps

### Phase 1 — Core POC: “Portraits + Attire Visual Change” (must be rock-solid)
**Why this is the core:** If portraits/attire visuals don’t reliably generate + display, the upgrade feels broken.

**User stories**
1. As a user, I want every wrestler card to show a real portrait (not initials) so the roster feels alive.
2. As a user, I want equipping an alternate attire to instantly change the wrestler’s portrait.
3. As a user, I want my created wrestler to generate a portrait automatically.
4. As a user, I want portrait generation to be queued/cached so the game stays fast.
5. As a user, I want a clear progress/status indicator for portrait generation.

**Backend (POC scope)**
- Add portrait keys/paths:
  - Base portrait: `portraits/{slug}.png`
  - Variant portrait: `portraits/{slug}__v{idx}.png` (idx = 0..n-1)
- Extend portrait generation function to accept optional `variant_name` and incorporate into prompt.
- Add endpoint(s):
  - `POST /api/portraits/generate-all` (admin-only or protected) → enqueue missing base + variant portraits.
  - `GET /api/portraits/status` (already exists) → expand to include variants readiness.
- Ensure worker doesn’t spam: simple throttling + “already exists” checks.

**Frontend (POC scope)**
- Update `WrestlerCard` to render portrait image if present:
  - Base uses `/api/portraits/img/{slug}.png`
  - If `active_variant>=0` use `/api/portraits/img/{slug}__v{active_variant}.png`
  - Fallback to initials if 404.
- Add small “Generating…” badge on cards if portrait missing.

**POC validation**
- Create custom wrestler → portrait appears.
- Equip variant on an existing wrestler with variants → portrait changes.
- Run `generate-all` → readiness increases to 100%.

**Web research task (best practice check)**
- Confirm safe prompt patterns for consistent “same character, different attire” results; decide whether to:
  - regenerate from text only, or
  - use image-editing mode (reference base portrait) for variants (preferred if consistent).

---

### Phase 2 — V1 App Development: “Portrait System + Attires fully integrated”
**User stories**
1. As a user, I want the Shop to preview attire portraits so I know what I’m buying.
2. As a user, I want a one-click “Generate missing portraits” so I don’t manage files manually.
3. As a user, I want roster cards to load quickly and not block on image generation.
4. As a user, I want my created wrestler to show up with portrait everywhere (roster, booking, shop).
5. As a user, I want attire equip to reflect immediately across all pages.

**Backend**
- Implement portrait generation queue semantics (lightweight):
  - Add `state.portrait_jobs` or DB collection `portrait_jobs` with status (queued/running/done/failed).
  - Store failure reason (truncated) and last_attempt.
- Add a single endpoint `POST /api/portraits/ensure` that:
  - checks all roster members + their variants,
  - enqueues missing images,
  - returns counts.
- Update `create-custom` flow:
  - generate base portrait (already) + optionally generate variant 0 if exists.
- Update `equip-costume`:
  - if variant portrait missing, enqueue generation for that variant.

**Frontend**
- `Roster` + `Stocks` + `Dashboard Top Movers` use portrait-backed cards.
- `Shop`:
  - variant preview carousel (base + owned + buyable).
  - show if variant portrait is generating.
- Add a small “Portraits” panel (Dashboard or Settings modal) showing global progress.

**Phase-end testing**
- Run one full end-to-end test pass (register → state → shop buy attire → equip → book show → advance week) and verify portraits render.

---

### Phase 3 — Deeper Gameplay (Backend-first)
**User stories**
1. As a user, I want injuries to affect booking so roster decisions matter.
2. As a user, I want contracts to create recurring costs and renewal decisions.
3. As a user, I want morale to react to wins/losses, titles, and being left off shows.
4. As a user, I want factions to give bonuses and help me book cohesive cards.
5. As a user, I want weekly objectives to guide my decisions and reward planning.

**Data model changes (with backfill via `_ensure_packs`)**
- Wrestler:
  - `injury`: `{ status: "healthy"|"injured", weeks_left:int, severity:"minor"|"major" }`
  - `contract`: `{ weeks_left:int, weekly_pay:int, signed_week:int }`
  - `morale`: 0-100, default 60
  - `faction_id`: optional
- State:
  - `factions`: list of `{id,name,color,member_ids,bonus_type}`
  - `objectives`: current week objective set + completion flags
  - `draft`: `{season_year, phase, pool_ids, picks}` (simple seasonal cadence)

**Engine changes**
- Injury risk applied in `simulate_match`:
  - chance based on stipulation + workrate + existing wear.
  - injured wrestlers blocked from booking.
- Advance-week tick:
  - decrement injury weeks.
  - decrement contract weeks; auto-warning for expiring.
  - apply weekly payroll.
  - morale drift + modifiers (win/title/main event boosts; not booked penalty).
- Objectives generator:
  - 2–3 weekly goals (e.g., “Book a title match”, “Feature a faction”, “Hit 4★ main event”).
  - rewards: cash/fans/temporary buff.
- Draft:
  - simple “offseason” every N weeks or at week 52.
  - draft adds new locked talent to market or grants signing discounts.

**Phase-end testing**
- Add backend unit tests for injury/contract ticks and booking validation.
- Run end-to-end test pass via testing agent.

---

### Phase 4 — Deeper Gameplay UI/UX
**User stories**
1. As a user, I want clear injury indicators when booking matches.
2. As a user, I want a contracts view that shows payroll + renewal deadlines.
3. As a user, I want morale visible on roster cards and details.
4. As a user, I want to create/manage factions and see their bonuses.
5. As a user, I want a weekly objectives panel with progress tracking.

**Frontend pages/components**
- Booking screen:
  - disable injured wrestlers; show tooltip.
  - show morale + faction icon.
- New pages:
  - **Factions** (create/edit/add/remove members)
  - **Contracts** (expiry list, renew button)
  - **Objectives** (weekly checklist + rewards)
  - **Draft** (guided flow when active)
- Dashboard bento panels:
  - Objectives progress
  - Injury report
  - Payroll + morale trend

**Phase-end testing**
- End-to-end tests covering injury blocking, payroll deduction, morale changes, faction bonuses.

---

## 3) Next Actions (Immediate)
1. Implement Phase 1 portrait variant naming + prompt updates + 404 fallback logic.
2. Add `POST /api/portraits/ensure` + expand `/portraits/status` to count variants.
3. Update `WrestlerCard` to display portrait images and switch based on `active_variant`.
4. Run POC tests: create custom → generate; equip attire → portrait changes.
5. After POC passes, proceed to Phase 2 (Shop previews + global progress UI).

---

## 4) Success Criteria
- **Portrait coverage:** 100% of roster wrestlers have base portraits; 100% of owned attires have variant portraits.
- **Attire visuals:** equipping an attire reliably changes the displayed portrait within one refresh cycle.
- **Custom creations:** every created wrestler generates and displays a portrait automatically.
- **Gameplay depth:** injuries/contracts/morale/factions/objectives/draft all affect decisions and are visible in UI.
- **No regressions:** existing booking, promos, belts, stocks, shop, history remain functional; end-to-end tests pass.
