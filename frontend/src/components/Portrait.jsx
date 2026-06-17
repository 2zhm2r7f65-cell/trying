import { useState, useEffect, useMemo } from "react";

const BACKEND = process.env.REACT_APP_BACKEND_URL;

export function portraitSrc(slug, variantIdx) {
  if (variantIdx != null && variantIdx >= 0) {
    return `${BACKEND}/api/portraits/img/${slug}__v${variantIdx}.png`;
  }
  return `${BACKEND}/api/portraits/img/${slug}.png`;
}

/**
 * Renders a wrestler portrait image with a graceful fallback chain:
 *   active attire variant -> base portrait -> (nothing, so initials behind show)
 * `className` controls positioning (e.g. absolute inset-0 object-cover).
 */
export default function Portrait({ slug, variantIdx = -1, alt = "", className = "" }) {
  const chain = useMemo(() => {
    const urls = [];
    if (variantIdx != null && variantIdx >= 0) urls.push(portraitSrc(slug, variantIdx));
    urls.push(portraitSrc(slug, -1));
    return urls;
  }, [slug, variantIdx]);

  const [idx, setIdx] = useState(0);
  useEffect(() => { setIdx(0); }, [slug, variantIdx]);

  if (idx >= chain.length) return null;

  return (
    <img
      key={chain[idx]}
      src={chain[idx]}
      alt={alt}
      loading="lazy"
      onError={() => setIdx((i) => i + 1)}
      className={className}
    />
  );
}
