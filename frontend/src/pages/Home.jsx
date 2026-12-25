import ProductCard from "../components/ProductCard.jsx";

const sample = [461686, 187946, 355908, 248676];

export default function Home() {
  return (
    <main>
      <h1>Popular products</h1>
      <div className="grid">
        {sample.map((id) => <ProductCard key={id} product={{ itemid: id }} />)}
      </div>
    </main>
  );
}
