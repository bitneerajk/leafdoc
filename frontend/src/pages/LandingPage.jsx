/**
 * LeafDoc – Landing Page
 * Public marketing page shown to non-authenticated visitors.
 */

import { Link } from "react-router-dom";
import { motion } from "framer-motion";
import { Leaf, Zap, Shield, BarChart2, ChevronRight } from "lucide-react";
import { useT, useLanguage, cropName } from "../i18n";
import LanguageSwitcher from "../components/LanguageSwitcher";

const STATS = [
  { value: "89K+",  key: "images"   },
  { value: "115",   key: "classes"  },
  { value: "49",    key: "crops"    },
  { value: "93.7%", key: "accuracy" },
];

const FEATURES = [
  { icon: <Zap size={24} color="#1A5C1A" />,       key: "instant"   },
  { icon: <Leaf size={24} color="#1A5C1A" />,      key: "classes"   },
  { icon: <Shield size={24} color="#1A5C1A" />,    key: "treatment" },
  { icon: <BarChart2 size={24} color="#1A5C1A" />, key: "history"   },
];

const CROPS = [
  ["🍎", "Apple"], ["🌽", "Corn_(maize)"], ["🍇", "Grape"], ["🍊", "Orange"], ["🥔", "Potato"],
  ["🍅", "Tomato"], ["🫑", "Pepper,_bell"], ["🍓", "Strawberry"], ["🍑", "Peach"], ["🫐", "Blueberry"],
  ["🌾", "Rice"], ["🌾", "Wheat"], ["☁️", "Cotton"], ["🎋", "Sugarcane"], ["🥜", "Groundnut"],
  ["🌶️", "Chilli"], ["🥭", "Mango"], ["🍋", "Citrus"], ["🌿", "Coriander"], ["🌱", "Mint"],
  ["🌹", "Rose"], ["🌼", "Marigold"], ["🌺", "Hibiscus"],
];

