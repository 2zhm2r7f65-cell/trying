import { useMemo } from "react";
import { useGame } from "@/context/GameContext";
import Portrait from "@/components/Portrait";
import { Trophy, TrendingUp, TrendingDown, Minus, Crown, Swords } from "lucide-react";

function initials(name) {
  return name.split(" ").filter(Boolean).slice(0, 2).map((p) => p[0]).join("").toUpperCase();
}

function Momentum({ v }) {
  if (v > 0) return <span className="stock-up inline-flex items-center gap-0.5 font-bold"><TrendingUp size={14} strokeWidth={3} />{v}</span>;
  if (v < 0) return <span className="stock-down inline-flex items-center gap-0.5 font-bold"><TrendingDown size={14} strokeWidth={3} />{v}</span>;
  return <span className="inline-flex items-center gap-0.5 opacity-60"><Minus size={14} strokeWidth={3} />0</span>;
}

export default function Rankings() {
  const { state } = useGame();

  const { ranked, contenderIds } = useMemo(() => {
    if (!state) return { ranked: [], contenderIds: {} };
    const cset = {};
    (state.belts || []).forEach((b) => { if (b.contender_id) cset[b.contender_id] = b.name; });
    const list = state.roster
      .filter((w) => !w.is_locked)
      .sort((a, b) => (a.rank || 999) - (b.rank || 999));
    return { ranked: list, contenderIds: cset };
  }, [state]);

  if (!state) return null;

  const podium = ranked.slice(0, 3);
  const rest = ranked.slice(3, 20);
  const podiumOrder = [podium[1], podium[0], podium[2]].filter(Boolean); // 2nd, 1st, 3rd
  const heights = { 1: "h-40", 2: "h-28", 3: "h-20" };
  const medalBg = { 1: "var(--bv-yellow)", 2: "#D1D5DB", 3: "#B45309" };

  return (
    <div className="max-w-6xl mx-auto px-4 py-6 space-y-6">
      <div>
        <h1 className="font-display text-5xl tracking-widest">THE RANKINGS</h1>
        <p className="font-hand text-base">
          Power rankings driven by your win/loss record and recent momentum. Climb the board and earn title shots —
          win a <b>#1 Contender</b> match at a PPV to lock in a guaranteed challenge.
        </p>
      </div>

      {/* Podium */}
      {podium.length >= 1 && (
        <div className="bv-panel p-5">
          <div className="flex items-end justify-center gap-4">
            {podiumOrder.map((w) => {
              const rank = w.rank;
              return (
                <div key={w.id} className="flex flex-col items-center" style={{ width: "30%", maxWidth: 200 }} data-testid={`podium-${rank}`}>
                  <div className="relative w-20 h-20 sm:w-24 sm:h-24 border-4 border-black overflow-hidden flex items-center justify-center font-display text-3xl text-white mb-2" style={{ background: w.color, textShadow: "2px 2px 0 #000" }}>
                    <span className="absolute">{initials(w.name)}</span>
                    <Portrait slug={w.slug} variantIdx={w.active_variant} alt={w.name} className="absolute inset-0 w-full h-full object-cover" />
                  </div>
                  <div className="font-display text-lg leading-none text-center">{w.name.toUpperCase()}</div>
                  <div className="flex items-center gap-1 mt-1">
                    {w.is_champion && <Crown size={14} strokeWidth={3} className="text-[var(--bv-yellow)]" style={{ filter: "drop-shadow(1px 1px 0 #000)" }} />}
                    {contenderIds[w.id] && <Swords size={14} strokeWidth={3} className="text-[var(--bv-red)]" />}
                  </div>
                  <div className={`w-full ${heights[rank]} border-4 border-black mt-2 flex items-center justify-center font-display text-5xl`} style={{ background: medalBg[rank] }}>
                    #{rank}
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      )}

      {/* Full table */}
      <div className="bv-panel p-0 overflow-hidden">
        <div className="bg-black text-white px-4 py-2 font-display text-2xl tracking-widest flex items-center gap-2">
          <Trophy strokeWidth={3} /> TOP 20
        </div>
        <div className="divide-y-[3px] divide-black">
          {[...podium, ...rest].map((w) => {
            const avg = w.matches > 0 ? (w.lifetime_rating_sum / w.matches).toFixed(2) : "—";
            return (
              <div key={w.id} className="flex items-center gap-3 px-3 py-2 hover:bg-[var(--bv-yellow)]/30" data-testid={`rank-row-${w.id}`}>
                <div className="font-display text-2xl w-10 text-center shrink-0">#{w.rank}</div>
                <div className="relative w-11 h-11 border-[3px] border-black overflow-hidden flex items-center justify-center font-display text-base text-white shrink-0" style={{ background: w.color, textShadow: "1px 1px 0 #000" }}>
                  <span className="absolute">{initials(w.name)}</span>
                  <Portrait slug={w.slug} variantIdx={w.active_variant} alt={w.name} className="absolute inset-0 w-full h-full object-cover" />
                </div>
                <div className="flex-1 min-w-0">
                  <div className="font-display text-lg leading-none truncate flex items-center gap-2">
                    {w.name.toUpperCase()}
                    {w.is_champion && <span className="bv-label bg-[var(--bv-yellow)] border-2 border-black px-1">CHAMP</span>}
                    {contenderIds[w.id] && <span className="bv-label bg-[var(--bv-red)] text-white border-2 border-black px-1">#1 CONT.</span>}
                  </div>
                  <div className="bv-label">{w.archetype}</div>
                </div>
                <div className="hidden sm:block font-mono text-xs w-20 text-right">{w.wins}–{w.losses}</div>
                <div className="hidden md:block font-mono text-xs w-16 text-right">{avg}★</div>
                <div className="font-mono text-xs w-16 text-right"><Momentum v={w.momentum || 0} /></div>
                <div className="font-mono font-bold text-sm w-14 text-right">{Math.round(w.rank_score || 0)}</div>
              </div>
            );
          })}
          {ranked.length === 0 && <div className="p-6 font-hand text-center">No signed wrestlers yet.</div>}
        </div>
      </div>
    </div>
  );
}
