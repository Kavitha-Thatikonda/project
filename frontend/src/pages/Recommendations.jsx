import { useState } from "react";
import ProductList from "../components/ProductList.jsx";
import { getRecommendations } from "../api/client.js";

export default function Recommendations() {
  const [input, setInput] = useState("");
  const [search, setSearch] = useState(null);

  function handleSubmit(e) {
    e.preventDefault();
    setSearch({ id: input, time: Date.now() });
  }

  return (
    <main>
      <h1>Recommended for you</h1>
      <form onSubmit={handleSubmit}>
        <input type="number" min="0" required aria-label="Visitor ID"
          placeholder="Visitor ID, e.g. 257597"
          value={input} onChange={(e) => setInput(e.target.value)} />
        <button>Show recommendations</button>
      </form>
      {search && (
        <ProductList key={search.time} load={() => getRecommendations(search.id)} />
      )}
    </main>
  );
}
