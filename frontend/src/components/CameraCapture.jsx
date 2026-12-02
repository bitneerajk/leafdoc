/**
 * LeafDoc – Camera capture
 * Live camera preview (getUserMedia) with a shutter button. The captured frame
 * is returned to the parent as a JPEG File, so it goes through the same
 * prediction flow as an uploaded photo.
 */

import { useEffect, useRef, useState } from "react";
import { motion } from "framer-motion";
import { Camera, X, RefreshCw, AlertCircle } from "lucide-react";
import { useT } from "../i18n";

const MAX_EDGE = 1600; // longest side of the saved photo, in pixels

/** Draw a video frame or image onto a canvas, scaled so the longest side ≤ MAX_EDGE. */
export function drawScaled(source, width, height) {
  const scale  = Math.min(1, MAX_EDGE / Math.max(width, height));
  const canvas = document.createElement("canvas");
  canvas.width  = Math.round(width * scale);
  canvas.height = Math.round(height * scale);
  canvas.getContext("2d").drawImage(source, 0, 0, canvas.width, canvas.height);
  return canvas;
}

export function canvasToFile(canvas, name = `leaf-photo-${Date.now()}.jpg`) {
  return new Promise((resolve, reject) => {
    canvas.toBlob(
      (blob) => (blob ? resolve(new File([blob], name, { type: "image/jpeg" }))
                      : reject(new Error("Could not create the photo."))),
      "image/jpeg",
      0.9,
    );
  });
}

/** Shrink a photo taken with the phone's camera app (often 4–8 MB) before upload. */
export async function shrinkImageFile(file) {
  const url = URL.createObjectURL(file);
  try {
    const img = await new Promise((resolve, reject) => {
      const i = new Image();
      i.onload  = () => resolve(i);
      i.onerror = () => reject(new Error("Could not read the photo."));
      i.src = url;
    });
    const canvas = drawScaled(img, img.naturalWidth, img.naturalHeight);
    return await canvasToFile(canvas, file.name.replace(/\.\w+$/, "") + ".jpg");
  } finally {
    URL.revokeObjectURL(url);
  }
}

