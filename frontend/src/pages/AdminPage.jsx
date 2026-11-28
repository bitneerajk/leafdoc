/**
 * LeafDoc – Admin Page
 * Dashboard with stats, user management, and disease management.
 */

import { useState, useEffect } from "react";
import { motion } from "framer-motion";
import {
  Users, Leaf, BarChart2, Activity,
  Shield, Trash2, CheckCircle, XCircle,
} from "lucide-react";
import toast from "react-hot-toast";
import {
  BarChart, Bar, XAxis, YAxis, Tooltip,
  ResponsiveContainer, Cell,
} from "recharts";
import { adminAPI } from "../services/api";

// ── Stat card ──────────────────────────────────────────────────────────────────
function StatCard({ icon, label, value, color, bg }) {
  return (
    <div style={{ background: "#fff", borderRadius: 16, padding: "20px 24px",
      boxShadow: "0 1px 8px rgba(0,0,0,0.06)", display: "flex",
      alignItems: "center", gap: 16 }}>
      <div style={{ width: 52, height: 52, borderRadius: 14,
        background: bg, display: "flex", alignItems: "center", justifyContent: "center" }}>
        {icon}
      </div>
      <div>
        <div style={{ fontSize: 28, fontWeight: 800, color: "#0f172a" }}>{value}</div>
        <div style={{ fontSize: 13, color: "#64748b" }}>{label}</div>
      </div>
    </div>
  );
}

// ── Tab button ─────────────────────────────────────────────────────────────────
function Tab({ label, active, onClick }) {
  return (
    <button onClick={onClick} style={{
      padding: "10px 20px", borderRadius: 10, border: "none",
      cursor: "pointer", fontSize: 14, fontWeight: active ? 700 : 500,
      background: active ? "#1A5C1A" : "transparent",
      color: active ? "#fff" : "#64748b",
      transition: "all 0.15s",
    }}>
      {label}
    </button>
  );
}

