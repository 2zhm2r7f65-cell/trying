import { useState, useMemo, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { useGame } from "@/context/GameContext";
import StockTicker from "@/components/StockTicker";
import WrestlerCard from "@/components/WrestlerCard";
import MatchResult from "@/components/MatchResult";
import { ChevronRight, DollarSign, Users, Tv, Trophy, Zap, Palette } from "lucide-react";

function PortraitStudio() {
  const { fetchPortraitStatus, ensurePortraits } = useGame();
  const [st, setSt] = useState(null);
  const [busy, setBusy] = useState(false);

  const load = async () => { const d = await fetchPortraitStatus(); if (d) setSt(d); };
  useEffect(() => {
    load();
    const t = setInterval(load, 6000);
    return () => clearInterval(t);
  }, []); // eslint-disable-line

  if (!st) return null;
  const pct = st.total ? Math.round((st.ready / st.total) * 100) : 100;
  const done = st.ready >= st.total;

  const onGen = async () => {
    setBusy(true);
    const r = await ensurePortraits();
    setBusy(false);
    if (r.ok) setTimeout(load, 1500);
  };

  return (
    <div className="bv-panel p-5" data-testid="portrait-studio">
      <div className="flex items-center justify-between border-b-4 border-black pb-2 mb-3 flex-wrap gap-2">
        <div className="flex items-center gap-2">
          <Palette strokeWidth={3} />
          <div className="font-display text-2xl tracking-widest">PORTRAIT STUDIO</div>
        </div>
        <button data-testid="generate-portraits-btn" onClick={onGen} disabled={busy || done} className={`bv-btn text-xs ${done ? "bv-btn-cream" : "bv-btn-blue"}`}>
          {busy ? "QUEUING…" : done ? "ALL DRAWN" : "DRAW MISSING ART"}
        </button>
      </div>
      <div className="flex items-center gap-3">
        <div className="flex-1 h-5 border-[3px] border-black bg-white relative overflow-hidden">
          <div className="h-full bg-[var(--bv-green)] transition-all" style={{ width: `${pct}%` }} />
          <span className="absolute inset-0 flex items-center justify-center font-mono text-[11px] font-bold">{st.ready}/{st.total} READY</span>
        </div>
        <span className="font-display text-2xl">{pct}%</span>
      </div>
      <p className="font-hand text-xs mt-2">
        {done ? "Every signed wrestler & attire has hand-drawn AI art." : "AI is illustrating your roster and alternate attires in the background."}
      </p>
    </div>
  );
}

export default function Dashboard() {
  const { state, advanceWeek, lastShow, setLastShow } = useGame();
  const [busy, setBusy] = useState(false);
  const [bam, setBam] = useState(false);
  const [err, setErr] = useState("");
  const nav = useNavigate();

  const segments = state?.pending_show?.segments || [];
  const pendingCount = segments.filter((s) => s.type === "match").length;
  const promoCount = segments.filter((s) => s.type === "promo").length;
  const PPV_INTERVAL = 4;
  const isPPVWeek = state ? state.week % PPV_INTERVAL === 0 : false;
  const weeksToPPV = state ? (PPV_INTERVAL - (state.week % PPV_INTERVAL)) % PPV_INTERVAL : 0;

  const championCards = useMemo(() => {
    if (!state) return [];
    return (state.belts || []).map((b) => ({
      title: b.name,
      type: b.type,
      holders: (b.holder_ids || []).map((id) => state.roster.find((r) => r.id === id)).filter(Boolean),
      contender: b.contender_id ? state.roster.find((r) => r.id === b.contender_id) : null,
    }));
  }, [state]);

  const topStocks = useMemo(() => {
    if (!state) return [];
    return [...state.roster].sort((a, b) => b.stock_price - a.stock_price).slice(0, 5);
  }, [state]);

  if (!state) return <div className="p-10 font-display text-3xl">LOADING THE ARENA...</div>;

  const handleAdvance = async () => {
    setErr("");
    if (pendingCount === 0) { setErr("Book at least one match first."); return; }
    setBusy(true);
    setBam(true);
    const res = await advanceWeek();
    setTimeout(() => setBam(false), 900);
    setBusy(false);
    if (!res.ok) setErr(res.error || "Could not advance week.");
  };

  return (
    <div className="space-y-6">
      <StockTicker roster={state.roster} />

      {bam && <div className="bv-bam"><span>BAM!</span></div>}

      <div className="max-w-7xl mx-auto px-4 space-y-6">
        {/* Hero status row */}
        <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
          <Stat icon={DollarSign} label="CASH" v={`$${state.cash.toLocaleString()}`} color="var(--bv-green)" testId="stat-cash" />
          <Stat icon={Users} label="FANS" v={state.fans.toLocaleString()} color="var(--bv-blue)" testId="stat-fans" />
          <Stat icon={Tv} label="TV DEAL" v={["None", "Local", "National", "Global"][state.tv_deal_level]} color="var(--bv-red)" testId="stat-tv" />
          <Stat icon={Trophy} label="WEEK" v={`#${state.week}`} color="var(--bv-yellow)" textDark testId="stat-week" />
          <Stat icon={Zap} label="BOOKED" v={`${pendingCount}M · ${promoCount}P`} color="var(--bv-ink)" testId="stat-booked" />
        </div>

        {isPPVWeek ? (
          <div className="bv-panel-sm bg-[var(--bv-red)] text-white p-3 flex items-center gap-3" data-testid="ppv-banner">
            <Zap strokeWidth={3} />
            <span className="font-display text-2xl tracking-widest">PPV MEGA-SHOW WEEK!</span>
            <span className="font-hand text-sm">Bigger gate &amp; crowd — but you must book at least one TITLE MATCH or take a hit.</span>
          </div>
        ) : (
          <div className="bv-label" data-testid="ppv-countdown">Next PPV in {weeksToPPV} week{weeksToPPV === 1 ? "" : "s"}</div>
        )}

        {/* Advance Week + champions */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="lg:col-span-2 bv-panel p-6 relative overflow-hidden">
            <div className="absolute inset-0 bv-halftone opacity-30 pointer-events-none" />
            <div className="relative">
              <div className="bv-label mb-1">DESK · {state.promotion_name?.toUpperCase()}</div>
              <h1 className="font-display text-5xl sm:text-6xl tracking-widest leading-none mb-4">WEEK {state.week}</h1>
              <p className="font-hand text-lg mb-5">
                You&apos;ve booked <b>{pendingCount}</b> match{pendingCount === 1 ? "" : "es"} for tonight&apos;s show.
                Hit the button and let the chaos play out.
              </p>
              <div className="flex flex-wrap gap-3">
                <button
                  data-testid="advance-week-button"
                  onClick={handleAdvance}
                  disabled={busy || pendingCount === 0}
                  className="bv-btn bv-btn-red text-2xl px-8 py-4"
                >
                  {busy ? "RUNNING SHOW..." : "ADVANCE WEEK"} <ChevronRight strokeWidth={3} />
                </button>
                <button data-testid="goto-book" onClick={() => nav("/book")} className="bv-btn bv-btn-yellow text-lg">
                  BOOK THE CARD
                </button>
              </div>
              {err && <div data-testid="advance-error" className="mt-3 bv-panel-sm bg-[var(--bv-red)] text-white p-2 font-bold text-sm inline-block">{err}</div>}
            </div>
          </div>

          <div className="bv-panel p-5">
            <div className="font-display text-2xl tracking-widest mb-3 border-b-4 border-black pb-2">CHAMPIONS</div>
            <div className="space-y-3">
              {championCards.length === 0 && <p className="font-hand">No active belts.</p>}
              {championCards.map(({ title, type, holders, contender }) => (
                <div key={title} className="bv-panel-sm bg-[var(--bv-yellow)] p-2" data-testid={`champ-${title}`}>
                  <div className="flex items-center gap-3">
                    {holders.length > 0 ? (
                      <div className="flex -space-x-2">
                        {holders.map((wr) => (
                          <div key={wr.id} className="font-display text-lg leading-none w-10 h-10 border-[3px] border-black flex items-center justify-center" style={{ background: wr.color, color: "white", textShadow: "1px 1px 0 #000" }}>
                            {wr.name.split(" ").map((s) => s[0]).join("").slice(0, 2)}
                          </div>
                        ))}
                      </div>
                    ) : (
                      <div className="w-10 h-10 border-[3px] border-black bg-white flex items-center justify-center font-display text-xs">VAC</div>
                    )}
                    <div>
                      <div className="bv-label">{title.toUpperCase()}{type === "tag" ? " (TAG)" : ""}</div>
                      <div className="font-display text-xl leading-none">{holders.length ? holders.map((w) => w.name.toUpperCase()).join(" & ") : "VACANT"}</div>
                    </div>
                  </div>
                  {contender && (
                    <div className="mt-1.5 pt-1.5 border-t-2 border-black/30 flex items-center gap-1 font-hand text-sm" data-testid={`contender-${title}`}>
                      <span className="bv-label bg-[var(--bv-red)] text-white px-1">#1</span>
                      <span className="font-bold">{contender.name}</span>
                      <span className="opacity-70">awaits a title shot</span>
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Top stocks preview */}
        <div className="bv-panel p-5">
          <div className="flex items-center justify-between border-b-4 border-black pb-2 mb-4 flex-wrap gap-2">
            <div className="font-display text-2xl tracking-widest">TOP MOVERS</div>
            <button data-testid="goto-stocks" onClick={() => nav("/stocks")} className="bv-btn bv-btn-blue text-xs">SEE MARKET</button>
          </div>
          <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-4">
            {topStocks.map((w) => (
              <WrestlerCard key={w.id} w={w} compact testIdPrefix="top-stock-card" />
            ))}
          </div>
        </div>

        {/* Portrait generation studio */}
        <PortraitStudio />

        {/* Recent achievements */}
        {state.achievements?.length > 0 && (
          <div className="bv-panel p-5">
            <div className="font-display text-2xl tracking-widest mb-3 border-b-4 border-black pb-2">MILESTONES</div>
            <ul className="space-y-2">
              {state.achievements.slice(-5).reverse().map((a, i) => (
                <li key={i} className="bv-panel-sm bg-[var(--bv-yellow)] p-2" data-testid={`achievement-${i}`}>
                  <span className="font-display text-lg">WK {a.week} · {a.title.toUpperCase()}</span>
                  <div className="font-hand">{a.desc}</div>
                </li>
              ))}
            </ul>
          </div>
        )}
      </div>

      <MatchResult show={lastShow} onClose={() => setLastShow(null)} />
    </div>
  );
}

function Stat({ icon: Icon, label, v, color, textDark, testId }) {
  return (
    <div className="bv-panel-sm p-3 flex items-center gap-3" style={{ background: color, color: textDark ? "var(--bv-ink)" : "white" }} data-testid={testId}>
      <Icon strokeWidth={3} className="shrink-0" />
      <div>
        <div className="bv-label" style={{ color: "inherit" }}>{label}</div>
        <div className="font-display text-xl leading-none">{v}</div>
      </div>
    </div>
  );
}
