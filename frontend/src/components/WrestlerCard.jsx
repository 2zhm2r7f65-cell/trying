import { useState, useMemo } from "react";
import { motion } from "framer-motion";
import { Star, TrendingUp, TrendingDown, Trophy } from "lucide-react";
import Portrait from "@/components/Portrait";

function initials(name) {
  return name
    .split(" ")
    .filter(Boolean)
    .slice(0, 2)
    .map((p) => p[0])
    .join("")
    .toUpperCase();
}

export default function WrestlerCard({ w, onFlip, compact = false, badge, testIdPrefix = "wrestler-card" }) {
  const [flipped, setFlipped] = useState(false);
  const avg = useMemo(() => (w.matches > 0 ? (w.lifetime_rating_sum / w.matches).toFixed(2) : "—"), [w]);
  const prev = w.stock_history?.[w.stock_history.length - 1]?.price ?? w.stock_price;
  const delta = w.stock_price - prev;

  const handleFlip = () => {
    setFlipped((s) => !s);
    onFlip && onFlip(w);
  };

  return (
    <div
      className={`perspective ${compact ? "w-full" : "w-full"}`}
      style={{ aspectRatio: "2.5/3.5" }}
      data-testid={`${testIdPrefix}-${w.id}`}
    >
      <motion.div
        className="relative w-full h-full preserve-3d"
        animate={{ rotateY: flipped ? 180 : 0 }}
        transition={{ duration: 0.55, type: "spring", stiffness: 200, damping: 22 }}
        onClick={handleFlip}
        role="button"
        tabIndex={0}
        onKeyDown={(e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); handleFlip(); } }}
      >
        {/* FRONT */}
        <div className="absolute inset-0 backface-hidden bv-panel-sm flex flex-col cursor-pointer">
          <div className="px-2 py-1 flex items-center justify-between border-b-[3px] border-black bg-[var(--bv-yellow)]">
            <span className="font-display text-base sm:text-lg leading-none">{w.name.toUpperCase()}</span>
            {w.is_champion && (
              <span className="bv-label flex items-center gap-1"><Trophy size={12} strokeWidth={3} /> CHAMP</span>
            )}
          </div>
          <div className="flex-1 relative overflow-hidden flex items-center justify-center" style={{ background: w.color }}>
            <div className="absolute inset-0 bv-halftone-strong opacity-30" />
            <Portrait
              slug={w.slug}
              variantIdx={w.active_variant}
              alt={w.name}
              className="absolute inset-0 w-full h-full object-cover"
            />
            <div className="absolute inset-0 flex items-center justify-center pointer-events-none">
              <span
                className="font-display text-white"
                style={{
                  fontSize: compact ? "4rem" : "5.5rem",
                  textShadow: "4px 4px 0 #0A0A0A",
                  letterSpacing: "0.1em",
                  WebkitTextStroke: "2px #0A0A0A",
                  opacity: 0.18,
                }}
              >
                {initials(w.name)}
              </span>
            </div>
            {w.is_locked && (
              <div className="absolute inset-0 bg-black/70 flex flex-col items-center justify-center text-white text-center p-2">
                <span className="font-display text-3xl">LOCKED</span>
                <span className="font-hand text-xs mt-1">{w.unlock_reason || "Unlock in the shop"}</span>
              </div>
            )}
            {!w.is_locked && w.rank > 0 && (
              <div className="absolute top-1 left-1 bg-black text-white border-2 border-white font-display text-sm leading-none px-1.5 py-0.5" style={{ boxShadow: "2px 2px 0 0 rgba(0,0,0,0.5)" }} title={`Ranked #${w.rank}`}>
                #{w.rank}
              </div>
            )}
            {badge && (
              <div className="absolute top-1 right-1 burst" style={{ fontSize: "0.7rem", padding: "2px 6px", transform: "rotate(-8deg)" }}>
                {badge}
              </div>
            )}
          </div>
          <div className="px-2 py-1 flex items-center justify-between border-t-[3px] border-black bg-[var(--bv-cream)]">
            <span className="bv-label">{w.archetype}</span>
            <span className="font-mono text-xs font-bold flex items-center gap-1">
              ${w.stock_price.toFixed(2)}
              {delta > 0 ? <TrendingUp size={12} className="stock-up" strokeWidth={3} /> : delta < 0 ? <TrendingDown size={12} className="stock-down" strokeWidth={3} /> : null}
            </span>
          </div>
        </div>

        {/* BACK */}
        <div className="absolute inset-0 backface-hidden rotate-y-180 bv-panel-sm flex flex-col cursor-pointer" style={{ background: "var(--bv-yellow)" }}>
          <div className="px-2 py-1 border-b-[3px] border-black bg-black text-white">
            <span className="font-display text-base leading-none">{w.name.toUpperCase()}</span>
          </div>
          <div className="flex-1 p-3 flex flex-col gap-1 font-mono text-xs">
            <StatRow label="POP" v={w.pop} />
            <StatRow label="WORK" v={w.workrate} />
            <StatRow label="CHARM" v={w.charisma} />
            <div className="border-t-[3px] border-black my-1" />
            <Row label="W/L" v={`${w.wins}–${w.losses}`} />
            <Row label="MATCHES" v={w.matches} />
            <Row label="AVG ★" v={<span className="inline-flex items-center gap-1">{avg} <Star size={10} strokeWidth={3} /></span>} />
            <Row label="STOCK" v={`$${w.stock_price.toFixed(2)}`} />
            {w.title && <Row label="HOLDS" v={w.title} />}
          </div>
        </div>
      </motion.div>
    </div>
  );
}

function StatRow({ label, v }) {
  const pct = Math.max(0, Math.min(100, v));
  return (
    <div className="flex items-center gap-2">
      <span className="bv-label w-14">{label}</span>
      <div className="flex-1 h-3 border-2 border-black bg-white relative overflow-hidden">
        <div className="h-full bg-[var(--bv-red)]" style={{ width: `${pct}%` }} />
      </div>
      <span className="font-bold w-7 text-right">{v}</span>
    </div>
  );
}

function Row({ label, v }) {
  return (
    <div className="flex items-center justify-between">
      <span className="bv-label">{label}</span>
      <span className="font-bold">{v}</span>
    </div>
  );
}
