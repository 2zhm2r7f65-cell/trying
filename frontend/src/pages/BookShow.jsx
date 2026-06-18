import { useState, useMemo, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { useGame } from "@/context/GameContext";
import { toast } from "sonner";
import { Trash2, Plus, Trophy, Mic, ArrowUp, ArrowDown, Lock } from "lucide-react";

const STIPS = ["Singles", "Tag Team", "Triple Threat", "Steel Cage"];
const TOPICS = ["Callout", "Hype", "Trash Talk", "Championship Address"];
const SCRIPT_FEE = 3000;

function stipCfg(stip) {
  if (stip === "Triple Threat") return { sides: 3, perSide: 1 };
  if (stip === "Tag Team") return { sides: 2, perSide: 2 };
  return { sides: 2, perSide: 1 };
}
function emptyMatch() {
  return { type: "match", stipulation: "Singles", side_a: [], side_b: [], side_c: [], belt_id: "", contender_for: "", scripted_winner: null };
}
function emptyPromo() {
  return { type: "promo", wrestler: "", topic: "Callout", target: "" };
}

export default function BookShow() {
  const { state, bookShow } = useGame();
  const [segments, setSegments] = useState([emptyMatch(), emptyMatch(), emptyMatch()]);
  const nav = useNavigate();

  useEffect(() => {
    const segs = state?.pending_show?.segments;
    if (segs?.length) {
      setSegments(segs.map((s) =>
        s.type === "promo"
          ? { type: "promo", wrestler: s.wrestler || "", topic: s.topic || "Callout", target: s.target || "" }
          : { type: "match", stipulation: s.stipulation, side_a: s.side_a || [], side_b: s.side_b || [], side_c: s.side_c || [], belt_id: s.belt_id || "", contender_for: s.contender_for || "", scripted_winner: s.scripted_winner ?? null }
      ));
    }
  }, [state?.pending_show?.segments?.length]); // eslint-disable-line

  const matchCount = useMemo(() => segments.filter((s) => s.type === "match").length, [segments]);

  const usedInMatches = useMemo(() => {
    const ids = new Set();
    segments.forEach((s) => {
      if (s.type === "match") [...s.side_a, ...s.side_b, ...s.side_c].forEach((id) => ids.add(id));
    });
    return ids;
  }, [segments]);

  if (!state) return null;

  const signed = state.roster.filter((w) => !w.is_locked);
  const belts = state.belts || [];

  const update = (i, patch) => {
    const copy = [...segments];
    copy[i] = { ...copy[i], ...patch };
    setSegments(copy);
  };
  const setSide = (i, sideKey, slot, value) => {
    const arr = [...(segments[i][sideKey] || [])];
    arr[slot] = value;
    update(i, { [sideKey]: arr.filter(Boolean) });
  };
  const onStip = (i, stip) => update(i, { stipulation: stip, side_a: [], side_b: [], side_c: [], belt_id: "", contender_for: "", scripted_winner: null });
  const remove = (i) => setSegments(segments.filter((_, idx) => idx !== i));
  const move = (i, dir) => {
    const j = i + dir;
    if (j < 0 || j >= segments.length) return;
    const copy = [...segments];
    [copy[i], copy[j]] = [copy[j], copy[i]];
    setSegments(copy);
  };

  const slotLabel = (idx) => {
    const posAmongMatches = segments.slice(0, idx + 1).filter((s) => s.type === "match").length - 1;
    if (matchCount > 1 && posAmongMatches === matchCount - 1) return "MAIN EVENT";
    if (posAmongMatches === 0) return "OPENER";
    return `MATCH ${posAmongMatches + 1}`;
  };

  const wrestlerOptions = (currentIds) =>
    signed.filter((w) => !usedInMatches.has(w.id) || currentIds.includes(w.id));

  const onSave = async () => {
    for (let i = 0; i < segments.length; i++) {
      const s = segments[i];
      if (s.type === "promo") {
        if (!s.wrestler) { toast.error(`Promo ${i + 1}: pick a wrestler.`); return; }
        continue;
      }
      const cfg = stipCfg(s.stipulation);
      const sides = cfg.sides === 3 ? [s.side_a, s.side_b, s.side_c] : [s.side_a, s.side_b];
      for (let k = 0; k < sides.length; k++) {
        if (sides[k].length < cfg.perSide) { toast.error(`Match ${i + 1}: fill all participant slots.`); return; }
      }
      if (s.belt_id) {
        const belt = belts.find((b) => b.id === s.belt_id);
        const need = belt?.type === "tag" ? 2 : 1;
        for (const side of sides) if (side.length !== need) { toast.error(`${belt.name} needs ${need} per side.`); return; }
      }
    }
    if (matchCount === 0) { toast.error("Add at least one match."); return; }
    const payload = segments.map((s) =>
      s.type === "promo"
        ? { type: "promo", wrestler: s.wrestler, topic: s.topic, target: s.target || null }
        : { type: "match", stipulation: s.stipulation, side_a: s.side_a, side_b: s.side_b, side_c: s.side_c, belt_id: s.belt_id || null, contender_for: s.contender_for || null, scripted_winner: s.scripted_winner }
    );
    const res = await bookShow(payload);
    if (res.ok) { toast.success("Card locked in! Advance the week to run it."); nav("/"); }
    else toast.error(res.error);
  };

  const isPPV = state.week % 4 === 0;

  return (
    <div className="max-w-5xl mx-auto px-4 py-6 space-y-5">
      <div className="flex items-center justify-between flex-wrap gap-3">
        <div>
          <h1 className="font-display text-5xl tracking-widest">BOOK THE SHOW</h1>
          <p className="font-hand text-base">
            Card runs top → bottom. The <b>MAIN EVENT</b> (last match) draws the biggest crowd — stack your top stars there.
            {isPPV && <span className="text-[var(--bv-red)] font-bold"> This is a PPV week — book a title match!</span>}
          </p>
        </div>
        <div className="flex gap-2 flex-wrap">
          <button data-testid="add-match-btn" onClick={() => setSegments([...segments, emptyMatch()])} className="bv-btn bv-btn-yellow text-sm">
            <Plus size={16} strokeWidth={3} /> MATCH
          </button>
          <button data-testid="add-promo-btn" onClick={() => setSegments([...segments, emptyPromo()])} className="bv-btn bv-btn-blue text-sm">
            <Mic size={16} strokeWidth={3} /> PROMO
          </button>
          <button data-testid="save-show-btn" onClick={onSave} className="bv-btn bv-btn-red text-sm">LOCK CARD</button>
        </div>
      </div>

      <div className="space-y-4">
        {segments.map((s, i) => (
          <div key={i} className="bv-panel p-5" data-testid={`segment-${i}`}>
            <div className="flex items-center justify-between border-b-4 border-black pb-2 mb-3 flex-wrap gap-2">
              <div className="flex items-center gap-2">
                {s.type === "promo"
                  ? <span className="burst" style={{ fontSize: "0.8rem", padding: "2px 10px" }}><Mic size={12} className="inline" strokeWidth={3} /> PROMO</span>
                  : <span className="font-display text-2xl tracking-wide">{slotLabel(i)}</span>}
              </div>
              <div className="flex items-center gap-1">
                <button data-testid={`move-up-${i}`} onClick={() => move(i, -1)} disabled={i === 0} className="bv-btn bv-btn-cream text-xs"><ArrowUp size={14} strokeWidth={3} /></button>
                <button data-testid={`move-down-${i}`} onClick={() => move(i, 1)} disabled={i === segments.length - 1} className="bv-btn bv-btn-cream text-xs"><ArrowDown size={14} strokeWidth={3} /></button>
                <button data-testid={`remove-seg-${i}`} onClick={() => remove(i)} className="bv-btn bv-btn-ink text-xs"><Trash2 size={14} strokeWidth={3} /></button>
              </div>
            </div>

            {s.type === "promo" ? (
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                <Field label="WHO TALKS">
                  <select data-testid={`promo-${i}-wrestler`} className="bv-input" value={s.wrestler} onChange={(e) => update(i, { wrestler: e.target.value })}>
                    <option value="">— pick wrestler —</option>
                    {signed.map((w) => <option key={w.id} value={w.id}>{w.name}</option>)}
                  </select>
                </Field>
                <Field label="TOPIC">
                  <select data-testid={`promo-${i}-topic`} className="bv-input" value={s.topic} onChange={(e) => update(i, { topic: e.target.value })}>
                    {TOPICS.map((t) => <option key={t} value={t}>{t}</option>)}
                  </select>
                </Field>
                <Field label="CALL OUT (optional)">
                  <select data-testid={`promo-${i}-target`} className="bv-input" value={s.target} onChange={(e) => update(i, { target: e.target.value })}>
                    <option value="">— no target —</option>
                    {signed.filter((w) => w.id !== s.wrestler).map((w) => <option key={w.id} value={w.id}>{w.name}</option>)}
                  </select>
                </Field>
              </div>
            ) : (
              <MatchEditor
                seg={s} i={i} belts={belts} signed={signed} isPPV={isPPV}
                wrestlerOptions={wrestlerOptions} onStip={onStip} setSide={setSide} update={update}
              />
            )}
          </div>
        ))}
      </div>
    </div>
  );
}

function MatchEditor({ seg, i, belts, signed, isPPV, wrestlerOptions, onStip, setSide, update }) {
  const cfg = stipCfg(seg.stipulation);
  const beltOptions = belts.filter((b) => (b.type === "tag") === (seg.stipulation === "Tag Team"));
  const singlesBelts = belts.filter((b) => b.type !== "tag");
  const sideKeys = cfg.sides === 3 ? ["side_a", "side_b", "side_c"] : ["side_a", "side_b"];
  const sideLabels = { side_a: "SIDE A", side_b: "SIDE B", side_c: "SIDE C" };

  const renderSide = (sideKey) => (
    <div className="flex-1 min-w-[150px]">
      <div className="bv-label mb-1">{sideLabels[sideKey]}</div>
      <div className="space-y-2">
        {Array.from({ length: cfg.perSide }).map((_, slot) => (
          <select
            key={slot}
            data-testid={`match-${i}-${sideKey}-${slot}`}
            className="bv-input"
            value={seg[sideKey][slot] || ""}
            onChange={(e) => setSide(i, sideKey, slot, e.target.value)}
          >
            <option value="">— pick wrestler —</option>
            {wrestlerOptions(seg[sideKey]).map((w) => (
              <option key={w.id} value={w.id}>{w.name}{w.is_champion ? " (C)" : ""}</option>
            ))}
          </select>
        ))}
      </div>
    </div>
  );

  return (
    <>
      <div className="flex items-center gap-2 flex-wrap mb-3">
        <select data-testid={`match-${i}-stip`} value={seg.stipulation} onChange={(e) => onStip(i, e.target.value)} className="bv-input max-w-[170px]">
          {STIPS.map((st) => <option key={st} value={st}>{st}</option>)}
        </select>
        <select data-testid={`match-${i}-belt`} value={seg.belt_id} onChange={(e) => update(i, { belt_id: e.target.value, contender_for: "" })} className="bv-input max-w-[220px]" disabled={!!seg.contender_for}>
          <option value="">No title on the line</option>
          {beltOptions.map((b) => <option key={b.id} value={b.id}>🏆 {b.name}{b.type === "tag" ? " (Tag)" : ""}</option>)}
        </select>
        {isPPV && (
          <select data-testid={`match-${i}-contender`} value={seg.contender_for} onChange={(e) => update(i, { contender_for: e.target.value, belt_id: "" })} className="bv-input max-w-[240px]" disabled={!!seg.belt_id}>
            <option value="">Not a #1 contender match</option>
            {singlesBelts.map((b) => <option key={b.id} value={b.id}>⚔ #1 Contender — {b.name}</option>)}
          </select>
        )}
        {seg.belt_id && (
          <span className="burst" style={{ fontSize: "0.7rem", padding: "2px 8px" }}>
            <Trophy size={12} className="inline" strokeWidth={3} /> TITLE MATCH
          </span>
        )}
        {seg.contender_for && (
          <span className="burst" style={{ fontSize: "0.7rem", padding: "2px 8px", background: "var(--bv-red)", color: "#fff" }}>
            #1 CONTENDER
          </span>
        )}
      </div>

      <div className="flex items-center gap-4 flex-wrap">
        {sideKeys.map((sk, idx) => (
          <div key={sk} className="flex items-center gap-4">
            {idx > 0 && <div className="font-display text-3xl text-[var(--bv-red)]">VS</div>}
            {renderSide(sk)}
          </div>
        ))}
      </div>

      <div className="mt-3 flex items-center gap-2 flex-wrap bg-[var(--bv-cream)] border-[3px] border-black p-2">
        <Lock size={14} strokeWidth={3} />
        <span className="bv-label">SCRIPT THE FINISH (${SCRIPT_FEE.toLocaleString()})</span>
        <select
          data-testid={`match-${i}-scripted`}
          className="bv-input max-w-[180px]"
          value={seg.scripted_winner === null ? "" : String(seg.scripted_winner)}
          onChange={(e) => update(i, { scripted_winner: e.target.value === "" ? null : parseInt(e.target.value) })}
        >
          <option value="">Let it play out (free)</option>
          {sideKeys.map((sk, idx) => <option key={sk} value={idx}>{sideLabels[sk]} wins</option>)}
        </select>
      </div>
    </>
  );
}

function Field({ label, children }) {
  return (
    <div>
      <div className="bv-label mb-1">{label}</div>
      {children}
    </div>
  );
}
