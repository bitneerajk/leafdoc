/**
 * LeafDoc – Result Page
 * Displays disease prediction result with confidence, cause, and treatment.
 */

import { useState } from "react";
import { useLocation, useNavigate, useParams } from "react-router-dom";
import { motion } from "framer-motion";
import toast from "react-hot-toast";
import {
  CheckCircle, AlertTriangle, Leaf, ThumbsUp, ThumbsDown,
  HelpCircle, ArrowLeft, ChevronDown, ChevronUp, Share2
} from "lucide-react";
import { diseaseAPI } from "../services/api";
import { useT, useLanguage, diseaseName } from "../i18n";

// ── Confidence badge color ────────────────────────────────────────────────────
function getConfidenceStyle(score) {
  if (score >= 85) return { bg: "#dcfce7", text: "#166534", level: "High" };
  if (score >= 70) return { bg: "#fef9c3", text: "#854d0e", level: "Medium" };
  return              { bg: "#fee2e2", text: "#991b1b", level: "Low" };
}

// ── Severity badge ────────────────────────────────────────────────────────────
const SEVERITY_STYLE = {
  Low:    { bg: "#dcfce7", text: "#166534" },
  Medium: { bg: "#fef9c3", text: "#854d0e" },
  High:   { bg: "#fee2e2", text: "#991b1b" },
};

