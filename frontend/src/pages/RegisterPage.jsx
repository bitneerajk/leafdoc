/**
 * LeafDoc – Register Page
 */

import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { motion } from "framer-motion";
import { Leaf, Eye, EyeOff, Mail, Lock, User, Phone, MapPin } from "lucide-react";
import toast from "react-hot-toast";
import useAuthStore from "../services/authStore";
import { useT, translateServerMessage } from "../i18n";

export default function RegisterPage() {
  const navigate      = useNavigate();
  const { register }  = useAuthStore();
  const t = useT();

  const [form, setForm] = useState({
    username: "", email: "", password: "",
    full_name: "", phone: "", location: "",
  });
  const [show,    setShow]    = useState(false);
  const [loading, setLoading] = useState(false);
  const [errors,  setErrors]  = useState({});
  const [serverError, setServerError] = useState("");

  const update = (field) => (e) => setForm({ ...form, [field]: e.target.value });

  const validate = () => {
    const e = {};
    if (!form.username || form.username.length < 3)
      e.username = t("register.usernameMin");
    if (!form.email)
      e.email = t("register.emailRequired");
    if (!form.password || form.password.length < 8)
      e.password = t("register.passwordMin");
    setErrors(e);
    return Object.keys(e).length === 0;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!validate()) return;

    setServerError("");
    setLoading(true);
    const result = await register(form);
    setLoading(false);

    if (result.success) {
      toast.success(t("register.created"));
      navigate("/login");
    } else {
      const msg = translateServerMessage(result.error) || t("register.failed");
      setServerError(msg);
      toast.error(msg);
    }
  };

  const field = (name, label, icon, type = "text", placeholder = "", required = false) => (
    <div style={{ marginBottom: 16 }}>
      <label style={{ display: "block", fontSize: 13, fontWeight: 600,
        color: "#374151", marginBottom: 6 }}>
        {label} {required && <span style={{ color: "#dc2626" }}>*</span>}
      </label>
      <div style={{ position: "relative" }}>
        <div style={{ position: "absolute", left: 14, top: "50%",
          transform: "translateY(-50%)", pointerEvents: "none" }}>
          {icon}
        </div>
        <input
          type={type} placeholder={placeholder}
          value={form[name]}
          onChange={update(name)}
          style={{
            width: "100%", padding: "11px 14px 11px 42px",
            border: `1.5px solid ${errors[name] ? "#fca5a5" : "#e2e8f0"}`,
            borderRadius: 10, fontSize: 14, outline: "none",
            background: errors[name] ? "#fef2f2" : "#f8fafc",
            boxSizing: "border-box",
          }}
        />
        {name === "password" && (
          <button type="button" onClick={() => setShow(!show)}
            style={{ position: "absolute", right: 14, top: "50%",
              transform: "translateY(-50%)", background: "none",
              border: "none", cursor: "pointer" }}>
            {show ? <EyeOff size={16} color="#94a3b8" />
                  : <Eye     size={16} color="#94a3b8" />}
          </button>
        )}
      </div>
      {errors[name] && (
        <p style={{ fontSize: 12, color: "#dc2626", margin: "4px 0 0" }}>
          {errors[name]}
        </p>
      )}
    </div>
  );

  return (
    <div style={{
      minHeight:  "100vh",
      background: "linear-gradient(160deg, #f0fdf4 0%, #f8fafc 100%)",
      display:    "flex", alignItems: "center", justifyContent: "center",
      padding:    "24px 20px",
    }}>
      <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}
        style={{ width: "100%", maxWidth: 480 }}>

        {/* Logo */}
        <div style={{ textAlign: "center", marginBottom: 28 }}>
          <div style={{
            width: 56, height: 56, borderRadius: 16, margin: "0 auto 14px",
            background: "linear-gradient(135deg, #1A5C1A, #2D8A2D)",
            display: "flex", alignItems: "center", justifyContent: "center",
          }}>
            <Leaf size={28} color="#fff" />
          </div>
          <h1 style={{ fontSize: 26, fontWeight: 800, color: "#0f172a", margin: "0 0 6px" }}>
            {t("register.title")}
          </h1>
          <p style={{ fontSize: 14, color: "#64748b", margin: 0 }}>
            {t("register.subtitle")}
          </p>
        </div>

        {/* Form */}
        <div style={{ background: "#fff", borderRadius: 20, padding: "28px 32px",
          boxShadow: "0 4px 24px rgba(0,0,0,0.08)" }}>
          <form onSubmit={handleSubmit} onChange={() => serverError && setServerError("")}>
            {serverError && (
              <div role="alert" style={{ background: "#fef2f2", border: "1.5px solid #fca5a5",
                color: "#b91c1c", borderRadius: 10, padding: "10px 14px", marginBottom: 18,
                fontSize: 14, fontWeight: 500 }}>
                {serverError}
              </div>
            )}


            {/* Required */}
            <div style={{ marginBottom: 8 }}>
              <p style={{ fontSize: 12, color: "#94a3b8", margin: "0 0 16px" }}>
                {t("register.requiredNote")} <span style={{ color: "#dc2626" }}>*</span>
              </p>
            </div>

            {field("username", t("register.username"), <User size={16} color="#94a3b8" />,
              "text", t("register.usernamePlaceholder"), true)}
            {field("email", t("register.email"), <Mail size={16} color="#94a3b8" />,
              "email", "you@example.com", true)}
            {field("password", t("register.password"), <Lock size={16} color="#94a3b8" />,
              show ? "text" : "password", t("register.passwordPlaceholder"), true)}

            {/* Divider */}
            <div style={{ borderTop: "1px solid #f1f5f9", margin: "16px 0 16px",
              display: "flex", alignItems: "center", gap: 12 }}>
              <span style={{ fontSize: 12, color: "#94a3b8", whiteSpace: "nowrap" }}>
                {t("register.optional")}
              </span>
            </div>

            {field("full_name", t("register.fullName"), <User size={16} color="#94a3b8" />,
              "text", t("register.fullNamePlaceholder"))}
            {field("phone", t("register.phone"), <Phone size={16} color="#94a3b8" />,
              "tel", "+91 98765 43210")}
            {field("location", t("register.location"), <MapPin size={16} color="#94a3b8" />,
              "text", t("register.locationPlaceholder"))}

            <motion.button type="submit" disabled={loading}
              whileHover={!loading ? { scale: 1.02 } : {}}
              whileTap={!loading ? { scale: 0.98 } : {}}
              style={{
                width: "100%", padding: "14px", marginTop: 8,
                background: loading
                  ? "#d1d5db"
                  : "linear-gradient(135deg, #1A5C1A, #2D8A2D)",
                color: loading ? "#9ca3af" : "#fff",
                border: "none", borderRadius: 12,
                fontSize: 15, fontWeight: 700,
                cursor: loading ? "wait" : "pointer",
                boxShadow: loading ? "none" : "0 4px 14px rgba(26,92,26,0.35)",
              }}>
              {loading ? t("register.submitting") : t("register.submit")}
            </motion.button>
          </form>

          <div style={{ textAlign: "center", marginTop: 20, fontSize: 14, color: "#64748b" }}>
            {t("register.haveAccount")}{" "}
            <Link to="/login" style={{ color: "#1A5C1A", fontWeight: 700,
              textDecoration: "none" }}>
              {t("register.signIn")}
            </Link>
          </div>
        </div>
      </motion.div>
    </div>
  );
}
