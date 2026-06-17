import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { useGame } from "@/context/GameContext";
import { toast } from "sonner";
import { Sparkles, Shirt, Trophy, Package, Wand2, Check, X, Award } from "lucide-react";
import Portrait from "@/components/Portrait";

const BACKEND = process.env.REACT_APP_BACKEND_URL;
const STYLES = ["Powerhouse", "High-Flyer", "Technician", "Showman", "All-Rounder"];
const COLORS = ["#7C3AED", "#DC2626", "#0EA5E9", "#16A34A", "#FBBF24", "#0A0A0A", "#BE185D", "#B45309"];

function initials(name) {
  return name.split(" ").filter(Boolean).slice(0, 2).map((p) => p[0]).join("").toUpperCase();
}

export default function Shop() {
  const { state, packs, shardsRequired, buyableBelts, openBag, createCustom, signWrestler, buyBelt, shopBuy, equipCostume } = useGame();
  const [reveal, setReveal] = useState(null);
  const [busyPack, setBusyPack] = useState(null);
  const [cw, setCw] = useState({ name: "", archetype: "", style: "All-Rounder", color: "#7C3AED" });
  const [creating, setCreating] = useState(false);
  const [customBelt, setCustomBelt] = useState({ name: "", type: "singles" });

  if (!state) return null;

  const rosterBySlug = Object.fromEntries(state.roster.map((w) => [w.slug, w]));

  const marketAgents = state.roster.filter((w) => w.source === "market" && w.is_locked);
  const creations = state.roster.filter((w) => w.source === "custom");
  const variantOwners = state.roster.filter((w) => !w.is_locked && (w.variants || []).length > 0);

  const memberStatus = (pack, member) => {
    const entry = rosterBySlug[member.slug];
    if (!entry) return { signed: false, shards: 0 };
    return { signed: !entry.is_locked, shards: entry.shards || 0 };
  };

  const onSign = async (w) => {
    const r = await signWrestler(w.id);
    if (r.ok) toast.success(`Signed ${w.name}!`);
    else toast.error(r.error);
  };
  const onBuyBelt = async (payload, label) => {
    const r = await buyBelt(payload);
    if (r.ok) toast.success(`${label} added to your promotion!`);
    else toast.error(r.error);
  };

  const onOpen = async (pack) => {
    if (busyPack) return;
    setBusyPack(pack.key);
    const r = await openBag(pack.key);
    setBusyPack(null);
    if (r.ok) setReveal({ ...r.pull, packName: pack.name, packType: pack.type });
    else toast.error(r.error);
  };

  const onCreate = async () => {
    if (!cw.name.trim() || !cw.archetype.trim()) { toast.error("Give your wrestler a name and gimmick."); return; }
    setCreating(true);
    const r = await createCustom(cw);
    setCreating(false);
    if (r.ok) {
      toast.success(`${cw.name} designed! Portrait is being drawn — sign them below.`);
      setCw({ name: "", archetype: "", style: "All-Rounder", color: "#7C3AED" });
    } else toast.error(r.error);
  };

  return (
    <div className="max-w-6xl mx-auto px-4 py-6 space-y-8">
      <div>
        <h1 className="font-display text-5xl tracking-widest">THE SHOP</h1>
        <p className="font-hand text-base">Crack mystery bags, design your own stars, sign free agents, and buy championships.</p>
      </div>

      {/* ---------------- MYSTERY BAGS ---------------- */}
      <section className="bv-panel p-5">
        <div className="flex items-center gap-2 border-b-4 border-black pb-2 mb-4">
          <Package strokeWidth={3} />
          <h2 className="font-display text-3xl tracking-wider">MYSTERY BAGS</h2>
          <span className="bv-label ml-auto">Collect {shardsRequired} of a star to SIGN them</span>
        </div>
        <p className="font-hand text-sm mb-4">
          Each bag pulls one random member. Land {shardsRequired} shards of the same star to sign them — and they arrive
          with a bonus attire free. Pull someone you already own and it converts to free stock shares.
        </p>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {packs.map((p) => {
            const signed = p.members.filter((m) => memberStatus(p, m).signed).length;
            const afford = state.cash >= p.cost;
            return (
              <div key={p.key} className="bv-panel-sm overflow-hidden" data-testid={`pack-${p.key}`}>
                <div className="p-3 text-white relative" style={{ background: p.color }}>
                  <div className="absolute inset-0 bv-halftone-strong opacity-25" />
                  <div className="relative">
                    <div className="font-display text-2xl tracking-wide leading-none" style={{ textShadow: "2px 2px 0 #000" }}>{p.name}</div>
                    <div className="font-hand text-xs mt-1">{p.blurb}</div>
                  </div>
                </div>
                <div className="p-3 bg-[var(--bv-cream)] space-y-2">
                  <div className="flex flex-wrap gap-1">
                    {p.members.map((m) => {
                      const st = memberStatus(p, m);
                      const bg = st.signed ? "var(--bv-green)" : st.shards > 0 ? "var(--bv-yellow)" : "#fff";
                      const color = st.signed ? "#fff" : "#0A0A0A";
                      return (
                        <span key={m.slug} title={`${m.name}${st.signed ? " — SIGNED" : ` — ${st.shards}/${shardsRequired}`}`}
                          className="font-mono text-[10px] font-bold border-2 border-black px-1 py-0.5"
                          style={{ background: bg, color }}>
                          {initials(m.name)}{!st.signed && st.shards > 0 ? ` ${st.shards}/${shardsRequired}` : ""}
                        </span>
                      );
                    })}
                  </div>
                  <div className="flex items-center justify-between">
                    <span className="bv-label">SIGNED {signed}/{p.members.length}</span>
                    <button
                      data-testid={`open-bag-${p.key}`}
                      disabled={!afford || busyPack === p.key}
                      onClick={() => onOpen(p)}
                      className={`bv-btn text-xs ${afford ? "bv-btn-red" : "bv-btn-cream"}`}
                    >
                      {busyPack === p.key ? "OPENING…" : `OPEN — $${p.cost.toLocaleString()}`}
                    </button>
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      </section>

      {/* ---------------- CUSTOM WRESTLER LAB ---------------- */}
      <section className="bv-panel p-5">
        <div className="flex items-center gap-2 border-b-4 border-black pb-2 mb-4">
          <Wand2 strokeWidth={3} />
          <h2 className="font-display text-3xl tracking-wider">CUSTOM WRESTLER LAB</h2>
          <span className="bv-label ml-auto">Design fee $5,000</span>
        </div>
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
          <div className="space-y-3">
            <div>
              <div className="bv-label mb-1">RING NAME</div>
              <input data-testid="custom-name" className="bv-input" maxLength={24} placeholder="e.g. Atomic Ace"
                value={cw.name} onChange={(e) => setCw({ ...cw, name: e.target.value })} />
            </div>
            <div>
              <div className="bv-label mb-1">GIMMICK / ARCHETYPE</div>
              <input data-testid="custom-archetype" className="bv-input" maxLength={28} placeholder="e.g. Neon Brawler"
                value={cw.archetype} onChange={(e) => setCw({ ...cw, archetype: e.target.value })} />
            </div>
            <div>
              <div className="bv-label mb-1">STYLE</div>
              <select data-testid="custom-style" className="bv-input" value={cw.style}
                onChange={(e) => setCw({ ...cw, style: e.target.value })}>
                {STYLES.map((s) => <option key={s} value={s}>{s}</option>)}
              </select>
            </div>
            <div>
              <div className="bv-label mb-1">CARD COLOR</div>
              <div className="flex flex-wrap gap-2">
                {COLORS.map((c) => (
                  <button key={c} data-testid={`custom-color-${c}`} onClick={() => setCw({ ...cw, color: c })}
                    className="w-8 h-8 border-[3px] border-black"
                    style={{ background: c, outline: cw.color === c ? "3px solid var(--bv-red)" : "none", outlineOffset: "2px" }} />
                ))}
              </div>
            </div>
            <button data-testid="create-custom-btn" onClick={onCreate} disabled={creating || state.cash < 5000}
              className={`bv-btn text-sm ${state.cash >= 5000 ? "bv-btn-green" : "bv-btn-cream"}`}>
              {creating ? "DESIGNING…" : "CREATE — $5,000"}
            </button>
          </div>

          <div>
            <div className="bv-label mb-2">YOUR CREATIONS</div>
            {creations.length === 0 ? (
              <p className="font-hand text-sm">No custom stars yet. Design one to add them as a free agent.</p>
            ) : (
              <div className="space-y-2">
                {creations.map((w) => (
                  <div key={w.id} className="bv-panel-sm p-2 flex items-center gap-3" data-testid={`creation-${w.id}`}>
                    <div className="w-11 h-11 border-[3px] border-black overflow-hidden relative flex items-center justify-center font-display text-lg text-white" style={{ background: w.color, textShadow: "1px 1px 0 #000" }}>
                      <img src={`${BACKEND}/api/portraits/img/${w.slug}.png`} alt={w.name}
                        onError={(e) => { e.currentTarget.style.display = "none"; }}
                        className="absolute inset-0 w-full h-full object-cover" />
                      <span className="relative">{initials(w.name)}</span>
                    </div>
                    <div className="flex-1 min-w-0">
                      <div className="font-display text-lg leading-none truncate">{w.name.toUpperCase()}</div>
                      <div className="font-mono text-[11px]">{w.pop}P {w.workrate}W {w.charisma}C · {w.archetype}</div>
                    </div>
                    {w.is_locked ? (
                      <button data-testid={`sign-custom-${w.id}`}
                        disabled={state.cash < w.signing_cost}
                        onClick={async () => { const r = await signWrestler(w.id); if (r.ok) toast.success(`Signed ${w.name}!`); else toast.error(r.error); }}
                        className={`bv-btn text-xs ${state.cash >= w.signing_cost ? "bv-btn-red" : "bv-btn-cream"}`}>
                        SIGN ${w.signing_cost.toLocaleString()}
                      </button>
                    ) : (
                      <span className="bv-label flex items-center gap-1 text-[var(--bv-green-dark,#15803D)]"><Check size={14} strokeWidth={3} /> SIGNED</span>
                    )}
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      </section>

      {/* ---------------- Free Agent Market ---------------- */}
      <section className="bv-panel p-5">
        <div className="flex items-center gap-2 border-b-4 border-black pb-2 mb-4">
          <Sparkles strokeWidth={3} />
          <h2 className="font-display text-3xl tracking-wider">FREE AGENT MARKET</h2>
          <span className="bv-label ml-auto">Sign instantly for cash</span>
        </div>
        {marketAgents.length === 0 ? (
          <p className="font-hand">Every free agent has been signed! Crack mystery bags for more talent.</p>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
            {marketAgents.map((w) => {
              const afford = state.cash >= w.signing_cost;
              return (
                <div key={w.id} className="bv-panel-sm p-3 flex items-center gap-3" data-testid={`market-${w.id}`}>
                  <div className="w-12 h-12 border-[3px] border-black overflow-hidden relative flex items-center justify-center font-display text-lg text-white shrink-0" style={{ background: w.color, textShadow: "1px 1px 0 #000" }}>
                    <img src={`${BACKEND}/api/portraits/img/${w.slug}.png`} alt={w.name} onError={(e) => { e.currentTarget.style.display = "none"; }} className="absolute inset-0 w-full h-full object-cover" />
                    <span className="relative">{initials(w.name)}</span>
                  </div>
                  <div className="flex-1 min-w-0">
                    <div className="font-display text-lg leading-none truncate">{w.name.toUpperCase()}</div>
                    <div className="font-mono text-[11px]">{w.pop}P {w.workrate}W {w.charisma}C</div>
                  </div>
                  <button data-testid={`sign-market-${w.id}`} disabled={!afford} onClick={() => onSign(w)} className={`bv-btn text-xs ${afford ? "bv-btn-red" : "bv-btn-cream"}`}>
                    ${w.signing_cost.toLocaleString()}
                  </button>
                </div>
              );
            })}
          </div>
        )}
      </section>

      {/* ---------------- Championships store ---------------- */}
      <section className="bv-panel p-5">
        <div className="flex items-center gap-2 border-b-4 border-black pb-2 mb-4">
          <Award strokeWidth={3} />
          <h2 className="font-display text-3xl tracking-wider">CHAMPIONSHIPS</h2>
        </div>
        <p className="font-hand text-sm mb-3">Add belts to defend on your card. New belts start vacant — book a match for them to crown a champion.</p>
        <div className="flex flex-wrap gap-2 mb-4">
          {(state.belts || []).map((b) => (
            <span key={b.id} className="bv-label bg-[var(--bv-yellow)] border-2 border-black px-2 py-1" data-testid={`owned-belt-${b.id}`}>
              🏆 {b.name}{b.type === "tag" ? " (TAG)" : ""}
            </span>
          ))}
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
          {(buyableBelts.presets || []).filter((p) => !(state.belts || []).some((b) => b.name.toLowerCase() === p.name.toLowerCase())).map((p) => {
            const afford = state.cash >= p.cost;
            return (
              <div key={p.key} className="bv-panel-sm p-3 flex items-center gap-3" data-testid={`buy-belt-${p.key}`}>
                <Trophy size={20} strokeWidth={3} />
                <div className="flex-1">
                  <div className="font-display text-lg leading-none">{p.name.toUpperCase()}</div>
                  <div className="bv-label">{p.type}</div>
                </div>
                <button data-testid={`buy-belt-btn-${p.key}`} disabled={!afford} onClick={() => onBuyBelt({ key: p.key }, p.name)} className={`bv-btn text-xs ${afford ? "bv-btn-green" : "bv-btn-cream"}`}>
                  ${p.cost.toLocaleString()}
                </button>
              </div>
            );
          })}
        </div>
        <div className="mt-4 bv-panel-sm bg-[var(--bv-cream)] p-3">
          <div className="bv-label mb-2">CREATE A CUSTOM BELT</div>
          <div className="flex flex-wrap items-end gap-2">
            <input data-testid="custom-belt-name" className="bv-input max-w-[220px]" maxLength={30} placeholder="e.g. Super Bowl Belt"
              value={customBelt.name} onChange={(e) => setCustomBelt({ ...customBelt, name: e.target.value })} />
            <select data-testid="custom-belt-type" className="bv-input max-w-[140px]" value={customBelt.type} onChange={(e) => setCustomBelt({ ...customBelt, type: e.target.value })}>
              <option value="singles">Singles</option>
              <option value="tag">Tag Team</option>
            </select>
            <button data-testid="create-belt-btn"
              onClick={() => { if (!customBelt.name.trim()) { toast.error("Name your belt."); return; } onBuyBelt({ name: customBelt.name, type: customBelt.type }, customBelt.name); setCustomBelt({ name: "", type: "singles" }); }}
              className="bv-btn bv-btn-red text-xs">
              CREATE — ${ (buyableBelts.type_cost?.[customBelt.type] || 0).toLocaleString() }
            </button>
          </div>
        </div>
      </section>

      {/* ---------------- Costumes ---------------- */}
      <section className="bv-panel p-5">
        <div className="flex items-center gap-2 border-b-4 border-black pb-2 mb-4">
          <Shirt strokeWidth={3} />
          <h2 className="font-display text-3xl tracking-wider">COSTUME VARIANTS</h2>
          <span className="bv-label ml-auto">Each attire is hand-drawn by AI</span>
        </div>
        <p className="font-hand text-sm mb-4">
          Unlock alternate attires to <b>change a wrestler&apos;s look</b> and tweak their stats. Buying or equipping an attire
          starts drawing a brand-new portrait — give it a few seconds, then it appears on their card everywhere.
        </p>
        {variantOwners.length === 0 ? (
          <p className="font-hand">No signed wrestlers with alternate attires yet. Sign stars that have costume variants!</p>
        ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {variantOwners.map((w) => (
            <div key={w.id} className="bv-panel-sm p-3" data-testid={`shop-variants-${w.id}`}>
              <div className="flex items-center gap-2 mb-3">
                <div className="w-10 h-10 border-[3px] border-black overflow-hidden relative flex items-center justify-center font-display text-base text-white" style={{ background: w.color, textShadow: "1px 1px 0 #000" }}>
                  <Portrait slug={w.slug} variantIdx={-1} alt={w.name} className="absolute inset-0 w-full h-full object-cover" />
                  <span className="relative">{initials(w.name)}</span>
                </div>
                <div className="font-display text-xl leading-none">{w.name.toUpperCase()}</div>
              </div>
              <div className="grid grid-cols-2 sm:grid-cols-3 gap-2">
                {/* Base look tile */}
                <AttireTile
                  w={w} idx={-1} title="Base Look" equipped={w.active_variant === -1} owned
                  onEquip={async () => { const r = await equipCostume(w.id, -1); if (r.ok) toast.success("Equipped base look"); }}
                />
                {w.variants.map((v, idx) => {
                  const owned = (w.owned_variants || []).includes(idx);
                  const equipped = w.active_variant === idx;
                  return (
                    <AttireTile
                      key={idx} w={w} idx={idx} title={v.name} variant={v}
                      owned={owned} equipped={equipped}
                      onEquip={async () => { const r = await equipCostume(w.id, idx); if (r.ok) toast.success(`Equipped ${v.name} — drawing it now!`); }}
                      onBuy={async () => { const r = await shopBuy(w.id, idx); if (r.ok) toast.success(`Unlocked ${v.name}! Portrait incoming…`); else toast.error(r.error); }}
                    />
                  );
                })}
              </div>
            </div>
          ))}
        </div>
        )}
      </section>

      {/* ---------------- Gacha reveal modal ---------------- */}
      <AnimatePresence>
        {reveal && <BagReveal pull={reveal} shardsRequired={shardsRequired} onClose={() => setReveal(null)} />}
      </AnimatePresence>
    </div>
  );
}

function AttireTile({ w, idx, title, variant, owned, equipped, onEquip, onBuy }) {
  return (
    <div className="border-[3px] border-black bg-[var(--bv-cream)] flex flex-col" data-testid={`attire-tile-${w.id}-${idx}`}>
      <div className="relative aspect-square overflow-hidden flex items-center justify-center" style={{ background: w.color }}>
        <div className="absolute inset-0 bv-halftone-strong opacity-30" />
        {owned ? (
          <Portrait slug={w.slug} variantIdx={idx} alt={title} className="absolute inset-0 w-full h-full object-cover" />
        ) : null}
        <span className="relative font-display text-2xl text-white" style={{ textShadow: "2px 2px 0 #000", opacity: owned ? 0.15 : 0.55 }}>
          {w.name.split(" ").filter(Boolean).slice(0, 2).map((p) => p[0]).join("").toUpperCase()}
        </span>
        {!owned && (
          <span className="absolute bottom-1 left-1 right-1 burst text-center" style={{ fontSize: "0.6rem", padding: "1px 4px", transform: "rotate(0deg)" }}>LOCKED</span>
        )}
        {equipped && (
          <span className="absolute top-1 right-1 bg-[var(--bv-green)] text-white border-2 border-black px-1 text-[9px] font-bold uppercase tracking-wide">ON</span>
        )}
      </div>
      <div className="p-1.5 flex-1 flex flex-col gap-1">
        <div className="font-bold text-[11px] leading-tight truncate" title={title}>{title}</div>
        {variant && (
          <div className="font-mono text-[9px] leading-none">
            +{variant.pop_bonus}P +{variant.work_bonus}W {variant.charisma_bonus >= 0 ? "+" : ""}{variant.charisma_bonus}C
          </div>
        )}
        {owned ? (
          <button
            data-testid={idx === -1 ? `equip-base-${w.id}` : `equip-variant-${w.id}-${idx}`}
            onClick={onEquip}
            disabled={equipped}
            className={`bv-btn text-[10px] mt-auto ${equipped ? "bv-btn-green" : "bv-btn-cream"}`}
            style={{ padding: "0.25rem 0.4rem", fontSize: "0.65rem" }}
          >
            {equipped ? "EQUIPPED" : "EQUIP"}
          </button>
        ) : (
          <button
            data-testid={`buy-variant-${w.id}-${idx}`}
            onClick={onBuy}
            className="bv-btn bv-btn-red text-[10px] mt-auto"
            style={{ padding: "0.25rem 0.4rem", fontSize: "0.65rem" }}
          >
            {variant && variant.unlock_cost > 0 ? `$${variant.unlock_cost.toLocaleString()}` : "FREE"}
          </button>
        )}
      </div>
    </div>
  );
}

function BagReveal({ pull, shardsRequired, onClose }) {
  const headline = {
    signed: "NEW SIGNING!",
    shard: "GOT A SHARD!",
    shares: "DUPLICATE → STOCK!",
    rebate: "MANAGER REBATE!",
  }[pull.type] || "PULL!";

  return (
    <motion.div
      className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/70"
      initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}
      onClick={onClose} data-testid="bag-reveal"
    >
      <motion.div
        className="bv-panel max-w-sm w-full p-6 text-center relative"
        initial={{ scale: 0.6, rotate: -6 }} animate={{ scale: 1, rotate: 0 }} exit={{ scale: 0.6, opacity: 0 }}
        transition={{ type: "spring", stiffness: 240, damping: 16 }}
        onClick={(e) => e.stopPropagation()}
      >
        <button data-testid="bag-reveal-close" onClick={onClose} className="absolute -top-3 -right-3 bv-btn bv-btn-ink p-1">
          <X size={16} strokeWidth={3} />
        </button>
        <div className="burst inline-block mb-3" style={{ fontSize: "1.1rem", padding: "4px 12px", transform: "rotate(-4deg)" }}>
          {headline}
        </div>
        <div className="w-28 h-28 mx-auto border-[3px] border-black overflow-hidden relative flex items-center justify-center font-display text-4xl text-white" style={{ background: pull.color || "#7C3AED", textShadow: "2px 2px 0 #000" }}>
          {pull.slug && (
            <img src={`${BACKEND}/api/portraits/img/${pull.slug}.png`} alt={pull.name}
              onError={(e) => { e.currentTarget.style.display = "none"; }}
              className="absolute inset-0 w-full h-full object-cover" />
          )}
          <span className="relative">{initials(pull.name)}</span>
        </div>
        <div className="font-display text-3xl tracking-wide mt-3">{pull.name.toUpperCase()}</div>

        {pull.type === "signed" && (
          <p className="font-hand text-sm mt-2">
            Signed to your roster!{pull.attire ? ` Free attire unlocked: ${pull.attire}.` : ""}
          </p>
        )}
        {pull.type === "shard" && (
          <p className="font-hand text-sm mt-2">Progress: <b>{pull.shards}/{pull.required || shardsRequired}</b> shards. Keep pulling to sign them!</p>
        )}
        {pull.type === "shares" && (
          <p className="font-hand text-sm mt-2">Already on your roster — converted into <b>+{pull.shares} stock shares</b>.</p>
        )}
        {pull.type === "rebate" && (
          <p className="font-hand text-sm mt-2">Already hired — refunded <b>+${pull.rebate.toLocaleString()}</b>.</p>
        )}
        <button onClick={onClose} className="bv-btn bv-btn-yellow text-sm mt-4">NICE!</button>
      </motion.div>
    </motion.div>
  );
}
