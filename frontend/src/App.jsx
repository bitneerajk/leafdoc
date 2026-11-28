/**
 * LeafDoc – App.jsx
 * Root component with React Router setup and route protection.
 */

import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import { Toaster } from "react-hot-toast";
import useAuthStore from "./services/authStore";

// Pages
import LandingPage   from "./pages/LandingPage";
import LoginPage     from "./pages/LoginPage";
import RegisterPage  from "./pages/RegisterPage";
import UploadPage    from "./pages/UploadPage";
import ResultPage    from "./pages/ResultPage";
import HistoryPage   from "./pages/HistoryPage";
import ProfilePage   from "./pages/ProfilePage";
import AdminPage     from "./pages/AdminPage";
import NotFoundPage  from "./pages/NotFoundPage";

// Layout
import Navbar from "./components/Navbar";


// ── Route guard ───────────────────────────────────────────────────────────────
function PrivateRoute({ children }) {
  const isAuthenticated = useAuthStore((s) => s.isAuthenticated());
  return isAuthenticated ? children : <Navigate to="/login" replace />;
}

function AdminRoute({ children }) {
  const isAdmin = useAuthStore((s) => s.isAdmin());
  const isAuth  = useAuthStore((s) => s.isAuthenticated());
  if (!isAuth)  return <Navigate to="/login"     replace />;
  if (!isAdmin) return <Navigate to="/dashboard" replace />;
  return children;
}

function GuestRoute({ children }) {
  const isAuthenticated = useAuthStore((s) => s.isAuthenticated());
  return isAuthenticated ? <Navigate to="/dashboard" replace /> : children;
}


// ── App ───────────────────────────────────────────────────────────────────────
export default function App() {
  return (
    <BrowserRouter>
      {/* Toast notifications */}
      <Toaster
        position="top-right"
        toastOptions={{
          duration: 4000,
          style: {
            borderRadius: "10px",
            fontFamily:   "Inter, sans-serif",
            fontSize:     "14px",
          },
          success: { iconTheme: { primary: "#1A5C1A", secondary: "#fff" } },
          error:   { iconTheme: { primary: "#dc2626", secondary: "#fff" } },
        }}
      />

      <Routes>
        {/* ── Public ── */}
        <Route path="/" element={<LandingPage />} />

        <Route path="/login" element={
          <GuestRoute><LoginPage /></GuestRoute>
        } />

        <Route path="/register" element={
          <GuestRoute><RegisterPage /></GuestRoute>
        } />

        {/* ── Protected (user) ── */}
        <Route path="/dashboard" element={
          <PrivateRoute>
            <Navbar />
            <UploadPage />
          </PrivateRoute>
        } />

        <Route path="/result/:predictionId" element={
          <PrivateRoute>
            <Navbar />
            <ResultPage />
          </PrivateRoute>
        } />

        <Route path="/history" element={
          <PrivateRoute>
            <Navbar />
            <HistoryPage />
          </PrivateRoute>
        } />

        <Route path="/profile" element={
          <PrivateRoute>
            <Navbar />
            <ProfilePage />
          </PrivateRoute>
        } />

        {/* ── Admin only ── */}
        <Route path="/admin" element={
          <AdminRoute>
            <Navbar />
            <AdminPage />
          </AdminRoute>
        } />

        {/* ── 404 ── */}
        <Route path="*" element={<NotFoundPage />} />
      </Routes>
    </BrowserRouter>
  );
}
