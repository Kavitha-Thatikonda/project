import { Link, useParams } from "react-router-dom";
import ProductList from "../components/ProductList.jsx";
import { getSimilar } from "../api/client.js";

export default function Product() {
  const { itemId } = useParams();

  return (
    <main>
      <Link to="/">Back to home</Link>
      <h1>Product #{itemId}</h1>
      <h2>Similar products</h2>
      <ProductList key={itemId} load={() => getSimilar(itemId)} />
    </main>
  );
}
