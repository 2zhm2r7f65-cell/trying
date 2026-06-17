import { createContext, useContext, useState, useEffect, useCallback } from "react";
import { api, errorText } from "@/lib/api";
import { useAuth } from "@/context/AuthContext";

const GameContext = createContext(null);

export function GameProvider({ children }) {
  const { user } = useAuth();
  const [state, setState] = useState(null);
  const [loading, setLoading] = useState(false);
  const [lastShow, setLastShow] = useState(null);
  const [packs, setPacks] = useState([]);
  const [shardsRequired, setShardsRequired] = useState(3);
  const [buyableBelts, setBuyableBelts] = useState({ presets: [], type_cost: {} });

  const refresh = useCallback(async () => {
    if (!user) return;
    setLoading(true);
    try {
      const { data } = await api.get("/game/state");
      setState(data);
    } finally {
      setLoading(false);
    }
  }, [user]);

  useEffect(() => { if (user) refresh(); }, [user, refresh]);

  useEffect(() => {
    if (!user) return;
    api.get("/shop/packs")
      .then(({ data }) => { setPacks(data.packs); setShardsRequired(data.shards_required); })
      .catch(() => {});
    api.get("/shop/belts")
      .then(({ data }) => setBuyableBelts(data))
      .catch(() => {});
  }, [user]);

  const bookShow = async (segments) => {
    try {
      const { data } = await api.post("/game/book-show", { segments });
      setState(data);
      return { ok: true };
    } catch (e) {
      return { ok: false, error: errorText(e.response?.data?.detail) };
    }
  };

  const advanceWeek = async () => {
    try {
      const { data } = await api.post("/game/advance-week");
      setState(data.state);
      setLastShow(data.show);
      return { ok: true, show: data.show };
    } catch (e) {
      return { ok: false, error: errorText(e.response?.data?.detail) };
    }
  };

  const upgrade = async (wrestler_id, stat) => {
    try {
      const { data } = await api.post("/game/upgrade", { wrestler_id, stat });
      setState(data.state);
      return { ok: true, cost: data.cost };
    } catch (e) {
      return { ok: false, error: errorText(e.response?.data?.detail) };
    }
  };

  const trade = async (wrestler_id, shares) => {
    try {
      const { data } = await api.post("/game/stock-trade", { wrestler_id, shares });
      setState(data.state);
      return { ok: true };
    } catch (e) {
      return { ok: false, error: errorText(e.response?.data?.detail) };
    }
  };

  const reset = async () => {
    const { data } = await api.post("/game/reset");
    setState(data);
    setLastShow(null);
  };

  const scout = async (wrestler_id) => {
    try { const { data } = await api.post("/game/scout", { wrestler_id }); setState(data.state); return { ok: true }; }
    catch (e) { return { ok: false, error: errorText(e.response?.data?.detail) }; }
  };
  const equipCostume = async (wrestler_id, variant_index) => {
    try { const { data } = await api.post("/game/equip-costume", { wrestler_id, variant_index }); setState(data.state); return { ok: true }; }
    catch (e) { return { ok: false, error: errorText(e.response?.data?.detail) }; }
  };
  const shopBuy = async (target_id, variant_index) => {
    try { const { data } = await api.post("/game/shop-buy", { item_type: "costume", target_id, variant_index }); setState(data.state); return { ok: true }; }
    catch (e) { return { ok: false, error: errorText(e.response?.data?.detail) }; }
  };
  const openBag = async (pack_key) => {
    try { const { data } = await api.post("/game/open-bag", { pack_key }); setState(data.state); return { ok: true, pull: data.pull }; }
    catch (e) { return { ok: false, error: errorText(e.response?.data?.detail) }; }
  };
  const createCustom = async (payload) => {
    try { const { data } = await api.post("/game/create-custom", payload); setState(data.state); return { ok: true, wrestler_id: data.wrestler_id }; }
    catch (e) { return { ok: false, error: errorText(e.response?.data?.detail) }; }
  };
  const signWrestler = async (wrestler_id) => {
    try { const { data } = await api.post("/game/sign", { wrestler_id }); setState(data.state); return { ok: true }; }
    catch (e) { return { ok: false, error: errorText(e.response?.data?.detail) }; }
  };
  const buyBelt = async (payload) => {
    try { const { data } = await api.post("/game/buy-belt", payload); setState(data.state); return { ok: true }; }
    catch (e) { return { ok: false, error: errorText(e.response?.data?.detail) }; }
  };

  const fetchPortraitStatus = useCallback(async () => {
    try { const { data } = await api.get("/game/portrait-status"); return data; }
    catch { return null; }
  }, []);
  const ensurePortraits = async () => {
    try { const { data } = await api.post("/game/portraits-ensure"); return { ok: true, queued: data.queued }; }
    catch (e) { return { ok: false, error: errorText(e.response?.data?.detail) }; }
  };

  return (
    <GameContext.Provider value={{ state, loading, lastShow, setLastShow, refresh, bookShow, advanceWeek, upgrade, trade, reset, scout, equipCostume, shopBuy, packs, shardsRequired, buyableBelts, openBag, createCustom, signWrestler, buyBelt, fetchPortraitStatus, ensurePortraits }}>
      {children}
    </GameContext.Provider>
  );
}

export const useGame = () => useContext(GameContext);
