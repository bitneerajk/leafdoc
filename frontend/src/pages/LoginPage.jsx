/**
 * LeafDoc – Login Page
 */

import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { motion } from "framer-motion";
import { Leaf, Eye, EyeOff, User, Lock } from "lucide-react";
import toast from "react-hot-toast";
import useAuthStore from "../services/authStore";
import { useT, translateServerMessage } from "../i18n";

export default function LoginPage() {
  const navigate     = useNavigate();
  const { login }    = useAuthStore();
  const t = useT();

  const [form, setForm] = useState({ identifier: "", password: "" });
  const [show, setShow] = useState(false);
  const [loading, setLoading] = useState(false);
  const [errors, setErrors]   = useState({});
  const [serverError, setServerError] = useState("");

  const validate = () => {
    const e = {};
    if (!form.identifier.trim()) e.identifier = t("login.identifierRequired");
    if (!form.password) e.password = t("login.passwordRequired");
    setErrors(e);
    return Object.keys(e).length === 0;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!validate()) return;

    setServerError("");
    setLoading(true);
    const result = await login(form.identifier, form.password);
    setLoading(false);

    if (result.success) {
      toast.success(t("login.welcome"));
      navigate("/dashboard");
    } else {
      const msg = translateServerMessage(result.error) || t("login.failed");
      setServerError(msg);
      toast.error(msg);
    }
  };

  const inputStyle = (field) => ({
    width: "100%", padding: "12px 42px 12px 42px",
    border: `1.5px solid ${errors[field] ? "#fca5a5" : "#e2e8f0"}`,
    borderRadius: 10, fontSize: 14, outline: "none",
    background: errors[field] ? "#fef2f2" : "#f8fafc",
    boxSizing: "border-box",
    transition: "border 0.15s",
  });

  return (
    <div style={{
      minHeight:  "100vh",
      background: "linear-gradient(160deg, #f0fdf4 0%, #f8fafc 100%)",
      display:    "flex", alignItems: "center", justifyContent: "center",
      padding:    "20px",
    }}>
      <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}
        style={{ width: "100%", maxWidth: 440 }}>

        {/* Logo */}
        <div style={{ textAlign: "center", marginBottom: 32 }}>
          <div style={{
            width: 56, height: 56, borderRadius: 16, margin: "0 auto 14px",
            background: "linear-gradient(135deg, #1A5C1A, #2D8A2D)",
            display: "flex", alignItems: "center", justifyContent: "center",
          }}>
            <Leaf size={28} color="#fff" />
          </div>
          <h1 style={{ fontSize: 26, fontWeight: 800, color: "#0f172a", margin: "0 0 6px" }}>
            {t("login.title")}
          </h1>
          <p style={{ fontSize: 14, color: "#64748b", margin: 0 }}>
            {t("login.subtitle")}
          </p>
        </div>

        {/* Form */}
        <div style={{ background: "#fff", borderRadius: 20, padding: "32px",
          boxShadow: "0 4px 24px rgba(0,0,0,0.08)" }}>
          <form onSubmit={handleSubmit} onChange={() => serverError && setServerError("")}>
            {serverError && (
              <div role="alert" style={{ background: "#fef2f2", border: "1.5px solid #fca5a5",
                color: "#b91c1c", borderRadius: 10, padding: "10px 14px", marginBottom: 18,
                fontSize: 14, fontWeight: 500 }}>
                {serverError}
              </div>
            )}


            {/* Username or email */}
            <div style={{ marginBottom: 18, position: "relative" }}>
              <label htmlFor="login-identifier" style={{ display: "block", fontSize: 13,
                fontWeight: 600, color: "#374151", marginBottom: 6 }}>
                {t("login.identifier")}
              </label>
              <div style={{ position: "relative" }}>
                <User size={16} color="#94a3b8" style={{
                  position: "absolute", left: 14, top: "50%",
                  transform: "translateY(-50%)" }} />
                <input id="login-identifier" type="text"
                  placeholder={t("login.identifierPlaceholder")}
                  autoComplete="username" autoCapitalize="none" spellCheck={false}
                  value={form.identifier}
                  onChange={(e) => setForm({ ...form, identifier: e.target.value })}
                  style={inputStyle("identifier")} />
              </div>
              {errors.identifier && (
                <p style={{ fontSize: 12, color: "#dc2626", margin: "4px 0 0" }}>
                  {errors.identifier}
                </p>
              )}
            </div>

            {/* Password */}
            <div style={{ marginBottom: 24, position: "relative" }}>
              <label style={{ display: "block", fontSize: 13, fontWeight: 600,
                color: "#374151", marginBottom: 6 }}>{t("login.password")}</label>
              <div style={{ position: "relative" }}>
                <Lock size={16} color="#94a3b8" style={{
                  position: "absolute", left: 14, top: "50%",
                  transform: "translateY(-50%)" }} />
                <input type={show ? "text" : "password"} placeholder="••••••••"
                  value={form.password}
                  onChange={(e) => setForm({ ...form, password: e.target.value })}
                  style={inputStyle("password")} />
                <button type="button" onClick={() => setShow(!show)}
                  style={{ position: "absolute", right: 14, top: "50%",
                    transform: "translateY(-50%)", background: "none",
                    border: "none", cursor: "pointer" }}>
                  {show ? <EyeOff size={16} color="#94a3b8" />
                        : <Eye     size={16} color="#94a3b8" />}
                </button>
              </div>
              {errors.password && (
                <p style={{ fontSize: 12, color: "#dc2626", margin: "4px 0 0" }}>
                  {errors.password}
                </p>
              )}
            </div>

            {/* Submit */}
            <motion.button type="submit" disabled={loading}
              whileHover={!loading ? { scale: 1.02 } : {}}
              whileTap={!loading ? { scale: 0.98 } : {}}
              style={{
                width: "100%", padding: "14px",
                background: loading
                  ? "#d1d5db"
                  : "linear-gradient(135deg, #1A5C1A, #2D8A2D)",
                color: loading ? "#9ca3af" : "#fff",
                border: "none", borderRadius: 12,
                fontSize: 15, fontWeight: 700, cursor: loading ? "wait" : "pointer",
                boxShadow: loading ? "none" : "0 4px 14px rgba(26,92,26,0.35)",
              }}>
              {loading ? t("login.submitting") : t("login.submit")}
            </motion.button>
          </form>

          {/* Divider */}
          <div style={{ textAlign: "center", margin: "20px 0 0", fontSize: 14,
            color: "#64748b" }}>
            {t("login.noAccount")}{" "}
            <Link to="/register" style={{ color: "#1A5C1A", fontWeight: 700,
              textDecoration: "none" }}>
              {t("login.createOne")}
            </Link>
          </div>
        </div>

      </motion.div>
    </div>
  );
}
