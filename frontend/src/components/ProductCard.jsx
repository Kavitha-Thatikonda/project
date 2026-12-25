import { Link } from "react-router-dom";

export default function ProductCard({ product }) {
  return (
    <Link className="card" to={`/products/${product.itemid}`}>
      <div className="image">No image</div>
      <p>Product #{product.itemid}</p>
    </Link>
  );
}
