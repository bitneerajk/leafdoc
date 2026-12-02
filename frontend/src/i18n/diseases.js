/**
 * LeafDoc – Crop and disease names for every language.
 *
 * Keys are the PlantVillage class labels used by the model and the database.
 * To add a language, add its code (e.g. `pa`) to each entry; missing names
 * fall back to English.
 */

import { CROP_NAMES_INDIA, DISEASE_NAMES_INDIA } from "./diseases_india";

const HEALTHY = { en: "Healthy", hi: "स्वस्थ", hinglish: "Healthy (swasth)" };

const CROP_NAMES_PV = {
  "Apple":                   { en: "Apple",            hi: "सेब",              hinglish: "Apple (seb)" },
  "Blueberry":               { en: "Blueberry",        hi: "ब्लूबेरी",          hinglish: "Blueberry" },
  "Cherry_(including_sour)": { en: "Cherry",           hi: "चेरी",             hinglish: "Cherry" },
  "Cherry":                  { en: "Cherry",           hi: "चेरी",             hinglish: "Cherry" },
  "Corn_(maize)":            { en: "Corn (maize)",     hi: "मक्का",            hinglish: "Makka (corn)" },
  "Corn":                    { en: "Corn (maize)",     hi: "मक्का",            hinglish: "Makka (corn)" },
  "Grape":                   { en: "Grape",            hi: "अंगूर",            hinglish: "Angoor (grape)" },
  "Orange":                  { en: "Orange",           hi: "संतरा",            hinglish: "Santra (orange)" },
  "Peach":                   { en: "Peach",            hi: "आड़ू",             hinglish: "Aadu (peach)" },
  "Pepper,_bell":            { en: "Bell pepper",      hi: "शिमला मिर्च",       hinglish: "Shimla mirch" },
  "Potato":                  { en: "Potato",           hi: "आलू",              hinglish: "Aloo (potato)" },
  "Raspberry":               { en: "Raspberry",        hi: "रास्पबेरी",         hinglish: "Raspberry" },
  "Soybean":                 { en: "Soybean",          hi: "सोयाबीन",          hinglish: "Soybean" },
  "Squash":                  { en: "Squash",           hi: "कद्दू (स्क्वैश)",    hinglish: "Kaddu (squash)" },
  "Strawberry":              { en: "Strawberry",       hi: "स्ट्रॉबेरी",         hinglish: "Strawberry" },
  "Tomato":                  { en: "Tomato",           hi: "टमाटर",            hinglish: "Tamatar (tomato)" },
};

