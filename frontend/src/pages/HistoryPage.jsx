/**
 * LeafDoc – History Page
 * Shows paginated list of user's past predictions.
 */

import { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { motion } from "framer-motion";
import { Clock, Leaf, ChevronLeft, ChevronRight, AlertCircle } from "lucide-react";
import { diseaseAPI } from "../services/api";
import { useT, useLanguage, diseaseName } from "../i18n";

const BASE_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

function StatusBadge({ label }) {
  const t = useT();
  const isHealthy = label?.toLowerCase().includes("healthy");
  return (
    <span style={{
      background:   isHealthy ? "#dcfce7" : "#fee2e2",
      color:        isHealthy ? "#166534" : "#991b1b",
      borderRadius: 99, padding: "3px 10px",
      fontSize:     11, fontWeight: 700,
    }}>
      {isHealthy ? t("history.healthy") : t("history.diseased")}
    </span>
  );
}

export default function HistoryPage() {
  const navigate     = useNavigate();
  const t            = useT();
  const language     = useLanguage();
  const [data,    setData]    = useState([]);
  const [loading, setLoading] = useState(true);
  const [page,    setPage]    = useState(1);
  const [hasMore, setHasMore] = useState(true);

  useEffect(() => {
    fetchHistory();
  }, [page]);

  const fetchHistory = async () => {
    setLoading(true);
    try {
      const res = await diseaseAPI.getHistory(page, 9);
      setData(res.data);
      setHasMore(res.data.length === 9);
    } catch {
      setData([]);
    } finally {
      setLoading(false);
    }
  };

  if (loading && page === 1) {
    return (
      <div style={{ minHeight: "calc(100vh - 64px)", display: "flex",
        alignItems: "center", justifyContent: "center" }}>
        <div style={{ textAlign: "center" }}>
          <div style={{ width: 40, height: 40, border: "3px solid #dcfce7",
            borderTop: "3px solid #1A5C1A", borderRadius: "50%",
            animation: "spin 0.8s linear infinite", margin: "0 auto 16px" }} />
          <p style={{ color: "#64748b", fontSize: 14 }}>{t("history.loading")}</p>
        </div>
        <style>{`@keyframes spin { to { transform: rotate(360deg); } }`}</style>
      </div>
    );
  }

  return (
    <div style={{ minHeight: "calc(100vh - 64px)",
      background: "linear-gradient(160deg, #f0fdf4 0%, #f8fafc 100%)",
      padding: "32px 20px" }}>
      <div style={{ maxWidth: 960, margin: "0 auto" }}>

        {/* Header */}
        <div style={{ display: "flex", alignItems: "center", gap: 12, marginBottom: 28 }}>
          <div style={{ width: 44, height: 44, borderRadius: 12,
            background: "#dcfce7", display: "flex", alignItems: "center",
            justifyContent: "center" }}>
            <Clock size={22} color="#1A5C1A" />
          </div>
          <div>
            <h1 style={{ fontSize: 24, fontWeight: 800, color: "#0f172a", margin: 0 }}>
              {t("history.title")}
            </h1>
            <p style={{ fontSize: 13, color: "#64748b", margin: 0 }}>
              {t("history.subtitle")}
            </p>
          </div>
        </div>

        {/* Empty state */}
        {!loading && data.length === 0 && (
          <div style={{ textAlign: "center", padding: "80px 20px" }}>
            <Leaf size={48} color="#d1d5db" style={{ marginBottom: 16 }} />
            <h3 style={{ fontSize: 18, fontWeight: 700, color: "#94a3b8", margin: "0 0 8px" }}>
              {t("history.emptyTitle")}
            </h3>
            <p style={{ fontSize: 14, color: "#cbd5e1", margin: "0 0 20px" }}>
              {t("history.emptyBody")}
            </p>
            <button onClick={() => navigate("/dashboard")}
              style={{ padding: "12px 24px", background: "#1A5C1A",
                color: "#fff", border: "none", borderRadius: 10,
                fontSize: 14, fontWeight: 700, cursor: "pointer" }}>
              {t("history.start")}
            </button>
          </div>
        )}

        {/* Grid */}
        {data.length > 0 && (
          <>
            <div style={{ display: "grid",
              gridTemplateColumns: "repeat(auto-fill, minmax(290px, 1fr))",
              gap: 16, marginBottom: 28 }}>
              {data.map((item, i) => (
                <motion.div key={item.id}
                  initial={{ opacity: 0, y: 12 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: i * 0.05 }}
                  onClick={() => navigate(`/result/${item.id}`,
                    { state: { result: item } })}
                  style={{
                    background: "#fff", borderRadius: 16, overflow: "hidden",
                    boxShadow: "0 1px 8px rgba(0,0,0,0.06)",
                    cursor: "pointer", transition: "all 0.2s",
                    border: "1px solid #f1f5f9",
                  }}
                  whileHover={{ y: -4, boxShadow: "0 8px 24px rgba(0,0,0,0.10)" }}>

                  {/* Thumbnail */}
                  <div style={{ height: 160, background: "#f8fafc",
                    display: "flex", alignItems: "center", justifyContent: "center",
                    overflow: "hidden" }}>
                    {item.image_url ? (
                      <img src={`${BASE_URL}${item.image_url}`}
                        alt={t("history.leafAlt")}
                        style={{ width: "100%", height: "100%", objectFit: "cover" }}
                        onError={(e) => { e.target.style.display = "none"; }}
                      />
                    ) : (
                      <Leaf size={40} color="#d1d5db" />
                    )}
                  </div>

                  {/* Info */}
                  <div style={{ padding: "14px 16px" }}>
                    <div style={{ display: "flex", justifyContent: "space-between",
                      alignItems: "flex-start", marginBottom: 8 }}>
                      <div style={{ fontSize: 13, fontWeight: 700, color: "#1e293b",
                        flex: 1, marginRight: 8, lineHeight: 1.3 }}>
                        {item.class_label
                          ? (() => { const n = diseaseName(item.class_label, language);
                              return `${n.crop} – ${n.disease}`; })()
                          : t("history.unknown")}
                      </div>
                      <StatusBadge label={item.class_label} />
                    </div>

                    <div style={{ display: "flex", justifyContent: "space-between",
                      alignItems: "center" }}>
                      <div style={{ fontSize: 12, color: "#94a3b8" }}>
                        {new Date(item.predicted_at).toLocaleDateString(t("common.dateLocale"), {
                          day: "numeric", month: "short", year: "numeric"
                        })}
                      </div>
                      <div style={{ fontSize: 13, fontWeight: 700,
                        color: item.confidence >= 85 ? "#166534"
                             : item.confidence >= 70 ? "#92400e" : "#991b1b" }}>
                        {item.confidence?.toFixed(1)}%
                      </div>
                    </div>

                    {item.feedback && (
                      <div style={{ marginTop: 8, fontSize: 11,
                        color: "#64748b", fontStyle: "italic" }}>
                        {t("history.feedback", { value: t(`history.feedbackValue.${item.feedback}`) })}
                      </div>
                    )}
                  </div>
                </motion.div>
              ))}
            </div>

            {/* Pagination */}
            <div style={{ display: "flex", justifyContent: "center",
              alignItems: "center", gap: 12 }}>
              <button onClick={() => setPage(Math.max(1, page - 1))}
                disabled={page === 1}
                style={{
                  display: "flex", alignItems: "center", gap: 6,
                  padding: "10px 18px", borderRadius: 10,
                  border: "1.5px solid #e2e8f0", background: "#fff",
                  color: page === 1 ? "#d1d5db" : "#475569",
                  cursor: page === 1 ? "default" : "pointer",
                  fontWeight: 600, fontSize: 14,
                }}>
                <ChevronLeft size={16} /> {t("history.previous")}
              </button>

              <span style={{ fontSize: 14, color: "#64748b", fontWeight: 600 }}>
                {t("history.page", { n: page })}
              </span>

              <button onClick={() => setPage(page + 1)}
                disabled={!hasMore}
                style={{
                  display: "flex", alignItems: "center", gap: 6,
                  padding: "10px 18px", borderRadius: 10,
                  border: "1.5px solid #e2e8f0", background: "#fff",
                  color: !hasMore ? "#d1d5db" : "#475569",
                  cursor: !hasMore ? "default" : "pointer",
                  fontWeight: 600, fontSize: 14,
                }}>
                {t("history.next")} <ChevronRight size={16} />
              </button>
            </div>
          </>
        )}
      </div>
    </div>
  );
}
