/**
 * LeafDoc – Navbar Component
 */

import { useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { Leaf, Upload, Clock, User, LogOut, Shield, Menu, X } from "lucide-react";
import useAuthStore from "../services/authStore";
import toast from "react-hot-toast";
import { useT } from "../i18n";
import LanguageSwitcher from "./LanguageSwitcher";

export default function Navbar() {
  const location = useLocation();
  const navigate = useNavigate();
  const { user, logout, isAdmin } = useAuthStore();
  const [menuOpen, setMenuOpen] = useState(false);
  const t = useT();

  const handleLogout = () => {
    logout();
    toast.success(t("nav.loggedOut"));
    navigate("/");
  };

  const links = [
    { to: "/dashboard", icon: <Upload size={16} />,  label: t("nav.scan")    },
    { to: "/history",   icon: <Clock size={16} />,   label: t("nav.history") },
    { to: "/profile",   icon: <User size={16} />,    label: t("nav.profile") },
    ...(isAdmin() ? [{ to: "/admin", icon: <Shield size={16} />, label: t("nav.admin") }] : []),
  ];

  const isActive = (path) => location.pathname === path;

  return (
    <nav style={{
      background:   "#fff",
      borderBottom: "1px solid #e2e8f0",
      padding:      "0 24px",
      height:       64,
      display:      "flex",
      alignItems:   "center",
      justifyContent: "space-between",
      position:     "sticky",
      top:          0,
      zIndex:       100,
      boxShadow:    "0 1px 8px rgba(0,0,0,0.05)",
    }}>
      {/* Logo */}
      <Link to="/dashboard" style={{ textDecoration: "none",
        display: "flex", alignItems: "center", gap: 10 }}>
        <div style={{
          width: 36, height: 36, borderRadius: 10,
          background: "linear-gradient(135deg, #1A5C1A, #2D8A2D)",
          display: "flex", alignItems: "center", justifyContent: "center",
        }}>
          <Leaf size={20} color="#fff" />
        </div>
        <div>
          <div style={{ fontSize: 16, fontWeight: 800, color: "#0f172a", lineHeight: 1 }}>
            LeafDoc
          </div>
          <div style={{ fontSize: 10, color: "#94a3b8", lineHeight: 1 }}>
            {t("common.tagline")}
          </div>
        </div>
      </Link>

      {/* Right side: desktop links, language (always visible), mobile menu */}
      <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
      <div style={{ display: "flex", alignItems: "center", gap: 4 }}
           className="desktop-nav">
        {links.map(({ to, icon, label }) => (
          <Link key={to} to={to} style={{
            textDecoration: "none",
            display:        "flex",
            alignItems:     "center",
            gap:            6,
            padding:        "8px 14px",
            borderRadius:   10,
            fontSize:       14,
            fontWeight:     isActive(to) ? 700 : 500,
            color:          isActive(to) ? "#1A5C1A" : "#64748b",
            background:     isActive(to) ? "#dcfce7" : "transparent",
            transition:     "all 0.15s",
          }}>
            {icon} {label}
          </Link>
        ))}

        {/* User info + logout */}
        <div style={{ display: "flex", alignItems: "center", gap: 10,
          marginLeft: 12, paddingLeft: 12, borderLeft: "1px solid #e2e8f0" }}>
          <div style={{ fontSize: 13, color: "#475569" }}>
            {t("nav.hi")} <strong>{user?.username}</strong>
          </div>
          <button onClick={handleLogout}
            style={{
              display:    "flex", alignItems: "center", gap: 6,
              padding:    "8px 14px", borderRadius: 10,
              background: "#fef2f2", border: "none",
              color:      "#dc2626", fontSize: 13, fontWeight: 600,
              cursor:     "pointer",
            }}>
            <LogOut size={15} /> {t("nav.logout")}
          </button>
        </div>
      </div>

      <LanguageSwitcher />

      {/* Mobile hamburger */}
      <button onClick={() => setMenuOpen(!menuOpen)} aria-label={t("nav.menu")}
        style={{ background: "none", border: "none", cursor: "pointer",
          display: "none" }} className="mobile-menu-btn">
        {menuOpen ? <X size={24} color="#1e293b" /> : <Menu size={24} color="#1e293b" />}
      </button>
      </div>

      {/* Mobile dropdown */}
      {menuOpen && (
        <div style={{
          position:   "absolute", top: 64, left: 0, right: 0,
          background: "#fff", borderBottom: "1px solid #e2e8f0",
          padding:    "12px 24px 20px",
          boxShadow:  "0 8px 24px rgba(0,0,0,0.08)",
          zIndex:     99,
        }}>
          {links.map(({ to, icon, label }) => (
            <Link key={to} to={to}
              onClick={() => setMenuOpen(false)}
              style={{
                textDecoration: "none", display: "flex", alignItems: "center",
                gap: 10, padding: "12px 0", color: isActive(to) ? "#1A5C1A" : "#475569",
                fontWeight: isActive(to) ? 700 : 500, fontSize: 15,
                borderBottom: "1px solid #f1f5f9",
              }}>
              {icon} {label}
            </Link>
          ))}
          <button onClick={() => { handleLogout(); setMenuOpen(false); }}
            style={{
              display: "flex", alignItems: "center", gap: 10, width: "100%",
              padding: "12px 0", marginTop: 4, background: "none", border: "none",
              color: "#dc2626", fontWeight: 600, fontSize: 15, cursor: "pointer",
            }}>
            <LogOut size={16} /> {t("nav.logout")}
          </button>
        </div>
      )}

      <style>{`
        @media (max-width: 640px) {
          .desktop-nav  { display: none !important; }
          .mobile-menu-btn { display: block !important; }
        }
      `}</style>
    </nav>
  );
}
