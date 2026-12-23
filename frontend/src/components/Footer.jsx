/**
 * LeafDoc – Footer.jsx
 * Slim credit and disclaimer strip shown at the bottom of every page.
 * Kept as plain English on purpose, so it reads the same in every language.
 */
export default function Footer() {
  return (
    <footer
      role="contentinfo"
      style={{
        background: "#0f172a",
        color: "#94a3b8",
        textAlign: "center",
        fontSize: 12.5,
        lineHeight: 1.7,
        padding: "12px 16px",
        borderTop: "1px solid #1e293b",
      }}
    >
      <div>
        <strong style={{ color: "#e2e8f0" }}>Developed By:</strong> Neeraj Kumar
      </div>
      <div>
        <strong style={{ color: "#e2e8f0" }}>Disclaimer:</strong> This is an
        Educational Practical project.
      </div>
    </footer>
  );
}
