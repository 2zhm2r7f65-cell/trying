import { motion, AnimatePresence } from "framer-motion";
import { Star, Trophy } from "lucide-react";

function Stars({ rating }) {
  const full = Math.floor(rating);
  const half = rating - full >= 0.5;
  const cells = [];
  for (let i = 0; i < 5; i++) {
    let fill = "white";
    if (i < full) fill = "var(--bv-yellow)";
    else if (i === full && half) fill = "url(#half)";
    cells.push(
      <svg key={i} viewBox="0 0 24 24" className="w-7 h-7" stroke="#0A0A0A" strokeWidth={2}>
        <defs>
          <linearGradient id="half">
            <stop offset="50%" stopColor="var(--bv-yellow)" />
            <stop offset="50%" stopColor="white" />
          </linearGradient>
        </defs>
        <polygon points="12,2 15.09,8.26 22,9.27 17,14.14 18.18,21.02 12,17.77 5.82,21.02 7,14.14 2,9.27 8.91,8.26" fill={fill} />
      </svg>
    );
  }
  return <div className="flex gap-1">{cells}</div>;
}

export default function MatchResult({ show, onClose }) {
  if (!show) return null;
  return (
    <AnimatePresence>
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        exit={{ opacity: 0 }}
        className="fixed inset-0 z-50 bg-black/60 flex items-center justify-center p-4"
        data-testid="match-results-modal"
      >
        <motion.div
          initial={{ scale: 0.85, y: 30 }}
          animate={{ scale: 1, y: 0 }}
          exit={{ scale: 0.9, opacity: 0 }}
          className="bv-panel max-w-3xl w-full max-h-[90vh] overflow-auto"
        >
          <div className="border-b-4 border-black bg-[var(--bv-red)] text-white px-5 py-3 flex items-center justify-between">
            <h2 className="font-display text-3xl tracking-widest">
              {show.is_ppv ? "PPV MEGA-SHOW" : "SHOW RESULTS"} · WEEK {show.week}
            </h2>
            <button data-testid="close-results" className="bv-btn bv-btn-yellow text-sm" onClick={onClose}>CLOSE</button>
          </div>

          <div className="p-5 space-y-5">
            {show.results.map((r, i) => (
              r.type === "promo" ? (
                <div key={i} className="bv-panel-sm p-4 bg-[var(--bv-blue)] text-white" data-testid={`segment-${i}`}>
                  <div className="flex items-center justify-between border-b-[3px] border-black pb-2 mb-2">
                    <div className="bv-label" style={{ color: "white" }}>PROMO — {(r.topic || "MIC TIME").toUpperCase()}</div>
                    <Stars rating={r.mic_rating} />
                  </div>
                  <div className="font-display text-2xl tracking-wide mb-2">{r.wrestler_name.toUpperCase()}{r.target_name ? ` → ${r.target_name.toUpperCase()}` : ""}</div>
                  <ul className="space-y-1">
                    {r.play_by_play.map((line, idx) => (
                      <li key={idx} className="font-hand text-base">{line}</li>
                    ))}
                  </ul>
                </div>
              ) : (
                <div key={i} className="bv-panel-sm p-4" data-testid={`match-result-${i}`}>
                  <div className="flex items-center justify-between flex-wrap gap-2 border-b-[3px] border-black pb-2 mb-3">
                    <div>
                      <div className="bv-label">
                        {(r.slot || `MATCH ${i + 1}`).toUpperCase()} — {r.stipulation.toUpperCase()}
                        {r.is_title_match ? ` · ${(r.belt_name || "TITLE").toUpperCase()}` : ""}
                        {r.is_contender_match ? ` · #1 CONTENDER` : ""}
                        {r.scripted ? " · SCRIPTED" : ""}
                      </div>
                      <div className="font-display text-2xl tracking-wide">
                        {r.participant_names.map((side, idx) => (
                          <span key={idx}>
                            {side.join(" & ")}
                            {idx < r.participant_names.length - 1 && <span className="text-[var(--bv-red)]"> VS </span>}
                          </span>
                        ))}
                      </div>
                    </div>
                    <Stars rating={r.star_rating} />
                  </div>

                  {(r.chemistry || r.tag_team || r.feud) && (
                    <div className="flex flex-wrap gap-2 mb-2">
                      {r.chemistry && <span className="bv-label bg-[var(--bv-yellow)] border-2 border-black px-2 py-0.5">CHEM: {r.chemistry}</span>}
                      {r.tag_team && <span className="bv-label bg-[var(--bv-green)] text-white border-2 border-black px-2 py-0.5">TAG: {r.tag_team}</span>}
                      {r.feud && <span className="bv-label bg-[var(--bv-red)] text-white border-2 border-black px-2 py-0.5">{r.feud}</span>}
                    </div>
                  )}

                  <ul className="space-y-2 mb-3">
                    {r.play_by_play.map((line, idx) => (
                      <li key={idx} className="border-l-4 border-[var(--bv-red)] pl-3 font-hand text-base">{line}</li>
                    ))}
                  </ul>
                  <div className="flex items-center gap-2 burst" style={{ fontSize: "0.9rem", padding: "4px 10px" }}>
                    {r.crowd}
                  </div>
                  <div className="mt-3 flex items-center gap-2 font-display text-xl flex-wrap">
                    <Trophy size={20} strokeWidth={3} />
                    WINNER: {r.winner_names.join(" & ")}
                    {typeof r.placement_bonus === "number" && (
                      <span className={`bv-label ${r.placement_bonus >= 0 ? "stock-up" : "stock-down"}`}>
                        BILLING {r.placement_bonus >= 0 ? "+" : ""}{r.placement_bonus}
                      </span>
                    )}
                  </div>
                  {r.title_transferred && (
                    <div className="mt-2 bg-[var(--bv-yellow)] border-4 border-black p-2 font-display text-xl tracking-wider">
                      {r.title_transferred.title.toUpperCase()}: {r.title_transferred.from} → {r.title_transferred.to}
                    </div>
                  )}
                  {r.new_contender && (
                    <div className="mt-2 bg-[var(--bv-red)] text-white border-4 border-black p-2 font-display text-xl tracking-wider" data-testid={`contender-result-${i}`}>
                      #1 CONTENDER: {r.new_contender.wrestler.toUpperCase()} → {r.new_contender.belt.toUpperCase()}
                    </div>
                  )}
                </div>
              )
            ))}

            <div className="bv-panel-sm p-4 bg-[var(--bv-yellow)]">
              <div className="font-display text-2xl tracking-wide mb-2">PAYDAY{show.payout.ppv_flop ? " · PPV FLOP!" : ""}</div>
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 font-mono text-sm">
                <Kv k="Gate" v={`$${show.payout.gate.toLocaleString()}`} />
                <Kv k="Costs" v={`$${(show.payout.total_costs || 0).toLocaleString()}`} />
                <Kv k="Profit" v={`${show.payout.profit >= 0 ? "+" : ""}$${show.payout.profit.toLocaleString()}`} />
                <Kv k="Fan Δ" v={`${show.payout.fan_growth >= 0 ? "+" : ""}${show.payout.fan_growth}`} />
              </div>
            </div>
          </div>
        </motion.div>
      </motion.div>
    </AnimatePresence>
  );
}

function Kv({ k, v }) {
  return (
    <div className="bv-panel-sm bg-[var(--bv-cream)] px-3 py-2">
      <div className="bv-label">{k}</div>
      <div className="font-bold">{v}</div>
    </div>
  );
}
