import { useState } from "react";
import ProductCard from "../components/ProductCard.jsx";

const sample = [355908, 248676, 461686];

export default function Recommendations() {
  const [input, setInput] = useState("");
  const [visitorId, setVisitorId] = useState("");

  function handleSubmit(e) {
    e.preventDefault();
    setVisitorId(input);
  }

  return (
    <main>
      <h1>Recommended for you</h1>
      <form onSubmit={handleSubmit}>
        <input type="number" min="0" required placeholder="Visitor ID, e.g. 257597"
          value={input} onChange={(e) => setInput(e.target.value)} />
        <button>Show recommendations</button>
      </form>
      {visitorId && (
        <>
          <h2>Sample results for visitor {visitorId}</h2>
          <div className="grid">
            {sample.map((id) => <ProductCard key={id} product={{ itemid: id }} />)}
          </div>
        </>
      )}
    </main>
  );
}