export default function CameraCapture({ onCapture, onClose, onUnavailable }) {
  const videoRef  = useRef(null);
  const streamRef = useRef(null);
  const [facing,  setFacing]  = useState("environment");
  const [ready,   setReady]   = useState(false);
  const [error,   setError]   = useState(null);
  const [canFlip, setCanFlip] = useState(false);
  const t = useT();

  // Start (or restart) the camera whenever the facing direction changes
  useEffect(() => {
    let cancelled = false;

    async function start() {
      setReady(false);
      setError(null);
      if (!navigator.mediaDevices?.getUserMedia) {
        onUnavailable?.(t("camera.unsupported"));
        return;
      }
      try {
        const stream = await navigator.mediaDevices.getUserMedia({
          video: { facingMode: { ideal: facing }, width: { ideal: 1920 }, height: { ideal: 1080 } },
          audio: false,
        });
        if (cancelled) { stream.getTracks().forEach((t) => t.stop()); return; }
        streamRef.current = stream;
        if (videoRef.current) {
          videoRef.current.srcObject = stream;
          await videoRef.current.play().catch(() => {});
        }
        const devices = await navigator.mediaDevices.enumerateDevices();
        setCanFlip(devices.filter((d) => d.kind === "videoinput").length > 1);
        setReady(true);
      } catch (err) {
        const msg = err?.name === "NotAllowedError"
          ? t("camera.denied")
          : err?.name === "NotFoundError"
            ? t("camera.notFound")
            : t("camera.failed");
        setError(msg);
      }
    }

    start();
    return () => {
      cancelled = true;
      streamRef.current?.getTracks().forEach((t) => t.stop());
      streamRef.current = null;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [facing, onUnavailable]);   // not `t`: switching language must not restart the camera

  // Close on Escape
  useEffect(() => {
    const onKey = (e) => e.key === "Escape" && onClose();
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [onClose]);

  const capture = async () => {
    const video = videoRef.current;
    if (!video || !video.videoWidth) return;
    try {
      const canvas = drawScaled(video, video.videoWidth, video.videoHeight);
      const file   = await canvasToFile(canvas);
      onCapture(file);
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <div role="dialog" aria-modal="true" aria-label={t("camera.dialogLabel")}
      style={{
        position: "fixed", inset: 0, zIndex: 1000, background: "rgba(15,23,42,0.85)",
        display: "flex", alignItems: "center", justifyContent: "center", padding: 16,
      }}>
      <motion.div initial={{ opacity: 0, scale: 0.96 }} animate={{ opacity: 1, scale: 1 }}
        style={{ width: "100%", maxWidth: 640, background: "#0f172a", borderRadius: 20,
          overflow: "hidden", boxShadow: "0 20px 50px rgba(0,0,0,0.4)" }}>

        {/* Title bar */}
        <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between",
          padding: "12px 16px", color: "#fff" }}>
          <span style={{ fontWeight: 700, fontSize: 15 }}>{t("camera.title")}</span>
          <button onClick={onClose} aria-label={t("camera.close")}
            style={{ background: "none", border: "none", cursor: "pointer", padding: 4 }}>
            <X size={22} color="#fff" />
          </button>
        </div>

        {/* Preview */}
        <div style={{ position: "relative", background: "#000", aspectRatio: "4 / 3" }}>
          <video ref={videoRef} playsInline muted autoPlay
            style={{ width: "100%", height: "100%", objectFit: "cover",
              transform: facing === "user" ? "scaleX(-1)" : "none" }} />

          {/* Framing guide */}
          {ready && !error && (
            <div style={{ position: "absolute", inset: "12%", border: "2px dashed rgba(255,255,255,0.7)",
              borderRadius: 18, pointerEvents: "none" }} />
          )}

          {!ready && !error && (
            <div style={{ position: "absolute", inset: 0, display: "flex", alignItems: "center",
              justifyContent: "center", color: "#cbd5e1", fontSize: 14 }}>
              {t("camera.starting")}
            </div>
          )}

          {error && (
            <div style={{ position: "absolute", inset: 0, display: "flex", flexDirection: "column",
              alignItems: "center", justifyContent: "center", gap: 10, padding: 24,
              color: "#fecaca", textAlign: "center", fontSize: 14 }}>
              <AlertCircle size={28} />
              <span>{error}</span>
            </div>
          )}
        </div>

        {/* Controls */}
        <div style={{ display: "flex", alignItems: "center", justifyContent: "center",
          gap: 24, padding: "16px 16px 20px" }}>
          {canFlip ? (
            <button onClick={() => setFacing((f) => (f === "environment" ? "user" : "environment"))}
              aria-label={t("camera.switch")}
              style={{ width: 44, height: 44, borderRadius: "50%", border: "1.5px solid #334155",
                background: "#1e293b", cursor: "pointer", display: "flex",
                alignItems: "center", justifyContent: "center" }}>
              <RefreshCw size={18} color="#fff" />
            </button>
          ) : <span style={{ width: 44 }} />}

          <button onClick={capture} disabled={!ready || !!error} aria-label={t("camera.capture")}
            style={{ width: 68, height: 68, borderRadius: "50%", border: "4px solid #fff",
              background: ready && !error ? "#22c55e" : "#475569",
              cursor: ready && !error ? "pointer" : "not-allowed",
              display: "flex", alignItems: "center", justifyContent: "center" }}>
            <Camera size={26} color="#fff" />
          </button>

          <span style={{ width: 44 }} />
        </div>
        <p style={{ margin: 0, padding: "0 16px 16px", textAlign: "center",
          color: "#94a3b8", fontSize: 12 }}>
          {t("camera.hint")}
        </p>
      </motion.div>
    </div>
  );
}
