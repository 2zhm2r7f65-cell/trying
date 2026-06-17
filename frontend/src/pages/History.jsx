import { useState } from "react";
import { useGame } from "@/context/GameContext";
import MatchResult from "@/components/MatchResult";

export default function History() {
  const { state } = useGame();
  const [open, setOpen] = useState(null);

  if (!state) return null;

  const history = state.history || [];

  return (
    <div className="max-w-6xl mx-auto px-4 py-6 space-y-5">
      <h1 className="font-display text-5xl tracking-widest">THE ARCHIVE</h1>
      <p className="font-hand text-base">Every show, every result, forever on the record.</p>

      {history.length === 0 && (
        <div className="bv-panel p-6 text-center font-hand text-lg">
          No shows in the books yet. Go book one!
        </div>
      )}

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {history.map((s) => {
          const matches = s.results.filter((r) => r.type !== "promo");
          const totalStars = matches.reduce((sum, r) => sum + r.star_rating, 0);
          const avg = matches.length ? (totalStars / matches.length).toFixed(2) : "—";
          return (
            <button
              key={s.week}
              onClick={() => setOpen(s)}
              data-testid={`history-card-${s.week}`}
              className="bv-panel-sm p-4 text-left hover:bv-shadow-hover transition-transform"
            >
              <div className="flex items-center justify-between">
                <div className="font-display text-3xl leading-none tracking-wider">WK {s.week}</div>
                {s.is_ppv && <span className="burst" style={{ fontSize: "0.6rem", padding: "2px 6px" }}>PPV</span>}
              </div>
              <div className="border-b-[3px] border-black my-2" />
              <div className="font-mono text-xs space-y-1">
                <div>Matches: <b>{matches.length}</b></div>
                <div>Avg Rating: <b>{avg} ★</b></div>
                <div>Gate: <b>${s.payout.gate.toLocaleString()}</b></div>
                <div>Profit: <b className={s.payout.profit >= 0 ? "stock-up" : "stock-down"}>{s.payout.profit >= 0 ? "+" : ""}${s.payout.profit.toLocaleString()}</b></div>
                <div>Fan Δ: <b>{s.payout.fan_growth >= 0 ? "+" : ""}{s.payout.fan_growth}</b></div>
              </div>
              {s.results.some((r) => r.title_transferred) && (
                <div className="mt-2 burst" style={{ fontSize: "0.7rem", padding: "2px 6px" }}>
                  TITLE CHANGE!
                </div>
              )}
            </button>
          );
        })}
      </div>

      <MatchResult show={open} onClose={() => setOpen(null)} />
    </div>
  );
}
