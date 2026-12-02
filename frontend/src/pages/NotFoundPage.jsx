/**
 * LeafDoc – 404 Not Found Page
 */
import { Link } from "react-router-dom";
import { Leaf } from "lucide-react";
import { useT } from "../i18n";

export default function NotFoundPage() {
  const t = useT();
  return (
    <div style={{ minHeight: "100vh",
      background: "linear-gradient(160deg, #f0fdf4 0%, #f8fafc 100%)",
      display: "flex", alignItems: "center", justifyContent: "center",
      textAlign: "center", padding: 24 }}>
      <div>
        <div style={{ fontSize: 80, marginBottom: 16 }}>🌿</div>
        <h1 style={{ fontSize: 72, fontWeight: 900, color: "#1A5C1A",
          margin: "0 0 8px", lineHeight: 1 }}>
          404
        </h1>
        <h2 style={{ fontSize: 22, fontWeight: 700, color: "#1e293b",
          margin: "0 0 12px" }}>
          {t("notFound.title")}
        </h2>
        <p style={{ fontSize: 15, color: "#64748b", margin: "0 0 28px" }}>
          {t("notFound.body")}
        </p>
        <Link to="/" style={{ textDecoration: "none",
          display: "inline-flex", alignItems: "center", gap: 8,
          background: "linear-gradient(135deg, #1A5C1A, #2D8A2D)",
          color: "#fff", padding: "13px 28px", borderRadius: 12,
          fontSize: 15, fontWeight: 700 }}>
          <Leaf size={18} /> {t("notFound.home")}
        </Link>
      </div>
    </div>
  );
}