const DISEASE_NAMES_PV = {
  "Apple___Apple_scab":        { en: "Apple scab",        hi: "सेब की पपड़ी (स्कैब)",     hinglish: "Apple scab (papdi rog)" },
  "Apple___Black_rot":         { en: "Black rot",         hi: "काला सड़न",               hinglish: "Black rot (kaala sadan)" },
  "Apple___Cedar_apple_rust":  { en: "Cedar apple rust",  hi: "सीडर एप्पल रस्ट (रतुआ)",    hinglish: "Cedar apple rust (ratua)" },
  "Apple___healthy":           HEALTHY,
  "Blueberry___healthy":       HEALTHY,
  "Cherry_(including_sour)___Powdery_mildew":
                               { en: "Powdery mildew",    hi: "चूर्णिल आसिता (पाउडरी मिल्ड्यू)", hinglish: "Powdery mildew (safed chhaarda)" },
  "Cherry_(including_sour)___healthy": HEALTHY,
  "Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot":
                               { en: "Cercospora / gray leaf spot", hi: "सर्कोस्पोरा / धूसर पत्ती धब्बा", hinglish: "Gray leaf spot (patti par dhabbe)" },
  "Corn_(maize)___Common_rust_": { en: "Common rust",     hi: "सामान्य रतुआ (रस्ट)",       hinglish: "Common rust (ratua)" },
  "Corn_(maize)___Northern_Leaf_Blight":
                               { en: "Northern leaf blight", hi: "उत्तरी पत्ती झुलसा",     hinglish: "Northern leaf blight (patti jhulsa)" },
  "Corn_(maize)___healthy":    HEALTHY,
  "Grape___Black_rot":         { en: "Black rot",         hi: "काला सड़न",               hinglish: "Black rot (kaala sadan)" },
  "Grape___Esca_(Black_Measles)":
                               { en: "Esca (black measles)", hi: "एस्का (काला खसरा)",      hinglish: "Esca (black measles)" },
  "Grape___Leaf_blight_(Isariopsis_Leaf_Spot)":
                               { en: "Leaf blight (Isariopsis leaf spot)", hi: "पत्ती झुलसा (आइसैरियोप्सिस धब्बा)", hinglish: "Leaf blight (patti jhulsa)" },
  "Grape___healthy":           HEALTHY,
  "Orange___Haunglongbing_(Citrus_greening)":
                               { en: "Huanglongbing (citrus greening)", hi: "सिट्रस ग्रीनिंग (हुआंगलॉन्गबिंग)", hinglish: "Citrus greening (HLB)" },
  "Peach___Bacterial_spot":    { en: "Bacterial spot",    hi: "जीवाणु धब्बा रोग",        hinglish: "Bacterial spot (jeevanu dhabba)" },
  "Peach___healthy":           HEALTHY,
  "Pepper,_bell___Bacterial_spot":
                               { en: "Bacterial spot",    hi: "जीवाणु धब्बा रोग",        hinglish: "Bacterial spot (jeevanu dhabba)" },
  "Pepper,_bell___healthy":    HEALTHY,
  "Potato___Early_blight":     { en: "Early blight",      hi: "अगेती झुलसा",             hinglish: "Early blight (agaiti jhulsa)" },
  "Potato___Late_blight":      { en: "Late blight",       hi: "पछेती झुलसा",             hinglish: "Late blight (pachheti jhulsa)" },
  "Potato___healthy":          HEALTHY,
  "Raspberry___healthy":       HEALTHY,
  "Soybean___healthy":         HEALTHY,
  "Squash___Powdery_mildew":   { en: "Powdery mildew",    hi: "चूर्णिल आसिता (पाउडरी मिल्ड्यू)", hinglish: "Powdery mildew (safed chhaarda)" },
  "Strawberry___Leaf_scorch":  { en: "Leaf scorch",       hi: "पत्ती झुलसन",             hinglish: "Leaf scorch (patti jhulsan)" },
  "Strawberry___healthy":      HEALTHY,
  "Tomato___Bacterial_spot":   { en: "Bacterial spot",    hi: "जीवाणु धब्बा रोग",        hinglish: "Bacterial spot (jeevanu dhabba)" },
  "Tomato___Early_blight":     { en: "Early blight",      hi: "अगेती झुलसा",             hinglish: "Early blight (agaiti jhulsa)" },
  "Tomato___Late_blight":      { en: "Late blight",       hi: "पछेती झुलसा",             hinglish: "Late blight (pachheti jhulsa)" },
  "Tomato___Leaf_Mold":        { en: "Leaf mold",         hi: "पत्ती फफूंद",              hinglish: "Leaf mold (patti phaphoond)" },
  "Tomato___Septoria_leaf_spot":
                               { en: "Septoria leaf spot", hi: "सेप्टोरिया पत्ती धब्बा",   hinglish: "Septoria leaf spot (patti dhabba)" },
  "Tomato___Spider_mites Two-spotted_spider_mite":
                               { en: "Spider mites (two-spotted)", hi: "मकड़ी घुन (स्पाइडर माइट)", hinglish: "Spider mites (makdi ghun)" },
  "Tomato___Target_Spot":      { en: "Target spot",       hi: "टारगेट धब्बा रोग",         hinglish: "Target spot (gol dhabbe)" },
  "Tomato___Tomato_Yellow_Leaf_Curl_Virus":
                               { en: "Yellow leaf curl virus", hi: "पीली पत्ती मोड़ विषाणु",  hinglish: "Yellow leaf curl virus (patti marod)" },
  "Tomato___Tomato_mosaic_virus":
                               { en: "Mosaic virus",      hi: "मोज़ेक विषाणु",            hinglish: "Mosaic virus" },
  "Tomato___healthy":          HEALTHY,
};

export const CROP_NAMES    = { ...CROP_NAMES_PV, ...CROP_NAMES_INDIA };
export const DISEASE_NAMES = { ...DISEASE_NAMES_PV, ...DISEASE_NAMES_INDIA };
