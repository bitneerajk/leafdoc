/**
 * LeafDoc – Languages (i18n)
 *
 * Small, dependency-free translation layer.
 *
 *   const t = useT();
 *   t("upload.title")                 -> text in the chosen language
 *   t("upload.dropHint", { max: 5 })  -> fills {max} in the text
 *
 * The chosen language is saved in the browser (localStorage) and used on
 * every page. Any key missing from a language falls back to English, so a
 * new language can be added gradually.
 *
 * ADDING A LANGUAGE (e.g. Punjabi):
 *   1. Copy locales/en.js to locales/pa.js and translate the values.
 *   2. Add the Punjabi names to the `pa` entry of each disease in diseases.js
 *      (optional; English is used until then).
 *   3. Import it below and add it to MESSAGES, and set `ready: true` for
 *      it in LANGUAGES.
 */

import { useEffect } from "react";
import { create } from "zustand";
import { persist } from "zustand/middleware";

import en       from "./locales/en";
import hi       from "./locales/hi";
import hinglish from "./locales/hinglish";
import { DISEASE_NAMES, CROP_NAMES } from "./diseases";

// Every language LeafDoc supports or plans to. Only `ready` ones are offered.
// `html` is the code for <html lang>, which helps screen readers and fonts.
export const LANGUAGES = [
  { code: "en",       native: "English",  english: "English",  html: "en",    ready: true  },
  { code: "hi",       native: "हिन्दी",     english: "Hindi",    html: "hi",    ready: true  },
  { code: "hinglish", native: "Hinglish", english: "Hinglish", html: "hi-Latn", ready: true },
  // Planned next:
  { code: "pa", native: "ਪੰਜਾਬੀ",  english: "Punjabi",   html: "pa", ready: false },
  { code: "bn", native: "বাংলা",   english: "Bengali",   html: "bn", ready: false },
  { code: "mr", native: "मराठी",   english: "Marathi",   html: "mr", ready: false },
  { code: "ta", native: "தமிழ்",   english: "Tamil",     html: "ta", ready: false },
  { code: "te", native: "తెలుగు",  english: "Telugu",    html: "te", ready: false },
  { code: "kn", native: "ಕನ್ನಡ",   english: "Kannada",   html: "kn", ready: false },
  { code: "ml", native: "മലയാളം", english: "Malayalam", html: "ml", ready: false },
];

export const AVAILABLE_LANGUAGES = LANGUAGES.filter((l) => l.ready);

const MESSAGES = { en, hi, hinglish };

// First visit: Hindi if the browser is set to Hindi, otherwise English.
const initialLanguage = () => {
  const nav = (typeof navigator !== "undefined" && navigator.language) || "en";
  return nav.toLowerCase().startsWith("hi") ? "hi" : "en";
};

export const useLanguageStore = create(
  persist(
    (set) => ({
      language:    initialLanguage(),
      setLanguage: (code) => {
        if (MESSAGES[code]) set({ language: code });
      },
    }),
    { name: "leafdoc-language" }
  )
);

const lookup = (messages, key) =>
  key.split(".").reduce((obj, part) => (obj == null ? undefined : obj[part]), messages);

const fill = (text, vars) =>
  vars ? text.replace(/\{(\w+)\}/g, (m, name) => (name in vars ? String(vars[name]) : m)) : text;

/** Translate outside React (e.g. in stores). */
export function translate(key, vars, language = useLanguageStore.getState().language) {
  const text = lookup(MESSAGES[language], key) ?? lookup(en, key);
  if (text == null) return key;
  return typeof text === "string" ? fill(text, vars) : text;
}

/** Hook: returns t(key, vars) for the current language and re-renders on change. */
export function useT() {
  const language = useLanguageStore((s) => s.language);
  return (key, vars) => translate(key, vars, language);
}

export function useLanguage() {
  return useLanguageStore((s) => s.language);
}

/** Keep <html lang> in step with the chosen language. Call once in App. */
export function useHtmlLang() {
  const language = useLanguage();
  useEffect(() => {
    const meta = LANGUAGES.find((l) => l.code === language);
    document.documentElement.lang = meta?.html || "en";
  }, [language]);
}

// ── Messages that come from the server in English ────────────────────────────
/** Show a known server/API message in the chosen language; unknown ones as-is. */
export function translateServerMessage(message, language = useLanguageStore.getState().language) {
  if (!message || typeof message !== "string") return message;
  const key = Object.keys(en.server).find((k) => en.server[k] === message.trim());
  return key ? translate(`server.${key}`, undefined, language) : message;
}

// ── Crop and disease names ───────────────────────────────────────────────────
const prettify = (s) => (s || "").replace(/_/g, " ").replace(/\s+/g, " ").trim();

/** Localised { crop, disease } for a PlantVillage class label. */
export function diseaseName(classLabel, language = useLanguageStore.getState().language) {
  const [cropPart, diseasePart] = (classLabel || "").split("___");
  const entry = DISEASE_NAMES[classLabel];
  const crop  = CROP_NAMES[cropPart];
  return {
    crop:    crop?.[language]    || crop?.en    || prettify(cropPart) || "?",
    disease: entry?.[language]   || entry?.en   || prettify(diseasePart) || "?",
  };
}

/** Localised crop name from a crop key such as "Tomato" or "Corn_(maize)". */
export function cropName(cropKey, language = useLanguageStore.getState().language) {
  const crop = CROP_NAMES[cropKey];
  return crop?.[language] || crop?.en || prettify(cropKey);
}
