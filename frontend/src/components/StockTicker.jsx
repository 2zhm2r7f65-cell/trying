import Marquee from "react-fast-marquee";
import { TrendingUp, TrendingDown } from "lucide-react";

export default function StockTicker({ roster }) {
  if (!roster || roster.length === 0) return null;
  return (
    <div className="border-y-4 border-black bg-black text-white py-2" data-testid="stock-ticker-container">
      <Marquee speed={45} pauseOnHover gradient={false}>
        {roster.map((w) => {
          const prev = w.stock_history?.[w.stock_history.length - 1]?.price ?? w.stock_price;
          const delta = w.stock_price - prev;
          const up = delta >= 0;
          return (
            <div key={w.id} className="px-6 flex items-center gap-2 font-mono text-sm font-bold whitespace-nowrap">
              <span className="font-display text-lg tracking-wider">{w.name.split(" ").map(s => s[0]).join("").toUpperCase()}</span>
              <span>${w.stock_price.toFixed(2)}</span>
              <span className={up ? "stock-up" : "stock-down"}>
                {up ? "+" : ""}{delta.toFixed(2)}
              </span>
              {up
                ? <TrendingUp size={14} strokeWidth={3} className="stock-up" />
                : <TrendingDown size={14} strokeWidth={3} className="stock-down" />}
              <span className="opacity-40 px-3">•</span>
            </div>
          );
        })}
      </Marquee>
    </div>
  );
}
