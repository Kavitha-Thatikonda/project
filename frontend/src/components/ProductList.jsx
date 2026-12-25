import { useEffect, useState } from "react";
import ProductCard from "./ProductCard.jsx";

export default function ProductList({ load }) {
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    load()
      .then(setResult)
      .catch(() => setError("Couldn’t load products. Check the backend terminal."));
  }, []);

  if (error) return <p>{error}</p>;
  if (!result) return <p>Loading products…</p>;
  if (result.items.length === 0) return <p>No products found.</p>;

  return (
    <>
      {result.isSample && <p className="notice">Backend not connected. Showing sample data.</p>}
      <div className="grid">
        {result.items.map((p) => <ProductCard key={p.itemid} product={p} />)}
      </div>
    </>
  );
}