export default function AdminPage() {
  const [stats,   setStats]   = useState(null);
  const [users,   setUsers]   = useState([]);
  const [preds,   setPreds]   = useState([]);
  const [tab,     setTab]     = useState("overview");
  const [loading, setLoading] = useState(true);

  useEffect(() => { fetchAll(); }, []);

  const fetchAll = async () => {
    setLoading(true);
    try {
      const [statsRes, usersRes, predsRes] = await Promise.all([
        adminAPI.getStats(),
        adminAPI.getUsers(),
        adminAPI.getPredictions(),
      ]);
      setStats(statsRes.data);
      setUsers(usersRes.data);
      setPreds(predsRes.data);
    } catch {
      toast.error("Failed to load admin data.");
    } finally {
      setLoading(false);
    }
  };

  const handleActivate = async (userId, activate) => {
    try {
      if (activate) await adminAPI.activateUser(userId);
      else          await adminAPI.deactivateUser(userId);
      toast.success(`User ${activate ? "activated" : "deactivated"}`);
      fetchAll();
    } catch { toast.error("Action failed."); }
  };

  const handleDelete = async (userId) => {
    if (!confirm("Delete this user permanently?")) return;
    try {
      await adminAPI.deleteUser(userId);
      toast.success("User deleted.");
      fetchAll();
    } catch { toast.error("Delete failed."); }
  };

  if (loading) return (
    <div style={{ minHeight: "calc(100vh - 64px)", display: "flex",
      alignItems: "center", justifyContent: "center" }}>
      <div style={{ textAlign: "center" }}>
        <div style={{ width: 40, height: 40, border: "3px solid #dcfce7",
          borderTop: "3px solid #1A5C1A", borderRadius: "50%",
          animation: "spin 0.8s linear infinite", margin: "0 auto 16px" }} />
        <p style={{ color: "#64748b" }}>Loading dashboard...</p>
      </div>
      <style>{`@keyframes spin { to { transform: rotate(360deg); } }`}</style>
    </div>
  );

  return (
    <div style={{ minHeight: "calc(100vh - 64px)",
      background: "linear-gradient(160deg, #f0fdf4 0%, #f8fafc 100%)",
      padding: "32px 20px" }}>
      <div style={{ maxWidth: 1100, margin: "0 auto" }}>

        {/* Header */}
        <div style={{ display: "flex", alignItems: "center", gap: 12, marginBottom: 28 }}>
          <div style={{ width: 44, height: 44, borderRadius: 12,
            background: "#fef9c3", display: "flex",
            alignItems: "center", justifyContent: "center" }}>
            <Shield size={22} color="#ca8a04" />
          </div>
          <div>
            <h1 style={{ fontSize: 24, fontWeight: 800, color: "#0f172a", margin: 0 }}>
              Admin Dashboard
            </h1>
            <p style={{ fontSize: 13, color: "#64748b", margin: 0 }}>
              Manage users, diseases, and monitor system activity
            </p>
          </div>
        </div>

        {/* Tabs */}
        <div style={{ display: "flex", gap: 4, marginBottom: 24,
          background: "#f1f5f9", padding: 4, borderRadius: 12,
          width: "fit-content" }}>
          {["overview", "users", "predictions"].map((t) => (
            <Tab key={t} label={t.charAt(0).toUpperCase() + t.slice(1)}
              active={tab === t} onClick={() => setTab(t)} />
          ))}
        </div>

        {/* ── OVERVIEW TAB ── */}
        {tab === "overview" && stats && (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }}>

            {/* Stat cards */}
            <div style={{ display: "grid",
              gridTemplateColumns: "repeat(auto-fill, minmax(220px, 1fr))",
              gap: 16, marginBottom: 28 }}>
              <StatCard icon={<Users size={24} color="#1A5C1A" />}
                label="Total Users" value={stats.users.total}
                color="#1A5C1A" bg="#dcfce7" />
              <StatCard icon={<CheckCircle size={24} color="#0369a1" />}
                label="Active Users" value={stats.users.active}
                color="#0369a1" bg="#dbeafe" />
              <StatCard icon={<Activity size={24} color="#7c3aed" />}
                label="Total Predictions" value={stats.predictions.total}
                color="#7c3aed" bg="#ede9fe" />
              <StatCard icon={<Leaf size={24} color="#ca8a04" />}
                label="Disease Classes" value={stats.diseases.total}
                color="#ca8a04" bg="#fef9c3" />
            </div>

            {/* Top diseases chart */}
            {stats.top_diseases?.length > 0 && (
              <div style={{ background: "#fff", borderRadius: 20, padding: "24px",
                boxShadow: "0 1px 8px rgba(0,0,0,0.06)", marginBottom: 20 }}>
                <h3 style={{ fontSize: 16, fontWeight: 700, color: "#1e293b",
                  margin: "0 0 20px", display: "flex", alignItems: "center", gap: 8 }}>
                  <BarChart2 size={18} color="#1A5C1A" /> Top 5 Most Detected Diseases
                </h3>
                <ResponsiveContainer width="100%" height={220}>
                  <BarChart data={stats.top_diseases} layout="vertical"
                    margin={{ left: 80 }}>
                    <XAxis type="number" tick={{ fontSize: 12 }} />
                    <YAxis type="category" dataKey="name"
                      tick={{ fontSize: 11 }} width={160}
                      tickFormatter={(v) => v.split(" ").slice(0, 3).join(" ")} />
                    <Tooltip
                      contentStyle={{ borderRadius: 10, fontSize: 12 }}
                      formatter={(v) => [v, "Predictions"]} />
                    <Bar dataKey="count" radius={[0, 6, 6, 0]}>
                      {stats.top_diseases.map((_, i) => (
                        <Cell key={i} fill={
                          ["#1A5C1A","#2D8A2D","#4ade80","#86efac","#bbf7d0"][i]
                        } />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>
            )}

            {/* Feedback summary */}
            {Object.keys(stats.feedback_summary || {}).length > 0 && (
              <div style={{ background: "#fff", borderRadius: 20, padding: "24px",
                boxShadow: "0 1px 8px rgba(0,0,0,0.06)" }}>
                <h3 style={{ fontSize: 16, fontWeight: 700, color: "#1e293b",
                  margin: "0 0 16px" }}>
                  📊 User Feedback Summary
                </h3>
                <div style={{ display: "flex", gap: 16, flexWrap: "wrap" }}>
                  {Object.entries(stats.feedback_summary).map(([type, count]) => (
                    <div key={type} style={{
                      flex: 1, minWidth: 140, background: "#f8fafc",
                      borderRadius: 12, padding: "16px 20px", textAlign: "center",
                    }}>
                      <div style={{ fontSize: 28, fontWeight: 800, color: "#0f172a" }}>
                        {count}
                      </div>
                      <div style={{ fontSize: 13, color: "#64748b" }}>{type}</div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </motion.div>
        )}

        {/* ── USERS TAB ── */}
        {tab === "users" && (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
            <div style={{ background: "#fff", borderRadius: 20, overflow: "hidden",
              boxShadow: "0 1px 8px rgba(0,0,0,0.06)" }}>
              <div style={{ overflowX: "auto" }}>
                <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 13 }}>
                  <thead>
                    <tr style={{ background: "#f8fafc" }}>
                      {["ID", "Username", "Email", "Role", "Status", "Joined", "Actions"]
                        .map((h) => (
                          <th key={h} style={{ padding: "14px 16px", textAlign: "left",
                            fontWeight: 700, color: "#374151", borderBottom: "1px solid #e2e8f0",
                            whiteSpace: "nowrap" }}>
                            {h}
                          </th>
                        ))}
                    </tr>
                  </thead>
                  <tbody>
                    {users.map((u, i) => (
                      <tr key={u.id} style={{
                        background: i % 2 === 0 ? "#fff" : "#f8fafc",
                        transition: "background 0.1s",
                      }}>
                        <td style={{ padding: "12px 16px", color: "#94a3b8" }}>#{u.id}</td>
                        <td style={{ padding: "12px 16px", fontWeight: 600,
                          color: "#1e293b" }}>{u.username}</td>
                        <td style={{ padding: "12px 16px", color: "#475569" }}>{u.email}</td>
                        <td style={{ padding: "12px 16px" }}>
                          <span style={{
                            background: u.role === "admin" ? "#fef9c3" : "#dcfce7",
                            color:      u.role === "admin" ? "#854d0e" : "#166534",
                            borderRadius: 99, padding: "2px 10px",
                            fontSize: 11, fontWeight: 700,
                          }}>
                            {u.role === "admin" ? "👑 Admin" : "🌿 User"}
                          </span>
                        </td>
                        <td style={{ padding: "12px 16px" }}>
                          <span style={{
                            background: u.is_active ? "#dcfce7" : "#fee2e2",
                            color:      u.is_active ? "#166534" : "#991b1b",
                            borderRadius: 99, padding: "2px 10px",
                            fontSize: 11, fontWeight: 700,
                          }}>
                            {u.is_active ? "Active" : "Inactive"}
                          </span>
                        </td>
                        <td style={{ padding: "12px 16px", color: "#94a3b8" }}>
                          {new Date(u.created_at).toLocaleDateString("en-IN")}
                        </td>
                        <td style={{ padding: "12px 16px" }}>
                          <div style={{ display: "flex", gap: 6 }}>
                            <button
                              onClick={() => handleActivate(u.id, !u.is_active)}
                              title={u.is_active ? "Deactivate" : "Activate"}
                              style={{ padding: "6px 10px", borderRadius: 8,
                                border: "none", cursor: "pointer",
                                background: u.is_active ? "#fee2e2" : "#dcfce7",
                                color:      u.is_active ? "#dc2626" : "#16a34a",
                              }}>
                              {u.is_active
                                ? <XCircle size={15} />
                                : <CheckCircle size={15} />}
                            </button>
                            <button onClick={() => handleDelete(u.id)}
                              title="Delete user"
                              style={{ padding: "6px 10px", borderRadius: 8,
                                border: "none", cursor: "pointer",
                                background: "#fee2e2", color: "#dc2626" }}>
                              <Trash2 size={15} />
                            </button>
                          </div>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </motion.div>
        )}

        {/* ── PREDICTIONS TAB ── */}
        {tab === "predictions" && (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
            <div style={{ background: "#fff", borderRadius: 20, overflow: "hidden",
              boxShadow: "0 1px 8px rgba(0,0,0,0.06)" }}>
              <div style={{ overflowX: "auto" }}>
                <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 13 }}>
                  <thead>
                    <tr style={{ background: "#f8fafc" }}>
                      {["ID","User","Disease","Confidence","Feedback","Time","Date"]
                        .map((h) => (
                          <th key={h} style={{ padding: "14px 16px", textAlign: "left",
                            fontWeight: 700, color: "#374151",
                            borderBottom: "1px solid #e2e8f0", whiteSpace: "nowrap" }}>
                            {h}
                          </th>
                        ))}
                    </tr>
                  </thead>
                  <tbody>
                    {preds.map((p, i) => (
                      <tr key={p.id} style={{ background: i % 2 === 0 ? "#fff" : "#f8fafc" }}>
                        <td style={{ padding: "12px 16px", color: "#94a3b8" }}>#{p.id}</td>
                        <td style={{ padding: "12px 16px", fontWeight: 600,
                          color: "#1e293b" }}>User #{p.user_id}</td>
                        <td style={{ padding: "12px 16px", color: "#475569",
                          maxWidth: 200, overflow: "hidden", textOverflow: "ellipsis",
                          whiteSpace: "nowrap" }}>
                          {p.disease_label?.replace(/_/g, " ").replace("___", " – ") || "—"}
                        </td>
                        <td style={{ padding: "12px 16px" }}>
                          <span style={{
                            fontWeight: 700,
                            color: p.confidence >= 85 ? "#166534"
                                 : p.confidence >= 70 ? "#92400e" : "#991b1b",
                          }}>
                            {p.confidence?.toFixed(1)}%
                          </span>
                        </td>
                        <td style={{ padding: "12px 16px" }}>
                          {p.feedback ? (
                            <span style={{ fontSize: 11, fontWeight: 600,
                              color: p.feedback === "Correct" ? "#166534"
                                   : p.feedback === "Incorrect" ? "#991b1b" : "#92400e" }}>
                              {p.feedback}
                            </span>
                          ) : <span style={{ color: "#d1d5db" }}>—</span>}
                        </td>
                        <td style={{ padding: "12px 16px", color: "#94a3b8" }}>
                          {p.processing_time?.toFixed(2)}s
                        </td>
                        <td style={{ padding: "12px 16px", color: "#94a3b8",
                          whiteSpace: "nowrap" }}>
                          {new Date(p.predicted_at).toLocaleDateString("en-IN")}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </motion.div>
        )}
      </div>
    </div>
  );
}