export default function ResultPage() {
  const { state }    = useLocation();
  const navigate     = useNavigate();
  const { predictionId } = useParams();

  const result       = state?.result;
  const t            = useT();
  const language     = useLanguage();
  const [feedback,   setFeedback]   = useState(null);
  const [showTop3,   setShowTop3]   = useState(false);
  const [submitting, setSubmitting] = useState(false);

  if (!result) {
    return (
      <div style={{ textAlign: "center", padding: 80 }}>
        <p style={{ color: "#64748b" }}>{t("result.notFound")}</p>
        <button onClick={() => navigate("/dashboard")}
          style={{ marginTop: 16, color: "#1A5C1A", background: "none",
            border: "none", cursor: "pointer", fontWeight: 600 }}>
          {t("result.goUpload")}
        </button>
      </div>
    );
  }

  // Names in the chosen language (results opened from History carry only the label)
  const names      = diseaseName(result.class_label, language);
  const isHealthy  = result.is_healthy ?? /healthy/i.test(result.class_label || "");
  const confStyle  = getConfidenceStyle(result.confidence);
  const severity   = result.disease_info?.severity_level;
  const sevStyle   = SEVERITY_STYLE[severity] || SEVERITY_STYLE.Medium;

  // ── Submit feedback ───────────────────────────────────────────────────────
  const handleFeedback = async (type) => {
    if (feedback || submitting) return;
    setSubmitting(true);
    try {
      await diseaseAPI.submitFeedback(predictionId, { feedback: type });
      setFeedback(type);
      toast.success(t("result.feedbackThanks"));
    } catch {
      toast.error(t("result.feedbackFailed"));
    } finally {
      setSubmitting(false);
    }
  };

  const handleShare = () => {
    const text = t("result.shareText", { disease: names.disease, crop: names.crop, confidence: result.confidence?.toFixed(1) });
    if (navigator.share) {
      navigator.share({ title: "LeafDoc Result", text });
    } else {
      navigator.clipboard.writeText(text);
      toast.success(t("result.copied"));
    }
  };

  return (
    <div style={{
      minHeight: "calc(100vh - 64px)",
      background: "linear-gradient(160deg, #f0fdf4 0%, #f8fafc 60%)",
      padding: "32px 20px",
    }}>
      <div style={{ maxWidth: 700, margin: "0 auto" }}>

        {/* Back button */}
        <button onClick={() => navigate("/dashboard")}
          style={{ display: "flex", alignItems: "center", gap: 6,
            background: "none", border: "none", cursor: "pointer",
            color: "#64748b", fontSize: 14, marginBottom: 24, padding: 0 }}>
          <ArrowLeft size={16} /> {t("result.back")}
        </button>

        {/* ── Main result card ── */}
        <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}
          style={{ background: "#fff", borderRadius: 20, overflow: "hidden",
            boxShadow: "0 4px 24px rgba(0,0,0,0.08)", marginBottom: 16 }}>

          {/* Status header */}
          <div style={{
            background: isHealthy
              ? "linear-gradient(135deg, #1A5C1A, #2D8A2D)"
              : "linear-gradient(135deg, #b91c1c, #dc2626)",
            padding: "28px 32px",
            display: "flex", alignItems: "center", gap: 16,
          }}>
            <div style={{ width: 56, height: 56, borderRadius: "50%",
              background: "rgba(255,255,255,0.2)",
              display: "flex", alignItems: "center", justifyContent: "center" }}>
              {isHealthy
                ? <CheckCircle size={30} color="#fff" />
                : <AlertTriangle size={30} color="#fff" />
              }
            </div>
            <div>
              <div style={{ fontSize: 13, color: "rgba(255,255,255,0.75)",
                fontWeight: 600, marginBottom: 4 }}>
                {isHealthy ? t("result.healthy") : t("result.diseased")}
              </div>
              <h2 style={{ fontSize: 22, fontWeight: 800, color: "#fff", margin: 0 }}>
                {names.disease}
              </h2>
              <div style={{ fontSize: 14, color: "rgba(255,255,255,0.8)", marginTop: 4 }}>
                {t("result.crop")} <strong>{names.crop}</strong>
              </div>
            </div>
          </div>

          {/* Low-confidence warning */}
          {result.above_threshold === false && (
            <div style={{ display: "flex", gap: 10, alignItems: "flex-start",
              padding: "14px 32px", background: "#fffbeb",
              borderBottom: "1px solid #fde68a" }}>
              <HelpCircle size={18} color="#b45309" style={{ flexShrink: 0, marginTop: 2 }} />
              <div style={{ fontSize: 13.5, color: "#92400e", lineHeight: 1.5 }}>
                <strong>{t("result.unsureTitle")}</strong> {t("result.unsureBody")}
              </div>
            </div>
          )}

          {/* Confidence bar */}
          <div style={{ padding: "20px 32px", borderBottom: "1px solid #f1f5f9" }}>
            <div style={{ display: "flex", justifyContent: "space-between",
              alignItems: "center", marginBottom: 8 }}>
              <span style={{ fontSize: 13, fontWeight: 600, color: "#475569" }}>
                {t("result.confidence")}
              </span>
              <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
                <span style={{
                  background: confStyle.bg, color: confStyle.text,
                  borderRadius: 99, padding: "2px 10px",
                  fontSize: 12, fontWeight: 700,
                }}>
                  {t(`result.level.${confStyle.level}`)}
                </span>
                <span style={{ fontSize: 22, fontWeight: 800, color: confStyle.text }}>
                  {result.confidence.toFixed(1)}%
                </span>
              </div>
            </div>
            <div style={{ background: "#f1f5f9", borderRadius: 99, height: 10, overflow: "hidden" }}>
              <motion.div
                initial={{ width: 0 }}
                animate={{ width: `${result.confidence}%` }}
                transition={{ duration: 0.8, ease: "easeOut" }}
                style={{
                  height: "100%", borderRadius: 99,
                  background: result.confidence >= 85 ? "#1A5C1A"
                            : result.confidence >= 70 ? "#ca8a04"
                            : "#dc2626",
                }}
              />
            </div>
            <div style={{ fontSize: 12, color: "#94a3b8", marginTop: 6 }}>
              {result.processing_time != null &&
                t("result.processingTime", { s: result.processing_time.toFixed(2) })}
            </div>
          </div>

          {/* Disease info */}
          {result.disease_info && !isHealthy && (
            <div style={{ padding: "24px 32px" }}>
              {/* Severity */}
              {severity && (
                <div style={{ display: "flex", gap: 8, marginBottom: 20 }}>
                  <span style={{
                    background: sevStyle.bg, color: sevStyle.text,
                    borderRadius: 99, padding: "4px 14px",
                    fontSize: 12, fontWeight: 700,
                  }}>
                    {t("result.severity", {
                      level: SEVERITY_STYLE[severity] ? t(`result.level.${severity}`) : severity })}
                  </span>
                </div>
              )}

              {/* Disease details are stored in English for now */}
              {t("result.detailsInEnglish") && (
                <p style={{ fontSize: 12.5, color: "#64748b", fontStyle: "italic",
                  margin: "0 0 14px" }}>
                  {t("result.detailsInEnglish")}
                </p>
              )}

              {/* Info sections */}
              {[
                { label: t("result.sections.description"), value: result.disease_info.description },
                { label: t("result.sections.cause"),       value: result.disease_info.cause },
                { label: t("result.sections.symptoms"),    value: result.disease_info.symptoms },
                { label: t("result.sections.treatment"),   value: result.disease_info.treatment },
                { label: t("result.sections.prevention"),  value: result.disease_info.prevention },
                { label: t("result.sections.pesticide"),   value: result.disease_info.pesticide },
              ].filter((s) => s.value).map((section) => (
                <div key={section.label} style={{ marginBottom: 16 }}>
                  <div style={{ fontSize: 12, fontWeight: 700, color: "#94a3b8",
                    letterSpacing: 0.5, textTransform: "uppercase", marginBottom: 6 }}>
                    {section.label}
                  </div>
                  <div style={{ fontSize: 14, color: "#334155", lineHeight: 1.7,
                    background: "#f8fafc", borderRadius: 10, padding: "12px 16px" }}>
                    {section.value}
                  </div>
                </div>
              ))}
            </div>
          )}

          {/* Healthy message */}
          {isHealthy && (
            <div style={{ padding: "24px 32px", textAlign: "center" }}>
              <div style={{ fontSize: 48, marginBottom: 12 }}>🎉</div>
              <h3 style={{ fontSize: 20, fontWeight: 700, color: "#166534", margin: "0 0 8px" }}>
                {t("result.healthyTitle")}
              </h3>
              <p style={{ fontSize: 14, color: "#64748b" }}>
                {t("result.healthyBody")}
              </p>
            </div>
          )}
        </motion.div>

        {/* ── Top 3 predictions ── */}
        {result.top_predictions?.length > 0 && (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1, transition: { delay: 0.2 } }}
            style={{ background: "#fff", borderRadius: 16, overflow: "hidden",
              boxShadow: "0 1px 8px rgba(0,0,0,0.06)", marginBottom: 16 }}>
            <button onClick={() => setShowTop3(!showTop3)}
              style={{ width: "100%", padding: "16px 24px",
                display: "flex", justifyContent: "space-between", alignItems: "center",
                background: "none", border: "none", cursor: "pointer" }}>
              <span style={{ fontSize: 14, fontWeight: 700, color: "#1e293b" }}>
                {t("result.top3")}
              </span>
              {showTop3 ? <ChevronUp size={18} color="#64748b" />
                        : <ChevronDown size={18} color="#64748b" />}
            </button>
            {showTop3 && (
              <div style={{ padding: "0 24px 20px" }}>
                {result.top_predictions.map((p, i) => (
                  <div key={i} style={{ marginBottom: 12 }}>
                    <div style={{ display: "flex", justifyContent: "space-between",
                      fontSize: 13, marginBottom: 4 }}>
                      <span style={{ color: i === 0 ? "#1A5C1A" : "#64748b",
                        fontWeight: i === 0 ? 700 : 400 }}>
                        {i + 1}. {diseaseName(p.class_label, language).crop} – {diseaseName(p.class_label, language).disease}
                      </span>
                      <span style={{ fontWeight: 600, color: "#1e293b" }}>
                        {p.confidence.toFixed(1)}%
                      </span>
                    </div>
                    <div style={{ background: "#f1f5f9", borderRadius: 99, height: 6 }}>
                      <div style={{
                        width: `${p.confidence}%`, height: "100%", borderRadius: 99,
                        background: i === 0 ? "#1A5C1A" : "#cbd5e1",
                      }} />
                    </div>
                  </div>
                ))}
              </div>
            )}
          </motion.div>
        )}

        {/* ── Feedback ── */}
        <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1, transition: { delay: 0.3 } }}
          style={{ background: "#fff", borderRadius: 16, padding: "20px 24px",
            boxShadow: "0 1px 8px rgba(0,0,0,0.06)", marginBottom: 16 }}>
          <p style={{ fontSize: 14, fontWeight: 700, color: "#1e293b", margin: "0 0 14px" }}>
            {t("result.feedbackQuestion")}
          </p>
          <div style={{ display: "flex", gap: 10 }}>
            {[
              { type: "Correct",   icon: <ThumbsUp size={16} />,   label: t("result.feedback.Correct") },
              { type: "Incorrect", icon: <ThumbsDown size={16} />, label: t("result.feedback.Incorrect") },
              { type: "Unsure",    icon: <HelpCircle size={16} />, label: t("result.feedback.Unsure") },
            ].map(({ type, icon, label }) => (
              <button key={type}
                onClick={() => handleFeedback(type)}
                disabled={!!feedback || submitting}
                style={{
                  flex: 1, padding: "10px 8px",
                  display: "flex", alignItems: "center", justifyContent: "center", gap: 6,
                  borderRadius: 10, cursor: feedback ? "default" : "pointer",
                  fontSize: 13, fontWeight: 600,
                  border: `1.5px solid ${feedback === type ? "#1A5C1A" : "#e2e8f0"}`,
                  background: feedback === type ? "#dcfce7" : "#f8fafc",
                  color:      feedback === type ? "#166534" : "#64748b",
                  transition: "all 0.15s",
                }}>
                {icon} {label}
              </button>
            ))}
          </div>
        </motion.div>

        {/* ── Actions ── */}
        <div style={{ display: "flex", gap: 12 }}>
          <button onClick={() => navigate("/dashboard")}
            style={{ flex: 1, padding: "14px", borderRadius: 12,
              background: "#1A5C1A", color: "#fff", border: "none",
              fontWeight: 700, fontSize: 14, cursor: "pointer",
              display: "flex", alignItems: "center", justifyContent: "center", gap: 8 }}>
            <Leaf size={18} /> {t("result.scanAnother")}
          </button>
          <button onClick={handleShare}
            style={{ padding: "14px 20px", borderRadius: 12,
              background: "#f1f5f9", color: "#475569", border: "none",
              fontWeight: 700, fontSize: 14, cursor: "pointer",
              display: "flex", alignItems: "center", gap: 8 }}>
            <Share2 size={18} /> {t("result.share")}
          </button>
        </div>
      </div>
    </div>
  );
}
