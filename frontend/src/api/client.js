const BASE = import.meta.env.VITE_API_URL || "http://localhost:8000";

// Used only when the backend cannot be reached. The popular reasons come from the EDA report.
const POPULAR = [
  { itemid: 461686, reason: "Most purchased and most added to cart" },
  { itemid: 187946, reason: "Most viewed" },
];
const PLACEHOLDER = [355908, 248676, 461686].map((itemid) => ({
  itemid,
  reason: "Sample item, not a real recommendation",
}));

async function get(path, sample) {
  let res;
  try {
    res = await fetch(BASE + path);
  } catch {
    return { items: sample, isSample: true };
  }
  if (!res.ok) throw new Error(`Request failed: ${res.status}`);
  const data = await res.json();
  return { items: data.items, isSample: false };
}

export const getPopular = () => get("/api/products/popular", POPULAR);
export const getRecommendations = (visitorId) =>
  get(`/api/recommendations/${visitorId}`, PLACEHOLDER);
export const getSimilar = (itemId) =>
  get(`/api/products/${itemId}/similar`, PLACEHOLDER.filter((p) => p.itemid !== Number(itemId)));
