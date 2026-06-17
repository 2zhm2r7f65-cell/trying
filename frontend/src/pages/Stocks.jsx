import { useState, useMemo } from "react";
import { useGame } from "@/context/GameContext";
import { toast } from "sonner";
import { TrendingUp, TrendingDown, ArrowUpRight, ArrowDownRight } from "lucide-react";
import { LineChart, Line, ResponsiveContainer, YAxis } from "recharts";

export default function Stocks() {
  const { state, trade, scout } = useGame();
  const [shares, setShares] = useState({});
  const portfolio = state?.portfolio || {};

  const sorted = useMemo(() => {
    if (!state) return [];
    return [...state.roster]
      .filter((w) => !w.is_locked || !w.source)
      .sort((a, b) => b.stock_price - a.stock_price);
  }, [state]);

  const portfolioValue = useMemo(() => {
    if (!state) return 0;
    return Object.entries(portfolio).reduce((sum, [wid, s]) => {
      const w = state.roster.find((r) => r.id === wid);
      return sum + (w ? w.stock_price * s : 0);
    }, 0);
  }, [state, portfolio]);

  if (!state) return null;

  const doTrade = async (w, qty) => {
    if (!qty || qty === 0) return;
    const res = await trade(w.id, qty);
    if (res.ok) {
      toast.success(`${qty > 0 ? "Bought" : "Sold"} ${Math.abs(qty)} shares of ${w.name}`);
      setShares({ ...shares, [w.id]: 1 });
    } else {
      toast.error(res.error);
    }
  };

  return (
    <div className="max-w-7xl mx-auto px-4 py-6 space-y-5">
      <div className="flex items-end justify-between flex-wrap gap-3">
        <div>
          <h1 className="font-display text-5xl tracking-widest">STOCK MARKET</h1>
          <p className="font-hand text-base">Buy low, sell high. Earn 2% weekly dividends.</p>
        </div>
        <div className="bv-panel-sm bg-[var(--bv-green)] text-white p-3" data-testid="portfolio-value">
          <div className="bv-label" style={{ color: "white" }}>PORTFOLIO</div>
          <div className="font-display text-3xl leading-none">${portfolioValue.toLocaleString(undefined, { maximumFractionDigits: 0 })}</div>
        </div>
      </div>

      <div className="grid grid-cols-1 gap-3">
        {sorted.map((w) => {
          const owned = portfolio[w.id] || 0;
          const prev = w.stock_history?.[w.stock_history.length - 1]?.price ?? w.stock_price;
          const delta = w.stock_price - prev;
          const up = delta >= 0;
          const qty = shares[w.id] || 1;
          const data = (w.stock_history || []).slice(-12).map((p, idx) => ({ x: idx, y: p.price }));
          data.push({ x: data.length, y: w.stock_price });

          return (
            <div key={w.id} className="bv-panel-sm p-3 flex flex-wrap items-center gap-4" data-testid={`stock-row-${w.id}`}>
              <div className="font-display text-xl leading-none w-12 h-12 border-[3px] border-black flex items-center justify-center" style={{ background: w.color, color: "white", textShadow: "1px 1px 0 #000" }}>
                {w.name.split(" ").map(s => s[0]).join("").slice(0, 2)}
              </div>
              <div className="flex-1 min-w-[150px]">
                <div className="font-display text-xl leading-none">{w.name.toUpperCase()}</div>
                <div className="bv-label">{w.archetype}</div>
              </div>
              <div className="w-28 h-10">
                <ResponsiveContainer>
                  <LineChart data={data}>
                    <YAxis hide domain={["dataMin - 5", "dataMax + 5"]} />
                    <Line type="monotone" dataKey="y" stroke={up ? "var(--bv-up)" : "var(--bv-down)"} strokeWidth={3} dot={false} />
                  </LineChart>
                </ResponsiveContainer>
              </div>
              <div className="font-mono font-bold w-24 text-right">
                <div>${w.stock_price.toFixed(2)}</div>
                <div className={`text-xs ${up ? "stock-up" : "stock-down"} flex items-center justify-end gap-1`}>
                  {up ? <TrendingUp size={12} strokeWidth={3} /> : <TrendingDown size={12} strokeWidth={3} />}
                  {up ? "+" : ""}{delta.toFixed(2)}
                </div>
              </div>
              <div className="bv-label w-20 text-right">Held: <b>{owned}</b></div>
              <div className="flex items-center gap-1">
                {w.is_locked ? (
                  <span className="bv-label">NOT SIGNED</span>
                ) : !w.stock_unlocked ? (
                  <button
                    data-testid={`scout-${w.id}`}
                    onClick={async () => {
                      const r = await scout(w.id);
                      if (r.ok) toast.success(`Scouted ${w.name}!`);
                      else toast.error(r.error);
                    }}
                    className="bv-btn bv-btn-blue text-xs"
                  >
                    SCOUT ${w.scout_cost.toLocaleString()}
                  </button>
                ) : (
                  <>
                    <input
                      data-testid={`shares-input-${w.id}`}
                      type="number" min="1"
                      value={qty}
                      onChange={(e) => setShares({ ...shares, [w.id]: Math.max(1, parseInt(e.target.value) || 1) })}
                      className="bv-input w-16 text-center"
                      style={{ padding: "6px 4px" }}
                    />
                    <button data-testid={`buy-${w.id}`} onClick={() => doTrade(w, qty)} className="bv-btn bv-btn-green text-xs">
                      <ArrowUpRight size={14} strokeWidth={3} /> BUY
                    </button>
                    <button data-testid={`sell-${w.id}`} onClick={() => doTrade(w, -qty)} disabled={owned < qty} className="bv-btn bv-btn-red text-xs">
                      <ArrowDownRight size={14} strokeWidth={3} /> SELL
                    </button>
                  </>
                )}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
