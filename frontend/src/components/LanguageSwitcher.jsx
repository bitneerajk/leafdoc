/**
 * LeafDoc – Language switcher
 * A compact dropdown shown at the top right of every page. It uses a native
 * <select>, so it works with touch, keyboard and screen readers, and the
 * phone shows its own large picker.
 */

import { Languages, ChevronDown } from "lucide-react";
import { AVAILABLE_LANGUAGES, useLanguageStore, useT } from "../i18n";

export default function LanguageSwitcher({ compact = false }) {
  const t           = useT();
  const language    = useLanguageStore((s) => s.language);
  const setLanguage = useLanguageStore((s) => s.setLanguage);

  return (
    <label title={t("common.language")}
      style={{
        position: "relative", display: "inline-flex", alignItems: "center", gap: 6,
        background: "#f0fdf4", border: "1.5px solid #bbf7d0", borderRadius: 10,
        padding: compact ? "6px 8px" : "6px 10px", cursor: "pointer",
        color: "#166534", fontSize: 13, fontWeight: 600, flexShrink: 0,
      }}>
      <Languages size={16} aria-hidden="true" />
      <span style={{ position: "absolute", width: 1, height: 1, overflow: "hidden",
        clip: "rect(0 0 0 0)" }}>{t("common.language")}</span>
      <select
        value={language}
        onChange={(e) => setLanguage(e.target.value)}
        style={{
          appearance: "none", WebkitAppearance: "none", background: "transparent",
          border: "none", outline: "none", color: "inherit", font: "inherit",
          paddingRight: 16, cursor: "pointer",
        }}>
        {AVAILABLE_LANGUAGES.map((l) => (
          <option key={l.code} value={l.code}>{l.native}</option>
        ))}
      </select>
      <ChevronDown size={14} aria-hidden="true"
        style={{ position: "absolute", right: 8, pointerEvents: "none" }} />
    </label>
  );
}
