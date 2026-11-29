/**
 * LeafDoc – Upload Page
 * Core feature: leaf photo from upload (drag-and-drop / browse) or live camera
 * capture, then prediction.
 */

import { useState, useCallback, useRef } from "react";
import { useNavigate } from "react-router-dom";
import { useDropzone } from "react-dropzone";
import { motion, AnimatePresence } from "framer-motion";
import toast from "react-hot-toast";
import { Upload, Leaf, Camera, AlertCircle, X } from "lucide-react";
import { diseaseAPI } from "../services/api";
import CameraCapture, { shrinkImageFile } from "../components/CameraCapture";

const MAX_SIZE_MB = 5;
const ACCEPTED    = { "image/jpeg": [], "image/png": [], "image/webp": [] };

export default function UploadPage() {
  const navigate = useNavigate();

  const [file,       setFile]       = useState(null);
  const [preview,    setPreview]    = useState(null);
  const [loading,    setLoading]    = useState(false);
  const [progress,   setProgress]   = useState(0);
  const [error,      setError]      = useState(null);
  const [showCamera, setShowCamera] = useState(false);
  const nativeCameraRef = useRef(null);

  const selectPhoto = (f) => {
    setError(null);
    setProgress(0);
    setFile(f);
    setPreview(URL.createObjectURL(f));
  };

  // ── Camera ────────────────────────────────────────────────────────────────
  // Phones/tablets: open the device camera app directly (input capture).
  // Laptops/desktops: show a live webcam preview with a shutter button.
  const openCamera = () => {
    setError(null);
    const touchDevice = window.matchMedia?.("(pointer: coarse)").matches;
    if (touchDevice || !navigator.mediaDevices?.getUserMedia) {
      nativeCameraRef.current?.click();
    } else {
      setShowCamera(true);
    }
  };

  const onNativeCapture = async (e) => {
    const f = e.target.files?.[0];
    e.target.value = "";            // allow taking another photo later
    if (!f) return;
    if (!f.type.startsWith("image/")) {
      setError("That file is not a photo. Please try again.");
      return;
    }
    try {
      selectPhoto(await shrinkImageFile(f));   // phone photos are often > 5 MB
    } catch (err) {
      setError(err.message || "Could not read the photo.");
    }
  };

  const onCameraCapture = useCallback((f) => {
    setShowCamera(false);
    selectPhoto(f);
    toast.success("Photo captured 📷");
  }, []);

  const onCameraClose = useCallback(() => setShowCamera(false), []);

  const onCameraUnavailable = useCallback((msg) => {
    setShowCamera(false);
    setError(msg + " You can upload a photo instead.");
  }, []);

  // ── Dropzone ──────────────────────────────────────────────────────────────
  const onDrop = useCallback((accepted, rejected) => {
    setError(null);

    if (rejected.length > 0) {
      const err = rejected[0].errors[0];
      if (err.code === "file-too-large")
        setError(`File is too large. Maximum size is ${MAX_SIZE_MB}MB.`);
      else if (err.code === "file-invalid-type")
        setError("Invalid file type. Please upload JPG, PNG, or WEBP.");
      else
        setError("Invalid file. Please try again.");
      return;
    }

    if (accepted.length > 0) {
      selectPhoto(accepted[0]);
    }
  }, []);

  const { getRootProps, getInputProps, isDragActive, isDragReject } = useDropzone({
    onDrop,
    accept:   ACCEPTED,
    maxSize:  MAX_SIZE_MB * 1024 * 1024,
    maxFiles: 1,
    multiple: false,
  });

  const clearFile = () => {
    setFile(null);
    setPreview(null);
    setError(null);
    setProgress(0);
  };

  // ── Predict ───────────────────────────────────────────────────────────────
  const handlePredict = async () => {
    if (!file) return;
    setLoading(true);
    setError(null);
    setProgress(0);

    // Fake progress animation while waiting for model
    const progressInterval = setInterval(() => {
      setProgress((p) => (p < 85 ? p + Math.random() * 12 : p));
    }, 300);

    try {
      const formData = new FormData();
      formData.append("file", file);

      const res = await diseaseAPI.predict(formData);
      clearInterval(progressInterval);
      setProgress(100);

      toast.success("Analysis complete! 🌿");

      // Navigate to result page with data
      setTimeout(() => {
        navigate(`/result/${res.data.id}`, { state: { result: res.data } });
      }, 500);

    } catch (err) {
      clearInterval(progressInterval);
      setProgress(0);
      const msg = err.response?.data?.detail || "Prediction failed. Please try again.";
      setError(msg);
      toast.error(msg);
    } finally {
      setLoading(false);
    }
  };

  // ── Dropzone border color ─────────────────────────────────────────────────
  const borderColor = isDragReject ? "#dc2626"
                    : isDragActive  ? "#1A5C1A"
                    : file          ? "#1A5C1A"
                    : "#d1d5db";

  return (
    <div style={{
      minHeight: "calc(100vh - 64px)",
      background: "linear-gradient(160deg, #f0fdf4 0%, #f8fafc 60%)",
      padding:    "40px 20px",
      display:    "flex",
      alignItems: "flex-start",
      justifyContent: "center",
    }}>
      <div style={{ width: "100%", maxWidth: 680 }}>

        {/* Header */}
        <div style={{ textAlign: "center", marginBottom: 36 }}>
          <div style={{ display: "inline-flex", alignItems: "center", gap: 10,
            background: "#dcfce7", borderRadius: 99, padding: "6px 18px", marginBottom: 16 }}>
            <Leaf size={16} color="#1A5C1A" />
            <span style={{ fontSize: 13, fontWeight: 600, color: "#1A5C1A" }}>
              AI Plant Doctor
            </span>
          </div>
          <h1 style={{ fontSize: 32, fontWeight: 800, color: "#0f172a", margin: "0 0 10px",
            lineHeight: 1.2 }}>
            Detect Plant Disease
          </h1>
          <p style={{ fontSize: 16, color: "#64748b", margin: 0 }}>
            Upload or take a clear photo of a leaf and get instant AI diagnosis
          </p>
        </div>

        {/* Dropzone */}
        <div
          {...getRootProps()}
          style={{
            border:         `2.5px dashed ${borderColor}`,
            borderRadius:   20,
            padding:        file ? 20 : 56,
            textAlign:      "center",
            cursor:         loading ? "not-allowed" : "pointer",
            background:     isDragActive ? "#f0fdf4" : "#fff",
            transition:     "all 0.2s ease",
            boxShadow:      "0 1px 8px rgba(0,0,0,0.06)",
            pointerEvents:  loading ? "none" : "auto",
          }}
        >
          <input {...getInputProps()} />

          <AnimatePresence mode="wait">
            {/* Preview */}
            {file && preview ? (
              <motion.div key="preview"
                initial={{ opacity: 0, scale: 0.96 }}
                animate={{ opacity: 1, scale: 1 }}
                exit={{ opacity: 0 }}
                style={{ position: "relative" }}>

                <img src={preview} alt="Leaf preview"
                  style={{ width: "100%", maxHeight: 340, objectFit: "contain",
                    borderRadius: 14, marginBottom: 14 }} />

                {/* Clear button */}
                {!loading && (
                  <button onClick={(e) => { e.stopPropagation(); clearFile(); }}
                    style={{
                      position: "absolute", top: 8, right: 8,
                      background: "#fff", border: "1.5px solid #e2e8f0",
                      borderRadius: "50%", width: 32, height: 32,
                      display: "flex", alignItems: "center", justifyContent: "center",
                      cursor: "pointer", boxShadow: "0 2px 6px rgba(0,0,0,0.1)",
                    }}>
                    <X size={16} color="#64748b" />
                  </button>
                )}

                <p style={{ fontSize: 13, color: "#64748b", margin: 0 }}>
                  {file.name} · {(file.size / 1024 / 1024).toFixed(2)} MB
                </p>
              </motion.div>

            ) : (
              /* Empty state */
              <motion.div key="empty"
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                exit={{ opacity: 0 }}>
                <div style={{
                  width: 80, height: 80, borderRadius: "50%",
                  background: isDragActive ? "#dcfce7" : "#f1f5f9",
                  display: "flex", alignItems: "center", justifyContent: "center",
                  margin: "0 auto 20px",
                  transition: "background 0.2s",
                }}>
                  {isDragActive
                    ? <Leaf size={36} color="#1A5C1A" />
                    : <Upload size={36} color="#94a3b8" />
                  }
                </div>

                <h3 style={{ fontSize: 18, fontWeight: 700, color: "#1e293b", margin: "0 0 8px" }}>
                  {isDragActive ? "Drop your leaf photo here!" : "Drag & drop a leaf photo"}
                </h3>
                <p style={{ fontSize: 14, color: "#94a3b8", margin: "0 0 20px" }}>
                  or click to browse · JPG, PNG, WEBP · Max {MAX_SIZE_MB}MB
                </p>

                <div style={{ display: "flex", justifyContent: "center", gap: 12 }}>
                  {["📷 Clear photo", "🌿 One leaf", "☀️ Good lighting"].map((tip) => (
                    <span key={tip} style={{
                      background: "#f8fafc", border: "1px solid #e2e8f0",
                      borderRadius: 99, padding: "4px 12px",
                      fontSize: 12, color: "#64748b",
                    }}>
                      {tip}
                    </span>
                  ))}
                </div>
              </motion.div>
            )}
          </AnimatePresence>
        </div>

        {/* Camera capture */}
        <input ref={nativeCameraRef} type="file" accept="image/*" capture="environment"
          onChange={onNativeCapture} style={{ display: "none" }} />

        {!loading && (
          <div style={{ display: "flex", alignItems: "center", gap: 12, marginTop: 16 }}>
            <div style={{ flex: 1, height: 1, background: "#e2e8f0" }} />
            <span style={{ fontSize: 12, color: "#94a3b8", fontWeight: 600 }}>OR</span>
            <div style={{ flex: 1, height: 1, background: "#e2e8f0" }} />
          </div>
        )}
        {!loading && (
          <motion.button type="button" onClick={openCamera}
            whileHover={{ scale: 1.02 }} whileTap={{ scale: 0.98 }}
            style={{
              width: "100%", marginTop: 12, padding: "14px 24px",
              fontSize: 15, fontWeight: 700, borderRadius: 14,
              border: "2px solid #1A5C1A", background: "#fff", color: "#1A5C1A",
              cursor: "pointer", display: "flex", alignItems: "center",
              justifyContent: "center", gap: 10,
            }}>
            <Camera size={20} />
            {file ? "Retake with camera" : "Take a photo with camera"}
          </motion.button>
        )}

        {showCamera && (
          <CameraCapture
            onCapture={onCameraCapture}
            onClose={onCameraClose}
            onUnavailable={onCameraUnavailable} />
        )}

        {/* Error */}
        {error && (
          <motion.div initial={{ opacity: 0, y: -8 }} animate={{ opacity: 1, y: 0 }}
            style={{
              display: "flex", alignItems: "center", gap: 10,
              background: "#fef2f2", border: "1px solid #fecaca",
              borderRadius: 10, padding: "12px 16px", marginTop: 12,
            }}>
            <AlertCircle size={18} color="#dc2626" />
            <span style={{ fontSize: 13.5, color: "#dc2626" }}>{error}</span>
          </motion.div>
        )}

        {/* Progress bar */}
        {loading && (
          <div style={{ marginTop: 16 }}>
            <div style={{ display: "flex", justifyContent: "space-between",
              fontSize: 12, color: "#64748b", marginBottom: 6 }}>
              <span>🧠 Analyzing leaf with AI...</span>
              <span>{Math.round(progress)}%</span>
            </div>
            <div style={{ background: "#e2e8f0", borderRadius: 99, height: 8, overflow: "hidden" }}>
              <motion.div
                animate={{ width: `${progress}%` }}
                transition={{ duration: 0.4 }}
                style={{ height: "100%", borderRadius: 99,
                  background: "linear-gradient(90deg, #1A5C1A, #4ade80)" }}
              />
            </div>
          </div>
        )}

        {/* Predict button */}
        <motion.button
          onClick={handlePredict}
          disabled={!file || loading}
          whileHover={!file || loading ? {} : { scale: 1.02 }}
          whileTap={!file || loading ? {} : { scale: 0.98 }}
          style={{
            width:          "100%",
            marginTop:      20,
            padding:        "16px 24px",
            fontSize:       16,
            fontWeight:     700,
            borderRadius:   14,
            border:         "none",
            cursor:         !file || loading ? "not-allowed" : "pointer",
            background:     !file || loading
                              ? "linear-gradient(135deg, #d1d5db, #e5e7eb)"
                              : "linear-gradient(135deg, #1A5C1A, #2D8A2D)",
            color:          !file || loading ? "#9ca3af" : "#fff",
            transition:     "all 0.2s",
            display:        "flex",
            alignItems:     "center",
            justifyContent: "center",
            gap:            10,
            boxShadow:      file && !loading
                              ? "0 4px 16px rgba(26,92,26,0.35)"
                              : "none",
          }}>
          {loading
            ? (<><div style={{ width: 20, height: 20, border: "2.5px solid rgba(255,255,255,0.3)",
                borderTop: "2.5px solid #fff", borderRadius: "50%",
                animation: "spin 0.8s linear infinite" }} />Analyzing...</>)
            : (<><Leaf size={20} />Detect Disease</>)
          }
        </motion.button>

        {/* Tips */}
        <div style={{ marginTop: 32, display: "grid", gridTemplateColumns: "1fr 1fr 1fr", gap: 12 }}>
          {[
            { icon: "📸", title: "Clear Photo",    desc: "Ensure the leaf fills most of the frame" },
            { icon: "🌿", title: "Single Leaf",    desc: "One leaf per photo for best accuracy" },
            { icon: "☀️", title: "Good Lighting",  desc: "Natural daylight works best" },
          ].map((tip) => (
            <div key={tip.title} style={{
              background: "#fff", borderRadius: 12, padding: "14px 16px",
              border: "1px solid #f1f5f9", textAlign: "center",
            }}>
              <div style={{ fontSize: 24, marginBottom: 6 }}>{tip.icon}</div>
              <div style={{ fontSize: 12, fontWeight: 700, color: "#1e293b", marginBottom: 4 }}>
                {tip.title}
              </div>
              <div style={{ fontSize: 11, color: "#94a3b8", lineHeight: 1.4 }}>
                {tip.desc}
              </div>
            </div>
          ))}
        </div>
      </div>

      <style>{`@keyframes spin { to { transform: rotate(360deg); } }`}</style>
    </div>
  );
}