export default function LandingPage() {
  const t = useT();
  const language = useLanguage();
  return (
    <div style={{ fontFamily: "Inter, \"Noto Sans Devanagari\", sans-serif", color: "#0f172a", overflowX: "hidden" }}>

      {/* ── Navbar ── */}
      <nav className="landing-nav" style={{ position: "fixed", top: 0, left: 0, right: 0, zIndex: 100,
        background: "rgba(255,255,255,0.92)", backdropFilter: "blur(12px)",
        borderBottom: "1px solid #e2e8f0",
        display: "flex", alignItems: "center", justifyContent: "space-between",
        padding: "0 32px", height: 64, gap: 10 }}>
        <div style={{ display: "flex", alignItems: "center", gap: 10, flexShrink: 0 }}>
          <div style={{ width: 36, height: 36, borderRadius: 10,
            background: "linear-gradient(135deg, #1A5C1A, #2D8A2D)",
            display: "flex", alignItems: "center", justifyContent: "center" }}>
            <Leaf size={20} color="#fff" />
          </div>
          <span className="landing-brand" style={{ fontSize: 18, fontWeight: 800 }}>LeafDoc</span>
        </div>
        <div style={{ display: "flex", gap: 12, alignItems: "center", whiteSpace: "nowrap" }}>
          <LanguageSwitcher />
          <Link to="/login" style={{ textDecoration: "none", fontSize: 14,
            fontWeight: 600, color: "#475569" }}>
            {t("landing.signIn")}
          </Link>
          <Link to="/register" className="landing-get-started" style={{ textDecoration: "none",
            background: "linear-gradient(135deg, #1A5C1A, #2D8A2D)",
            color: "#fff", padding: "9px 20px", borderRadius: 10,
            fontSize: 14, fontWeight: 700 }}>
            {t("landing.getStarted")}
          </Link>
        </div>
        <style>{`
          @media (max-width: 520px) {
            .landing-nav { padding: 0 14px !important; }
            .landing-get-started { display: none !important; }
          }
          @media (max-width: 360px) { .landing-brand { display: none; } }
        `}</style>
      </nav>

      {/* ── Hero ── */}
      <section style={{
        minHeight: "100vh",
        background: "linear-gradient(160deg, #f0fdf4 0%, #ecfdf5 40%, #f8fafc 100%)",
        display: "flex", alignItems: "center", justifyContent: "center",
        textAlign: "center", padding: "100px 24px 60px",
      }}>
        <motion.div initial={{ opacity: 0, y: 24 }} animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.7 }} style={{ maxWidth: 720 }}>

          <div style={{ display: "inline-flex", alignItems: "center", gap: 8,
            background: "#dcfce7", borderRadius: 99, padding: "6px 18px",
            marginBottom: 24 }}>
            <Leaf size={16} color="#1A5C1A" />
            <span style={{ fontSize: 13, fontWeight: 700, color: "#1A5C1A" }}>
              {t("landing.badge")}
            </span>
          </div>

          <h1 style={{ fontSize: "clamp(36px, 6vw, 64px)", fontWeight: 900,
            lineHeight: 1.1, margin: "0 0 20px",
            background: "linear-gradient(135deg, #0f172a 0%, #1A5C1A 100%)",
            WebkitBackgroundClip: "text", WebkitTextFillColor: "transparent" }}>
            {t("landing.titleLine1")}<br />{t("landing.titleLine2")}
          </h1>

          <p style={{ fontSize: "clamp(16px, 2.5vw, 20px)", color: "#475569",
            lineHeight: 1.7, margin: "0 auto 36px", maxWidth: 560 }}>
            {t("landing.subtitle")}
          </p>

          <div style={{ display: "flex", gap: 14, justifyContent: "center",
            flexWrap: "wrap" }}>
            <Link to="/register" style={{ textDecoration: "none",
              display: "flex", alignItems: "center", gap: 8,
              background: "linear-gradient(135deg, #1A5C1A, #2D8A2D)",
              color: "#fff", padding: "15px 30px", borderRadius: 14,
              fontSize: 16, fontWeight: 700,
              boxShadow: "0 8px 24px rgba(26,92,26,0.35)" }}>
              {t("landing.startFree")} <ChevronRight size={18} />
            </Link>
            <Link to="/login" style={{ textDecoration: "none",
              display: "flex", alignItems: "center", gap: 8,
              background: "#fff", color: "#1A5C1A",
              padding: "15px 30px", borderRadius: 14, fontSize: 16, fontWeight: 700,
              border: "2px solid #1A5C1A" }}>
              {t("landing.signIn")}
            </Link>
          </div>

          {/* Stats row */}
          <div style={{ display: "flex", gap: 32, justifyContent: "center",
            marginTop: 56, flexWrap: "wrap" }}>
            {STATS.map((s) => (
              <div key={s.key} style={{ textAlign: "center" }}>
                <div style={{ fontSize: 28, fontWeight: 900, color: "#1A5C1A" }}>
                  {s.value}
                </div>
                <div style={{ fontSize: 12, color: "#64748b", marginTop: 2 }}>
                  {t(`landing.stats.${s.key}`)}
                </div>
              </div>
            ))}
          </div>
        </motion.div>
      </section>

      {/* ── Features ── */}
      <section style={{ padding: "80px 24px",
        background: "#fff" }}>
        <div style={{ maxWidth: 1000, margin: "0 auto" }}>
          <div style={{ textAlign: "center", marginBottom: 56 }}>
            <h2 style={{ fontSize: 36, fontWeight: 800, margin: "0 0 12px" }}>
              {t("landing.featuresTitle")}
            </h2>
            <p style={{ fontSize: 16, color: "#64748b", margin: 0 }}>
              {t("landing.featuresSubtitle")}
            </p>
          </div>
          <div style={{ display: "grid",
            gridTemplateColumns: "repeat(auto-fill, minmax(220px, 1fr))",
            gap: 24 }}>
            {FEATURES.map((f, i) => (
              <motion.div key={f.key}
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ delay: i * 0.1 }}
                style={{ background: "#f8fafc", borderRadius: 20,
                  padding: "28px 24px", border: "1px solid #f1f5f9" }}>
                <div style={{ width: 52, height: 52, borderRadius: 14,
                  background: "#dcfce7", display: "flex",
                  alignItems: "center", justifyContent: "center",
                  marginBottom: 18 }}>
                  {f.icon}
                </div>
                <h3 style={{ fontSize: 17, fontWeight: 700, margin: "0 0 10px" }}>
                  {t(`landing.features.${f.key}.title`)}
                </h3>
                <p style={{ fontSize: 14, color: "#64748b", lineHeight: 1.6, margin: 0 }}>
                  {t(`landing.features.${f.key}.desc`)}
                </p>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* ── Supported Crops ── */}
      <section style={{ padding: "80px 24px",
        background: "linear-gradient(135deg, #f0fdf4, #ecfdf5)" }}>
        <div style={{ maxWidth: 900, margin: "0 auto", textAlign: "center" }}>
          <h2 style={{ fontSize: 32, fontWeight: 800, margin: "0 0 12px" }}>
            {t("landing.cropsTitle")}
          </h2>
          <p style={{ fontSize: 16, color: "#64748b", margin: "0 0 40px" }}>
            {t("landing.cropsSubtitle")}
          </p>
          <div style={{ display: "flex", flexWrap: "wrap",
            justifyContent: "center", gap: 12 }}>
            {CROPS.map(([emoji, key]) => (
              <span key={key} style={{
                background: "#fff", borderRadius: 99, padding: "10px 20px",
                fontSize: 14, fontWeight: 600, color: "#1e293b",
                border: "1.5px solid #dcfce7",
                boxShadow: "0 1px 4px rgba(0,0,0,0.05)",
              }}>
                {emoji} {cropName(key, language)}
              </span>
            ))}
          </div>
        </div>
      </section>

      {/* ── CTA ── */}
      <section style={{ padding: "80px 24px", textAlign: "center",
        background: "linear-gradient(135deg, #1A5C1A, #2D8A2D)" }}>
        <motion.div initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }} viewport={{ once: true }}>
          <h2 style={{ fontSize: 36, fontWeight: 800, color: "#fff",
            margin: "0 0 14px" }}>
            {t("landing.ctaTitle")}
          </h2>
          <p style={{ fontSize: 16, color: "rgba(255,255,255,0.8)",
            margin: "0 0 32px" }}>
            {t("landing.ctaSubtitle")}
          </p>
          <Link to="/register" style={{ textDecoration: "none",
            display: "inline-flex", alignItems: "center", gap: 8,
            background: "#fff", color: "#1A5C1A",
            padding: "15px 36px", borderRadius: 14,
            fontSize: 16, fontWeight: 800,
            boxShadow: "0 8px 24px rgba(0,0,0,0.15)" }}>
            {t("landing.ctaButton")} <ChevronRight size={18} />
          </Link>
        </motion.div>
      </section>

      {/* ── Footer ── */}
      <footer style={{ background: "#0f172a", padding: "28px 32px",
        display: "flex", justifyContent: "space-between",
        alignItems: "center", flexWrap: "wrap", gap: 12 }}>
        <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
          <Leaf size={18} color="#4ade80" />
          <span style={{ color: "#e2e8f0", fontWeight: 700 }}>LeafDoc</span>
          <span style={{ color: "#475569", fontSize: 13 }}>
            · {t("landing.footerTag")}
          </span>
        </div>
        <span style={{ color: "#475569", fontSize: 12 }}>
          {t("landing.footerBuilt")}
        </span>
      </footer>
    </div>
  );
}
