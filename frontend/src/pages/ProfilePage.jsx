/**
 * LeafDoc – Profile Page
 */

import { useState } from "react";
import { motion } from "framer-motion";
import { User, Phone, MapPin, Lock, Save, CheckCircle } from "lucide-react";
import toast from "react-hot-toast";
import useAuthStore from "../services/authStore";
import { authAPI } from "../services/api";
import { useT, translateServerMessage } from "../i18n";

export default function ProfilePage() {
  const { user, updateUser } = useAuthStore();
  const t = useT();

  const [profile, setProfile] = useState({
    full_name: user?.full_name || "",
    phone:     user?.phone     || "",
    location:  user?.location  || "",
  });

  const [pwForm, setPwForm] = useState({
    current_password: "", new_password: "", confirm: ""
  });

  const [saving,    setSaving]    = useState(false);
  const [changePw,  setChangePw]  = useState(false);
  const [pwLoading, setPwLoading] = useState(false);

  // ── Update profile ────────────────────────────────────────────
  const handleProfileSave = async (e) => {
    e.preventDefault();
    setSaving(true);
    try {
      const res = await authAPI.updateProfile(profile);
      updateUser(res.data);
      toast.success(t("profile.updated"));
    } catch {
      toast.error(t("profile.updateFailed"));
    } finally {
      setSaving(false);
    }
  };

  // ── Change password ───────────────────────────────────────────
  const handlePasswordChange = async (e) => {
    e.preventDefault();
    if (pwForm.new_password !== pwForm.confirm) {
      toast.error(t("profile.mismatch"));
      return;
    }
    if (pwForm.new_password.length < 8) {
      toast.error(t("profile.tooShort"));
      return;
    }
    setPwLoading(true);
    try {
      await authAPI.changePassword({
        current_password: pwForm.current_password,
        new_password:     pwForm.new_password,
      });
      toast.success(t("profile.changed"));
      setPwForm({ current_password: "", new_password: "", confirm: "" });
      setChangePw(false);
    } catch (err) {
      const detail = err.response?.data?.detail;
      toast.error((typeof detail === "string" && translateServerMessage(detail)) || t("profile.changeFailed"));
    } finally {
      setPwLoading(false);
    }
  };

  const inputStyle = {
    width: "100%", padding: "11px 14px 11px 42px",
    border: "1.5px solid #e2e8f0", borderRadius: 10,
    fontSize: 14, outline: "none", background: "#f8fafc",
    boxSizing: "border-box",
  };

  const iconPos = {
    position: "absolute", left: 14, top: "50%",
    transform: "translateY(-50%)", pointerEvents: "none",
  };

  return (
    <div style={{ minHeight: "calc(100vh - 64px)",
      background: "linear-gradient(160deg, #f0fdf4 0%, #f8fafc 100%)",
      padding: "32px 20px" }}>
      <div style={{ maxWidth: 600, margin: "0 auto" }}>

        {/* Avatar */}
        <motion.div initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }}
          style={{ textAlign: "center", marginBottom: 28 }}>
          <div style={{
            width: 80, height: 80, borderRadius: "50%", margin: "0 auto 14px",
            background: "linear-gradient(135deg, #1A5C1A, #2D8A2D)",
            display: "flex", alignItems: "center", justifyContent: "center",
            boxShadow: "0 4px 16px rgba(26,92,26,0.3)",
          }}>
            <span style={{ fontSize: 32 }}>
              {user?.username?.[0]?.toUpperCase() || "U"}
            </span>
          </div>
          <h2 style={{ fontSize: 22, fontWeight: 800, color: "#0f172a", margin: "0 0 4px" }}>
            {user?.full_name || user?.username}
          </h2>
          <p style={{ fontSize: 13, color: "#64748b", margin: 0 }}>{user?.email}</p>
          <span style={{
            display: "inline-block", marginTop: 8,
            background: user?.role === "admin" ? "#fef9c3" : "#dcfce7",
            color:      user?.role === "admin" ? "#854d0e" : "#166534",
            borderRadius: 99, padding: "3px 12px", fontSize: 12, fontWeight: 700,
          }}>
            {user?.role === "admin" ? t("profile.admin") : t("profile.user")}
          </span>
        </motion.div>

        {/* Profile form */}
        <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1, transition: { delay: 0.1 } }}
          style={{ background: "#fff", borderRadius: 20, padding: "28px 28px",
            boxShadow: "0 4px 24px rgba(0,0,0,0.06)", marginBottom: 16 }}>
          <h3 style={{ fontSize: 16, fontWeight: 700, color: "#1e293b",
            margin: "0 0 20px" }}>
            {t("profile.edit")}
          </h3>

          <form onSubmit={handleProfileSave}>
            {[
              { key: "full_name", label: t("profile.fullName"), icon: <User size={16} color="#94a3b8" />, ph: t("profile.fullNamePlaceholder") },
              { key: "phone",     label: t("profile.phone"), icon: <Phone size={16} color="#94a3b8" />, ph: "+91 98765 43210" },
              { key: "location",  label: t("profile.location"), icon: <MapPin size={16} color="#94a3b8" />, ph: t("profile.locationPlaceholder") },
            ].map(({ key, label, icon, ph }) => (
              <div key={key} style={{ marginBottom: 16 }}>
                <label style={{ display: "block", fontSize: 13, fontWeight: 600,
                  color: "#374151", marginBottom: 6 }}>{label}</label>
                <div style={{ position: "relative" }}>
                  <div style={iconPos}>{icon}</div>
                  <input type="text" placeholder={ph}
                    value={profile[key]}
                    onChange={(e) => setProfile({ ...profile, [key]: e.target.value })}
                    style={inputStyle} />
                </div>
              </div>
            ))}

            <motion.button type="submit" disabled={saving}
              whileHover={!saving ? { scale: 1.02 } : {}}
              whileTap={!saving ? { scale: 0.98 } : {}}
              style={{
                display: "flex", alignItems: "center", justifyContent: "center",
                gap: 8, width: "100%", padding: "13px",
                background: saving
                  ? "#d1d5db"
                  : "linear-gradient(135deg, #1A5C1A, #2D8A2D)",
                color: saving ? "#9ca3af" : "#fff",
                border: "none", borderRadius: 12,
                fontSize: 14, fontWeight: 700, cursor: saving ? "wait" : "pointer",
              }}>
              <Save size={17} />
              {saving ? t("profile.saving") : t("profile.save")}
            </motion.button>
          </form>
        </motion.div>

        {/* Change password section */}
        <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1, transition: { delay: 0.2 } }}
          style={{ background: "#fff", borderRadius: 20,
            boxShadow: "0 4px 24px rgba(0,0,0,0.06)", overflow: "hidden" }}>
          <button onClick={() => setChangePw(!changePw)}
            style={{ width: "100%", padding: "18px 28px",
              display: "flex", alignItems: "center", gap: 12,
              background: "none", border: "none", cursor: "pointer",
              textAlign: "left" }}>
            <div style={{ width: 38, height: 38, borderRadius: 10,
              background: "#fef2f2", display: "flex",
              alignItems: "center", justifyContent: "center" }}>
              <Lock size={18} color="#dc2626" />
            </div>
            <div style={{ flex: 1 }}>
              <div style={{ fontSize: 14, fontWeight: 700, color: "#1e293b" }}>
                {t("profile.changePassword")}
              </div>
              <div style={{ fontSize: 12, color: "#94a3b8" }}>
                {t("profile.changePasswordSub")}
              </div>
            </div>
            <span style={{ fontSize: 18, color: "#94a3b8" }}>
              {changePw ? "▲" : "▼"}
            </span>
          </button>

          {changePw && (
            <div style={{ padding: "0 28px 24px", borderTop: "1px solid #f1f5f9" }}>
              <form onSubmit={handlePasswordChange} style={{ marginTop: 16 }}>
                {[
                  { key: "current_password", label: t("profile.current"), ph: t("profile.currentPlaceholder") },
                  { key: "new_password",     label: t("profile.newPassword"), ph: t("profile.newPlaceholder") },
                  { key: "confirm",          label: t("profile.confirm"), ph: t("profile.confirmPlaceholder") },
                ].map(({ key, label, ph }) => (
                  <div key={key} style={{ marginBottom: 14 }}>
                    <label style={{ display: "block", fontSize: 13, fontWeight: 600,
                      color: "#374151", marginBottom: 6 }}>{label}</label>
                    <div style={{ position: "relative" }}>
                      <div style={iconPos}><Lock size={16} color="#94a3b8" /></div>
                      <input type="password" placeholder={ph}
                        value={pwForm[key]}
                        onChange={(e) => setPwForm({ ...pwForm, [key]: e.target.value })}
                        style={inputStyle} />
                    </div>
                  </div>
                ))}
                <button type="submit" disabled={pwLoading}
                  style={{
                    width: "100%", padding: "12px", marginTop: 4,
                    background: pwLoading ? "#d1d5db" : "#dc2626",
                    color: pwLoading ? "#9ca3af" : "#fff",
                    border: "none", borderRadius: 10,
                    fontSize: 14, fontWeight: 700,
                    cursor: pwLoading ? "wait" : "pointer",
                  }}>
                  {pwLoading ? t("profile.updating") : t("profile.updatePassword")}
                </button>
              </form>
            </div>
          )}
        </motion.div>
      </div>
    </div>
  );
}
