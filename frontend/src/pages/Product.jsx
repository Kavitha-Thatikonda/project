import { Link, useParams } from "react-router-dom";
import ProductCard from "../components/ProductCard.jsx";

const sample = [461686, 187946, 355908, 248676];

export default function Product() {
  const { itemId } = useParams();
  const similar = sample.filter((id) => id !== Number(itemId));

  return (
    <main>
      <Link to="/">Back to home</Link>
      <h1>Product #{itemId}</h1>
      <h2>Similar products</h2>
      <div className="grid">
        {similar.map((id) => <ProductCard key={id} product={{ itemid: id }} />)}
      </div>
    </main>
  );
}
