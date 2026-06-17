import { useState, useMemo } from "react";
import { useGame } from "@/context/GameContext";
import WrestlerCard from "@/components/WrestlerCard";
import { toast } from "sonner";
import { ArrowUp } from "lucide-react";

export default function Roster() {
  const { state, upgrade } = useGame();
  const [filter, setFilter] = useState("");
  const [sort, setSort] = useState("pop");
  const [selected, setSelected] = useState(null);

  const list = useMemo(() => {
    if (!state) return [];
    let arr = state.roster.filter((w) =>
      // hide gacha/custom talent until it's actually signed
      (!w.is_locked || !w.source) &&
      (w.name.toLowerCase().includes(filter.toLowerCase()) ||
       w.archetype.toLowerCase().includes(filter.toLowerCase()))
    );
    arr.sort((a, b) => {
      if (sort === "name") return a.name.localeCompare(b.name);
      if (sort === "rating") {
        const ra = a.matches ? a.lifetime_rating_sum / a.matches : 0;
        const rb = b.matches ? b.lifetime_rating_sum / b.matches : 0;
        return rb - ra;
      }
      return (b[sort] || 0) - (a[sort] || 0);
    });
    return arr;
  }, [state, filter, sort]);

  if (!state) return null;

  const onUpgrade = async (stat) => {
    if (!selected) return;
    const res = await upgrade(selected.id, stat);
    if (res.ok) {
      toast.success(`+2 ${stat.toUpperCase()} for ${selected.name} (–$${res.cost.toLocaleString()})`);
      const updated = state.roster.find((r) => r.id === selected.id);
      if (updated) setSelected(updated);
    } else {
      toast.error(res.error);
    }
  };

  return (
    <div className="max-w-7xl mx-auto px-4 py-6 space-y-5">
      <div className="flex items-center justify-between flex-wrap gap-3">
        <h1 className="font-display text-5xl tracking-widest">THE ROSTER</h1>
        <div className="flex items-center gap-2 flex-wrap">
          <input
            data-testid="roster-search"
            className="bv-input max-w-xs"
            placeholder="Search name / archetype"
            value={filter}
            onChange={(e) => setFilter(e.target.value)}
          />
          <select
            data-testid="roster-sort"
            className="bv-input max-w-[160px]"
            value={sort}
            onChange={(e) => setSort(e.target.value)}
          >
            <option value="pop">Sort: Pop</option>
            <option value="workrate">Sort: Workrate</option>
            <option value="charisma">Sort: Charisma</option>
            <option value="rating">Sort: Avg ★</option>
            <option value="name">Sort: Name</option>
          </select>
        </div>
      </div>

      <p className="font-hand text-base">
        Click a card to flip and inspect its stats. Tap &ldquo;UPGRADE&rdquo; to spend cash and boost a wrestler permanently.
      </p>

      <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-5">
        {list.map((w) => (
          <div key={w.id} className="flex flex-col gap-2">
            <WrestlerCard w={w} testIdPrefix="roster-card" />
            <button
              data-testid={`select-upgrade-${w.id}`}
              onClick={() => setSelected(w)}
              className={`bv-btn text-xs ${selected?.id === w.id ? "bv-btn-red" : "bv-btn-cream"}`}
            >
              UPGRADE
            </button>
          </div>
        ))}
      </div>

      {selected && (
        <div className="fixed bottom-4 right-4 left-4 sm:left-auto sm:max-w-sm bv-panel p-4 z-30" data-testid="upgrade-panel">
          <div className="flex items-center justify-between border-b-[3px] border-black pb-2 mb-2">
            <div className="font-display text-2xl tracking-wide">{selected.name.toUpperCase()}</div>
            <button data-testid="close-upgrade" onClick={() => setSelected(null)} className="bv-btn bv-btn-cream text-xs">CLOSE</button>
          </div>
          <div className="grid grid-cols-3 gap-2">
            {["pop", "workrate", "charisma"].map((s) => (
              <button
                key={s}
                data-testid={`upgrade-${s}`}
                onClick={() => onUpgrade(s)}
                className="bv-btn bv-btn-yellow text-xs flex-col py-3"
                style={{ flexDirection: "column" }}
              >
                <span>+2 {s.toUpperCase()}</span>
                <ArrowUp size={14} strokeWidth={3} />
              </button>
            ))}
          </div>
          <p className="text-[11px] mt-2 font-hand">Cost scales with current rating. Cash: ${state.cash.toLocaleString()}</p>
        </div>
      )}
    </div>
  );
}
