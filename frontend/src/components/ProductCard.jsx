import { Link } from "react-router-dom";

export default function ProductCard({ product }) {
  return (
    <Link className="card" to={`/products/${product.itemid}`}>
      <div className="image">No image</div>
      <strong>Product #{product.itemid}</strong>
      {product.categoryid != null && <span>Category {product.categoryid}</span>}
      {product.reason && <p className="reason">Why: {product.reason}</p>}
    </Link>
  );
}
