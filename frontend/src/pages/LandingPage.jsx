/**
 * LeafDoc – Landing Page
 * Public marketing page shown to non-authenticated visitors.
 */

import { Link } from "react-router-dom";
import { motion } from "framer-motion";
import { Leaf, Zap, Shield, BarChart2, ChevronRight, Github } from "lucide-react";

const STATS = [
  { value: "54K+",  label: "Training Images" },
  { value: "38",    label: "Disease Classes" },
  { value: "14",    label: "Crop Species"    },
  { value: ">90%",  label: "Model Accuracy"  },
];

const FEATURES = [
  {
    icon: <Zap size={24} color="#1A5C1A" />,
    title: "Instant Diagnosis",
    desc: "Get results in under 2 seconds. Upload a leaf photo and our AI does the rest.",
  },
  {
    icon: <Leaf size={24} color="#1A5C1A" />,
    title: "38 Disease Classes",
    desc: "Covers 14 crop species including Tomato, Potato, Apple, Grape, and Corn.",
  },
  {
    icon: <Shield size={24} color="#1A5C1A" />,
    title: "Treatment Guidance",
    desc: "Each prediction comes with cause, symptoms, treatment, and pesticide recommendations.",
  },
  {
    icon: <BarChart2 size={24} color="#1A5C1A" />,
    title: "Prediction History",
    desc: "Track all your scans over time. Monitor disease trends across your farm.",
  },
];

const CROPS = ["🍎 Apple", "🌽 Corn", "🍇 Grape", "🍊 Orange", "🥔 Potato",
               "🍅 Tomato", "🫑 Pepper", "🍓 Strawberry", "🍑 Peach", "🫐 Blueberry"];

export default function LandingPage() {
  return (
    <div style={{ fontFamily: "Inter, sans-serif", color: "#0f172a", overflowX: "hidden" }}>

      {/* ── Navbar ── */}
      <nav style={{ position: "fixed", top: 0, left: 0, right: 0, zIndex: 100,
        background: "rgba(255,255,255,0.92)", backdropFilter: "blur(12px)",
        borderBottom: "1px solid #e2e8f0",
        display: "flex", alignItems: "center", justifyContent: "space-between",
        padding: "0 32px", height: 64 }}>
        <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
          <div style={{ width: 36, height: 36, borderRadius: 10,
            background: "linear-gradient(135deg, #1A5C1A, #2D8A2D)",
            display: "flex", alignItems: "center", justifyContent: "center" }}>
            <Leaf size={20} color="#fff" />
          </div>
          <span style={{ fontSize: 18, fontWeight: 800 }}>LeafDoc</span>
        </div>
        <div style={{ display: "flex", gap: 12, alignItems: "center" }}>
          <Link to="/login" style={{ textDecoration: "none", fontSize: 14,
            fontWeight: 600, color: "#475569" }}>
            Sign In
          </Link>
          <Link to="/register" style={{ textDecoration: "none",
            background: "linear-gradient(135deg, #1A5C1A, #2D8A2D)",
            color: "#fff", padding: "9px 20px", borderRadius: 10,
            fontSize: 14, fontWeight: 700 }}>
            Get Started
          </Link>
        </div>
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
              AI-Powered Plant Disease Detection
            </span>
          </div>

          <h1 style={{ fontSize: "clamp(36px, 6vw, 64px)", fontWeight: 900,
            lineHeight: 1.1, margin: "0 0 20px",
            background: "linear-gradient(135deg, #0f172a 0%, #1A5C1A 100%)",
            WebkitBackgroundClip: "text", WebkitTextFillColor: "transparent" }}>
            Detect Plant Disease<br />in Seconds
          </h1>

          <p style={{ fontSize: "clamp(16px, 2.5vw, 20px)", color: "#475569",
            lineHeight: 1.7, margin: "0 auto 36px", maxWidth: 560 }}>
            Upload a leaf photo and get instant AI diagnosis with treatment recommendations.
            Built with MobileNetV2 and trained on 54,000+ plant images.
          </p>

          <div style={{ display: "flex", gap: 14, justifyContent: "center",
            flexWrap: "wrap" }}>
            <Link to="/register" style={{ textDecoration: "none",
              display: "flex", alignItems: "center", gap: 8,
              background: "linear-gradient(135deg, #1A5C1A, #2D8A2D)",
              color: "#fff", padding: "15px 30px", borderRadius: 14,
              fontSize: 16, fontWeight: 700,
              boxShadow: "0 8px 24px rgba(26,92,26,0.35)" }}>
              Start Detecting Free <ChevronRight size={18} />
            </Link>
            <Link to="/login" style={{ textDecoration: "none",
              display: "flex", alignItems: "center", gap: 8,
              background: "#fff", color: "#1A5C1A",
              padding: "15px 30px", borderRadius: 14, fontSize: 16, fontWeight: 700,
              border: "2px solid #1A5C1A" }}>
              Sign In
            </Link>
          </div>

          {/* Stats row */}
          <div style={{ display: "flex", gap: 32, justifyContent: "center",
            marginTop: 56, flexWrap: "wrap" }}>
            {STATS.map((s) => (
              <div key={s.label} style={{ textAlign: "center" }}>
                <div style={{ fontSize: 28, fontWeight: 900, color: "#1A5C1A" }}>
                  {s.value}
                </div>
                <div style={{ fontSize: 12, color: "#64748b", marginTop: 2 }}>
                  {s.label}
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
              Everything you need to protect your crops
            </h2>
            <p style={{ fontSize: 16, color: "#64748b", margin: 0 }}>
              Powered by deep learning with transfer learning on PlantVillage dataset
            </p>
          </div>
          <div style={{ display: "grid",
            gridTemplateColumns: "repeat(auto-fill, minmax(220px, 1fr))",
            gap: 24 }}>
            {FEATURES.map((f, i) => (
              <motion.div key={f.title}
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
                  {f.title}
                </h3>
                <p style={{ fontSize: 14, color: "#64748b", lineHeight: 1.6, margin: 0 }}>
                  {f.desc}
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
            Supported Crops
          </h2>
          <p style={{ fontSize: 16, color: "#64748b", margin: "0 0 40px" }}>
            14 crop species · 38 disease + healthy classes
          </p>
          <div style={{ display: "flex", flexWrap: "wrap",
            justifyContent: "center", gap: 12 }}>
            {CROPS.map((crop) => (
              <span key={crop} style={{
                background: "#fff", borderRadius: 99, padding: "10px 20px",
                fontSize: 14, fontWeight: 600, color: "#1e293b",
                border: "1.5px solid #dcfce7",
                boxShadow: "0 1px 4px rgba(0,0,0,0.05)",
              }}>
                {crop}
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
            Ready to protect your crops?
          </h2>
          <p style={{ fontSize: 16, color: "rgba(255,255,255,0.8)",
            margin: "0 0 32px" }}>
            Join thousands of farmers using LeafDoc for instant plant disease diagnosis
          </p>
          <Link to="/register" style={{ textDecoration: "none",
            display: "inline-flex", alignItems: "center", gap: 8,
            background: "#fff", color: "#1A5C1A",
            padding: "15px 36px", borderRadius: 14,
            fontSize: 16, fontWeight: 800,
            boxShadow: "0 8px 24px rgba(0,0,0,0.15)" }}>
            Get Started Free <ChevronRight size={18} />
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
            · AI Plant Disease Detection · MCSP-232
          </span>
        </div>
        <span style={{ color: "#475569", fontSize: 12 }}>
          Built with TensorFlow, FastAPI & React
        </span>
      </footer>
    </div>
  );
}
