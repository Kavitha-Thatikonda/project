import { Link } from "react-router-dom";
import ProductList from "../components/ProductList.jsx";
import { getPopular } from "../api/client.js";

export default function Home() {
  return (
    <main>
      <h1>Popular products</h1>
      <p>
        New here? Start with what others like.{" "}
        <Link to="/recommendations">Have a visitor ID? See your recommendations.</Link>
      </p>
      <ProductList load={getPopular} />
    </main>
  );
}
