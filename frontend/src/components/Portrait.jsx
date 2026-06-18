import { useState, useEffect, useRef, useMemo } from "react";

const BACKEND = process.env.REACT_APP_BACKEND_URL;

export function portraitSrc(slug, variantIdx) {
  if (variantIdx != null && variantIdx >= 0) {
    return `${BACKEND}/api/portraits/img/${slug}__v${variantIdx}.png`;
  }
  return `${BACKEND}/api/portraits/img/${slug}.png`;
}

/**
 * Renders a wrestler portrait with a graceful fallback chain:
 *   active attire variant -> base portrait -> (nothing, so initials behind show).
 *
 * The <img> stays fully transparent (opacity 0) until it ACTUALLY loads, so a
 * not-yet-generated portrait never shows the broken-image icon — you just see
 * the initials/background behind it. AI portraits are drawn in the background
 * (~10-20s for new wrestlers/attires), so we automatically RETRY with a
 * cache-buster until the art appears — no manual refresh needed.
 */
export default function Portrait({ slug, variantIdx = -1, alt = "", className = "", maxRetries = 20 }) {
  const chain = useMemo(() => {
    const urls = [];
    if (variantIdx != null && variantIdx >= 0) urls.push(portraitSrc(slug, variantIdx));
    urls.push(portraitSrc(slug, -1));
    return urls;
  }, [slug, variantIdx]);

  const [idx, setIdx] = useState(0);       // position in fallback chain
  const [bust, setBust] = useState(0);     // cache-buster for retries
  const [loaded, setLoaded] = useState(false);
  const [gaveUp, setGaveUp] = useState(false);
  const retriesRef = useRef(0);
  const timerRef = useRef(null);

  useEffect(() => {
    setIdx(0);
    setBust(0);
    setLoaded(false);
    setGaveUp(false);
    retriesRef.current = 0;
    return () => { if (timerRef.current) clearTimeout(timerRef.current); };
  }, [slug, variantIdx]);

  const handleError = () => {
    setLoaded(false);
    // try the next fallback URL first (variant -> base)
    if (idx < chain.length - 1) {
      setIdx((i) => i + 1);
      return;
    }
    // last URL failed: portrait probably still being drawn -> retry with backoff
    if (retriesRef.current < maxRetries) {
      retriesRef.current += 1;
      const delay = Math.min(6000, 2000 + retriesRef.current * 400);
      timerRef.current = setTimeout(() => {
        setIdx(0);              // restart chain (variant may now exist too)
        setBust((b) => b + 1);  // force the browser to refetch
      }, delay);
    } else {
      setGaveUp(true);          // stop trying; show initials behind instead
    }
  };

  if (gaveUp || idx >= chain.length) return null;
  const url = bust ? `${chain[idx]}?r=${bust}` : chain[idx];

  return (
    <img
      key={url}
      src={url}
      alt={alt}
      loading="lazy"
      onError={handleError}
      onLoad={() => { retriesRef.current = 0; setLoaded(true); }}
      className={className}
      style={{ opacity: loaded ? 1 : 0, transition: "opacity 220ms ease-out" }}
    />
  );
}
