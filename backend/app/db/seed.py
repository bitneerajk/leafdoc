"""
LeafDoc – Database Seed Script
Populates database with all 14 crops and 38 PlantVillage disease records.
Run once after creating the database:
    python -m app.db.seed
"""

import asyncio
import logging
from app.db.session import AsyncSessionLocal, init_db
from app.db.models import Crop, Disease, User, UserRole, SeverityLevel
from app.services.auth_service import hash_password
from app.db.seed_india import CROPS_INDIA, DISEASES_INDIA

logger = logging.getLogger(__name__)

# ── Crop data ─────────────────────────────────────────────────────────────────
CROPS = [
    {"name": "Apple",       "scientific_name": "Malus domestica",           "family": "Rosaceae",     "season": "Summer-Fall"},
    {"name": "Blueberry",   "scientific_name": "Vaccinium corymbosum",      "family": "Ericaceae",    "season": "Summer"},
    {"name": "Cherry",      "scientific_name": "Prunus avium",              "family": "Rosaceae",     "season": "Summer"},
    {"name": "Corn",        "scientific_name": "Zea mays",                  "family": "Poaceae",      "season": "Summer"},
    {"name": "Grape",       "scientific_name": "Vitis vinifera",            "family": "Vitaceae",     "season": "Summer-Fall"},
    {"name": "Orange",      "scientific_name": "Citrus sinensis",           "family": "Rutaceae",     "season": "Winter"},
    {"name": "Peach",       "scientific_name": "Prunus persica",            "family": "Rosaceae",     "season": "Summer"},
    {"name": "Pepper",      "scientific_name": "Capsicum annuum",           "family": "Solanaceae",   "season": "Summer"},
    {"name": "Potato",      "scientific_name": "Solanum tuberosum",         "family": "Solanaceae",   "season": "Spring-Summer"},
    {"name": "Raspberry",   "scientific_name": "Rubus idaeus",              "family": "Rosaceae",     "season": "Summer"},
    {"name": "Soybean",     "scientific_name": "Glycine max",               "family": "Fabaceae",     "season": "Summer"},
    {"name": "Squash",      "scientific_name": "Cucurbita pepo",            "family": "Cucurbitaceae","season": "Summer"},
    {"name": "Strawberry",  "scientific_name": "Fragaria × ananassa",       "family": "Rosaceae",     "season": "Spring-Summer"},
    {"name": "Tomato",      "scientific_name": "Solanum lycopersicum",      "family": "Solanaceae",   "season": "Summer"},
]

# ── Disease data ──────────────────────────────────────────────────────────────
DISEASES = [
    # ── APPLE ────────────────────────────────────────────────────────────────
    {
        "crop": "Apple", "class_label": "Apple___Apple_scab",
        "name": "Apple Scab",
        "description": "Fungal disease causing dark, scaly lesions on leaves and fruit.",
        "cause": "Venturia inaequalis fungus, spreads via spores in wet conditions.",
        "symptoms": "Olive-green to black lesions on leaves; scabby corky spots on fruit surface.",
        "treatment": "Apply fungicide (Captan or Mancozeb) every 7-10 days during wet season. Remove infected leaves.",
        "pesticide": "Captan 50WP or Mancozeb 75WP",
        "prevention": "Plant resistant varieties; ensure good air circulation; rake and remove fallen leaves.",
        "severity_level": SeverityLevel.HIGH,
    },
    {
        "crop": "Apple", "class_label": "Apple___Black_rot",
        "name": "Apple Black Rot",
        "description": "Fungal disease causing fruit rot, leaf spots, and cankers on branches.",
        "cause": "Botryosphaeria obtusa fungus; overwinters in mummified fruit and cankers.",
        "symptoms": "Purple spots on leaves; rotting fruit with concentric rings; brown sunken cankers on bark.",
        "treatment": "Prune infected branches; apply copper-based fungicide; remove mummified fruit.",
        "pesticide": "Copper hydroxide 50WP or Thiram 75WP",
        "prevention": "Remove dead wood; avoid fruit injuries; maintain good sanitation.",
        "severity_level": SeverityLevel.HIGH,
    },
    {
        "crop": "Apple", "class_label": "Apple___Cedar_apple_rust",
        "name": "Cedar Apple Rust",
        "description": "Fungal disease requiring two host plants: apple and cedar/juniper.",
        "cause": "Gymnosporangium juniperi-virginianae; spores spread from nearby cedar trees.",
        "symptoms": "Bright orange-yellow spots on upper leaf surface; tube-like structures on undersides.",
        "treatment": "Apply fungicide at pink bud stage; remove nearby cedar host trees if possible.",
        "pesticide": "Myclobutanil (Eagle) or Propiconazole",
        "prevention": "Plant resistant cultivars; avoid planting near juniper/cedar trees.",
        "severity_level": SeverityLevel.MEDIUM,
    },
    {
        "crop": "Apple", "class_label": "Apple___healthy",
        "name": "Healthy Apple",
        "description": "No disease detected. The apple plant appears healthy.",
        "cause": None, "symptoms": "Normal green leaves with no spots or lesions.",
        "treatment": "Continue regular care: pruning, fertilization, and watering.",
        "pesticide": None, "prevention": "Maintain soil health, adequate irrigation, and annual pruning.",
        "severity_level": SeverityLevel.LOW, "is_healthy": True,
    },
    # ── BLUEBERRY ─────────────────────────────────────────────────────────────
    {
        "crop": "Blueberry", "class_label": "Blueberry___healthy",
        "name": "Healthy Blueberry",
        "description": "No disease detected. Blueberry plant is healthy.",
        "cause": None, "symptoms": "Glossy green leaves with normal coloration.",
        "treatment": "Regular watering and acidic soil maintenance (pH 4.5–5.5).",
        "pesticide": None, "prevention": "Maintain acidic soil; avoid overhead irrigation.",
        "severity_level": SeverityLevel.LOW, "is_healthy": True,
    },
    # ── CHERRY ────────────────────────────────────────────────────────────────
    {
        "crop": "Cherry", "class_label": "Cherry_(including_sour)___Powdery_mildew",
        "name": "Cherry Powdery Mildew",
        "description": "Fungal disease forming white powdery coating on leaves.",
        "cause": "Podosphaera clandestina; thrives in warm, dry conditions with high humidity.",
        "symptoms": "White powdery patches on young leaves; leaf curling and distortion; stunted growth.",
        "treatment": "Apply sulfur-based or potassium bicarbonate fungicide. Improve air circulation.",
        "pesticide": "Wettable Sulfur 80WP or Myclobutanil",
        "prevention": "Avoid dense planting; prune for airflow; avoid excess nitrogen.",
        "severity_level": SeverityLevel.MEDIUM,
    },
    {
        "crop": "Cherry", "class_label": "Cherry_(including_sour)___healthy",
        "name": "Healthy Cherry",
        "description": "No disease detected. Cherry plant is healthy.",
        "cause": None, "symptoms": "Deep green, shiny leaves; normal fruit development.",
        "treatment": "Regular care: annual pruning, balanced fertilization.",
        "pesticide": None, "prevention": "Proper spacing and annual dormant sprays.",
        "severity_level": SeverityLevel.LOW, "is_healthy": True,
    },
    # ── CORN ──────────────────────────────────────────────────────────────────
    {
        "crop": "Corn", "class_label": "Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot",
        "name": "Gray Leaf Spot",
        "description": "Major foliar disease of corn causing significant yield losses.",
        "cause": "Cercospora zeae-maydis fungus; favored by warm, humid, cloudy weather.",
        "symptoms": "Rectangular tan-to-gray lesions parallel to leaf veins; leaves turn gray and dry.",
        "treatment": "Apply strobilurin or triazole fungicide at disease onset. Plant resistant hybrids.",
        "pesticide": "Azoxystrobin (Quadris) or Propiconazole",
        "prevention": "Crop rotation; tillage to reduce debris; plant resistant hybrids.",
        "severity_level": SeverityLevel.HIGH,
    },
    {
        "crop": "Corn", "class_label": "Corn_(maize)___Common_rust_",
        "name": "Common Rust",
        "description": "Fungal disease producing rust-colored pustules on corn leaves.",
        "cause": "Puccinia sorghi; windborne spores from infected plants.",
        "symptoms": "Small, circular to elongated cinnamon-brown pustules on both leaf surfaces.",
        "treatment": "Apply fungicide (Mancozeb) if infection is severe before tasseling.",
        "pesticide": "Mancozeb 75WP or Chlorothalonil",
        "prevention": "Plant resistant hybrids; early planting to avoid peak spore periods.",
        "severity_level": SeverityLevel.MEDIUM,
    },
    {
        "crop": "Corn", "class_label": "Corn_(maize)___Northern_Leaf_Blight",
        "name": "Northern Leaf Blight",
        "description": "Serious foliar fungal disease reducing photosynthesis and grain fill.",
        "cause": "Setosphaeria turcica (formerly Exserohilum turcicum).",
        "symptoms": "Long, elliptical gray-green to tan lesions (up to 6 inches); cigar-shaped.",
        "treatment": "Apply strobilurin fungicide before 50% tassel emergence.",
        "pesticide": "Azoxystrobin + Propiconazole (Quilt Xcel)",
        "prevention": "Resistant hybrids; crop rotation; deep tillage of infected debris.",
        "severity_level": SeverityLevel.HIGH,
    },
    {
        "crop": "Corn", "class_label": "Corn_(maize)___healthy",
        "name": "Healthy Corn",
        "description": "No disease detected. Corn plant is healthy.",
        "cause": None, "symptoms": "Dark green, erect leaves with no lesions or discoloration.",
        "treatment": "Regular irrigation and balanced NPK fertilization.",
        "pesticide": None, "prevention": "Crop rotation and proper spacing.",
        "severity_level": SeverityLevel.LOW, "is_healthy": True,
    },
    # ── GRAPE ─────────────────────────────────────────────────────────────────
    {
        "crop": "Grape", "class_label": "Grape___Black_rot",
        "name": "Grape Black Rot",
        "description": "Devastating fungal disease destroying grape berries.",
        "cause": "Guignardia bidwellii; spreads in warm, wet weather during spring/summer.",
        "symptoms": "Brown circular leaf spots; berries shrivel into hard black mummies.",
        "treatment": "Apply myclobutanil or mancozeb fungicide from bud break through veraison.",
        "pesticide": "Myclobutanil (Rally) or Mancozeb",
        "prevention": "Remove mummified fruit; prune for airflow; apply dormant copper spray.",
        "severity_level": SeverityLevel.HIGH,
    },
    {
        "crop": "Grape", "class_label": "Grape___Esca_(Black_Measles)",
        "name": "Esca (Black Measles)",
        "description": "Complex fungal trunk disease causing vine decline.",
        "cause": "Complex of fungi including Phaeomoniella chlamydospora and Phaeoacremonium.",
        "symptoms": "Tiger-stripe leaf pattern; dark berries with water-soaked appearance; sudden wilting.",
        "treatment": "No curative treatment. Remove infected wood; apply wound sealant after pruning.",
        "pesticide": "Wound sealant (Topsin-M paste)",
        "prevention": "Protect pruning wounds; avoid large cuts; use clean pruning tools.",
        "severity_level": SeverityLevel.HIGH,
    },
    {
        "crop": "Grape", "class_label": "Grape___Leaf_blight_(Isariopsis_Leaf_Spot)",
        "name": "Isariopsis Leaf Spot",
        "description": "Fungal disease causing angular leaf spots in grapes.",
        "cause": "Pseudocercospora vitis (formerly Isariopsis clavispora).",
        "symptoms": "Irregular dark brown spots with yellow halos on upper leaf surface.",
        "treatment": "Apply copper-based or mancozeb fungicide.",
        "pesticide": "Copper oxychloride 50WP",
        "prevention": "Good canopy management; remove infected leaves; avoid overhead irrigation.",
        "severity_level": SeverityLevel.MEDIUM,
    },
    {
        "crop": "Grape", "class_label": "Grape___healthy",
        "name": "Healthy Grape",
        "description": "No disease detected. Grapevine is healthy.",
        "cause": None, "symptoms": "Lush green leaves; normal berry development.",
        "treatment": "Regular pruning and balanced fertilization.",
        "pesticide": None, "prevention": "Proper trellis management and annual dormant spray.",
        "severity_level": SeverityLevel.LOW, "is_healthy": True,
    },
    # ── ORANGE ────────────────────────────────────────────────────────────────
    {
        "crop": "Orange", "class_label": "Orange___Haunglongbing_(Citrus_greening)",
        "name": "Huanglongbing (Citrus Greening)",
        "description": "Most devastating citrus disease worldwide; no cure exists.",
        "cause": "Candidatus Liberibacter asiaticus bacteria; spread by Asian citrus psyllid insect.",
        "symptoms": "Blotchy mottling of leaves; lopsided bitter fruit; yellow shoot (huanglongbing).",
        "treatment": "No cure. Remove and destroy infected trees. Control psyllid vector with insecticide.",
        "pesticide": "Imidacloprid or Thiamethoxam for psyllid control",
        "prevention": "Use certified disease-free planting material; control psyllid population; quarantine.",
        "severity_level": SeverityLevel.HIGH,
    },
    # ── PEACH ─────────────────────────────────────────────────────────────────
    {
        "crop": "Peach", "class_label": "Peach___Bacterial_spot",
        "name": "Peach Bacterial Spot",
        "description": "Serious bacterial disease causing leaf and fruit spots.",
        "cause": "Xanthomonas arboricola pv. pruni bacteria; spread by rain splash and wind.",
        "symptoms": "Small, water-soaked lesions on leaves becoming angular brown spots; fruit pitting.",
        "treatment": "Apply copper-based bactericide at bud swell. Avoid wetting foliage.",
        "pesticide": "Copper hydroxide 50WP (Kocide)",
        "prevention": "Plant resistant cultivars; windbreaks; avoid overhead irrigation.",
        "severity_level": SeverityLevel.MEDIUM,
    },
    {
        "crop": "Peach", "class_label": "Peach___healthy",
        "name": "Healthy Peach",
        "description": "No disease detected. Peach tree is healthy.",
        "cause": None, "symptoms": "Bright green lance-shaped leaves with no spots.",
        "treatment": "Annual dormant pruning and copper spray program.",
        "pesticide": None, "prevention": "Good sanitation; thinning fruit for airflow.",
        "severity_level": SeverityLevel.LOW, "is_healthy": True,
    },
    # ── PEPPER ────────────────────────────────────────────────────────────────
    {
        "crop": "Pepper", "class_label": "Pepper,_bell___Bacterial_spot",
        "name": "Pepper Bacterial Spot",
        "description": "Common bacterial disease of pepper causing leaf and fruit damage.",
        "cause": "Xanthomonas campestris pv. vesicatoria; spreads in warm, wet conditions.",
        "symptoms": "Small, water-soaked lesions; brown spots with yellow halos; premature leaf drop.",
        "treatment": "Apply copper-based bactericide weekly. Remove infected plant material.",
        "pesticide": "Copper hydroxide + Mancozeb (fixed copper)",
        "prevention": "Use disease-free seed; crop rotation; avoid overhead watering.",
        "severity_level": SeverityLevel.MEDIUM,
    },
    {
        "crop": "Pepper", "class_label": "Pepper,_bell___healthy",
        "name": "Healthy Pepper",
        "description": "No disease detected. Bell pepper plant is healthy.",
        "cause": None, "symptoms": "Glossy green leaves with strong upright growth.",
        "treatment": "Regular watering and balanced fertilization.",
        "pesticide": None, "prevention": "Crop rotation and resistant variety selection.",
        "severity_level": SeverityLevel.LOW, "is_healthy": True,
    },
    # ── POTATO ────────────────────────────────────────────────────────────────
    {
        "crop": "Potato", "class_label": "Potato___Early_blight",
        "name": "Potato Early Blight",
        "description": "Fungal disease causing dark leaf spots and reducing yield.",
        "cause": "Alternaria solani; favored by warm temperatures and alternating wet/dry periods.",
        "symptoms": "Dark brown circular spots with concentric rings (target-board pattern) on older leaves.",
        "treatment": "Apply chlorothalonil or mancozeb fungicide every 7-10 days.",
        "pesticide": "Chlorothalonil (Bravo) or Mancozeb 75WP",
        "prevention": "Crop rotation; remove infected debris; adequate plant spacing.",
        "severity_level": SeverityLevel.MEDIUM,
    },
    {
        "crop": "Potato", "class_label": "Potato___Late_blight",
        "name": "Potato Late Blight",
        "description": "Devastating water mould disease — caused the Irish Potato Famine (1845).",
        "cause": "Phytophthora infestans oomycete; spreads rapidly in cool, wet conditions.",
        "symptoms": "Pale green water-soaked lesions on leaves turning brown; white mold on undersides; tuber rot.",
        "treatment": "Apply metalaxyl or cymoxanil fungicide immediately. Remove infected plants.",
        "pesticide": "Metalaxyl + Mancozeb (Ridomil Gold) or Cymoxanil",
        "prevention": "Plant certified seed; hilling soil; destroy cull piles; avoid overhead irrigation.",
        "severity_level": SeverityLevel.HIGH,
    },
    {
        "crop": "Potato", "class_label": "Potato___healthy",
        "name": "Healthy Potato",
        "description": "No disease detected. Potato plant is healthy.",
        "cause": None, "symptoms": "Dark green compound leaves; strong stems; normal tuber development.",
        "treatment": "Hilling and adequate irrigation during tuber development.",
        "pesticide": None, "prevention": "Use certified seed potatoes and practice crop rotation.",
        "severity_level": SeverityLevel.LOW, "is_healthy": True,
    },
    # ── RASPBERRY / SOYBEAN / SQUASH ─────────────────────────────────────────
    {
        "crop": "Raspberry", "class_label": "Raspberry___healthy",
        "name": "Healthy Raspberry",
        "description": "No disease detected. Raspberry plant is healthy.",
        "cause": None, "symptoms": "Vibrant green leaves with normal cane growth.",
        "treatment": "Annual primocane thinning and mulching.",
        "pesticide": None, "prevention": "Good air circulation and annual pruning.",
        "severity_level": SeverityLevel.LOW, "is_healthy": True,
    },
    {
        "crop": "Soybean", "class_label": "Soybean___healthy",
        "name": "Healthy Soybean",
        "description": "No disease detected. Soybean plant is healthy.",
        "cause": None, "symptoms": "Trifoliate green leaves with normal nodule formation.",
        "treatment": "Balanced NPK fertilization and proper irrigation.",
        "pesticide": None, "prevention": "Inoculant for nitrogen fixation; crop rotation.",
        "severity_level": SeverityLevel.LOW, "is_healthy": True,
    },
    {
        "crop": "Squash", "class_label": "Squash___Powdery_mildew",
        "name": "Squash Powdery Mildew",
        "description": "Most common disease of cucurbits causing white powdery growth on leaves.",
        "cause": "Podosphaera xanthii; thrives in warm days, cool nights, and dry conditions.",
        "symptoms": "White powdery spots on upper leaf surface; yellowing and premature leaf drop.",
        "treatment": "Apply potassium bicarbonate, neem oil, or sulfur fungicide.",
        "pesticide": "Wettable Sulfur or Potassium Bicarbonate (Kaligreen)",
        "prevention": "Resistant varieties; avoid overhead watering; improve air circulation.",
        "severity_level": SeverityLevel.MEDIUM,
    },
    # ── STRAWBERRY ────────────────────────────────────────────────────────────
    {
        "crop": "Strawberry", "class_label": "Strawberry___Leaf_scorch",
        "name": "Strawberry Leaf Scorch",
        "description": "Fungal disease causing small purple spots that merge to scorch the leaf.",
        "cause": "Diplocarpon earliana (formerly Marssonina fragariae).",
        "symptoms": "Irregular purple-red spots on upper leaf; spots merge; leaves turn brown and die.",
        "treatment": "Apply captan or copper fungicide at first sign of disease.",
        "pesticide": "Captan 50WP or Copper oxychloride",
        "prevention": "Remove old infected leaves; avoid overhead irrigation; good plant spacing.",
        "severity_level": SeverityLevel.MEDIUM,
    },
    {
        "crop": "Strawberry", "class_label": "Strawberry___healthy",
        "name": "Healthy Strawberry",
        "description": "No disease detected. Strawberry plant is healthy.",
        "cause": None, "symptoms": "Bright green leaves with white flowers and red fruit.",
        "treatment": "Regular runner removal and renovation after harvest.",
        "pesticide": None, "prevention": "Use certified plants; mulch to prevent soil splash.",
        "severity_level": SeverityLevel.LOW, "is_healthy": True,
    },
    # ── TOMATO ────────────────────────────────────────────────────────────────
    {
        "crop": "Tomato", "class_label": "Tomato___Bacterial_spot",
        "name": "Tomato Bacterial Spot",
        "description": "Bacterial disease causing leaf, stem, and fruit spots.",
        "cause": "Xanthomonas spp.; spread by water splash and infected transplants.",
        "symptoms": "Small, dark brown water-soaked spots on leaves; raised scabby spots on fruit.",
        "treatment": "Apply copper bactericide weekly. Use disease-free transplants.",
        "pesticide": "Copper hydroxide 50WP + Mancozeb tank mix",
        "prevention": "Certified disease-free seed; drip irrigation; crop rotation.",
        "severity_level": SeverityLevel.MEDIUM,
    },
    {
        "crop": "Tomato", "class_label": "Tomato___Early_blight",
        "name": "Tomato Early Blight",
        "description": "Common fungal disease causing characteristic target-spot lesions.",
        "cause": "Alternaria solani; survives on infected crop debris in soil.",
        "symptoms": "Dark brown concentric ring lesions on lower leaves; yellow halo around spots.",
        "treatment": "Apply chlorothalonil or mancozeb every 7-10 days; remove lower infected leaves.",
        "pesticide": "Chlorothalonil (Bravo) or Mancozeb 75WP",
        "prevention": "Mulching; stake plants; avoid wetting foliage; crop rotation.",
        "severity_level": SeverityLevel.MEDIUM,
    },
    {
        "crop": "Tomato", "class_label": "Tomato___Late_blight",
        "name": "Tomato Late Blight",
        "description": "Destructive disease that can destroy the entire crop within days.",
        "cause": "Phytophthora infestans; same pathogen as potato late blight.",
        "symptoms": "Pale green water-soaked lesions on leaves/stems; white mold; rapid collapse.",
        "treatment": "Apply metalaxyl + mancozeb immediately. Remove and destroy infected plants.",
        "pesticide": "Metalaxyl (Ridomil Gold) or Cymoxanil 8% + Mancozeb 64%",
        "prevention": "Avoid overhead irrigation; stake plants; destroy infected debris.",
        "severity_level": SeverityLevel.HIGH,
    },
    {
        "crop": "Tomato", "class_label": "Tomato___Leaf_Mold",
        "name": "Tomato Leaf Mold",
        "description": "Fungal disease common in greenhouses and humid outdoor conditions.",
        "cause": "Passalora fulva (Cladosporium fulvum); thrives above 85% relative humidity.",
        "symptoms": "Pale green/yellow spots on upper leaf; olive-green to gray velvety mold below.",
        "treatment": "Apply chlorothalonil or mancozeb. Improve ventilation in greenhouses.",
        "pesticide": "Chlorothalonil or Copper-based fungicide",
        "prevention": "Reduce humidity; stake and prune for airflow; resistant varieties.",
        "severity_level": SeverityLevel.MEDIUM,
    },
    {
        "crop": "Tomato", "class_label": "Tomato___Septoria_leaf_spot",
        "name": "Septoria Leaf Spot",
        "description": "Common fungal disease causing leaf spots that spread upward from the soil.",
        "cause": "Septoria lycopersici; spreads by water splash; survives on infected debris.",
        "symptoms": "Small circular spots with white/gray centers and dark borders on lower leaves.",
        "treatment": "Apply chlorothalonil or mancozeb; remove infected lower leaves.",
        "pesticide": "Chlorothalonil 75WP or Mancozeb 75WP",
        "prevention": "Mulching; stake plants; drip irrigation; crop rotation every 3 years.",
        "severity_level": SeverityLevel.MEDIUM,
    },
    {
        "crop": "Tomato", "class_label": "Tomato___Spider_mites Two-spotted_spider_mite",
        "name": "Spider Mites (Two-Spotted)",
        "description": "Pest infestation causing stippling and bronzing of tomato leaves.",
        "cause": "Tetranychus urticae mite; thrives in hot, dry conditions.",
        "symptoms": "Fine stippling/speckling on leaves; yellowing; fine webbing on undersides; leaf drop.",
        "treatment": "Apply miticide (abamectin or bifenazate). Spray undersides of leaves. Introduce predatory mites.",
        "pesticide": "Abamectin (Vertimec) or Bifenazate (Floramite)",
        "prevention": "Adequate watering; avoid dusty conditions; introduce Phytoseiulus persimilis.",
        "severity_level": SeverityLevel.MEDIUM,
    },
    {
        "crop": "Tomato", "class_label": "Tomato___Target_Spot",
        "name": "Tomato Target Spot",
        "description": "Fungal disease producing concentric ring lesions on leaves and fruit.",
        "cause": "Corynespora cassiicola; favored by high humidity and warm temperatures.",
        "symptoms": "Brown circular spots with concentric rings; yellowing of surrounding tissue.",
        "treatment": "Apply azoxystrobin or difenoconazole fungicide.",
        "pesticide": "Azoxystrobin (Amistar) or Difenoconazole (Score)",
        "prevention": "Remove lower infected leaves; ensure good air movement; avoid leaf wetness.",
        "severity_level": SeverityLevel.MEDIUM,
    },
    {
        "crop": "Tomato", "class_label": "Tomato___Tomato_Yellow_Leaf_Curl_Virus",
        "name": "Tomato Yellow Leaf Curl Virus (TYLCV)",
        "description": "Viral disease spread by whiteflies causing severe stunting and yield loss.",
        "cause": "Tomato yellow leaf curl virus (TYLCV); transmitted by silverleaf whitefly.",
        "symptoms": "Upward leaf curling; yellowing of leaf margins; stunted growth; flower drop.",
        "treatment": "No cure. Remove infected plants. Control whitefly vector with insecticide.",
        "pesticide": "Imidacloprid or Thiamethoxam for whitefly control",
        "prevention": "Use resistant varieties; reflective mulch; yellow sticky traps; control whiteflies.",
        "severity_level": SeverityLevel.HIGH,
    },
    {
        "crop": "Tomato", "class_label": "Tomato___Tomato_mosaic_virus",
        "name": "Tomato Mosaic Virus (ToMV)",
        "description": "Highly contagious viral disease spread by contact and infected seeds.",
        "cause": "Tomato mosaic virus (ToMV); extremely stable; survives on tools and hands.",
        "symptoms": "Mosaic mottling of leaves (light/dark green patches); distorted leaves; stunted growth.",
        "treatment": "No cure. Remove and destroy infected plants. Disinfect all tools with 10% bleach.",
        "pesticide": "No pesticide effective — prevention is key",
        "prevention": "Use virus-free certified seeds; disinfect tools; wash hands; resistant varieties.",
        "severity_level": SeverityLevel.HIGH,
    },
    {
        "crop": "Tomato", "class_label": "Tomato___healthy",
        "name": "Healthy Tomato",
        "description": "No disease detected. Tomato plant is healthy.",
        "cause": None, "symptoms": "Deep green compound leaves; strong stems; normal flower and fruit development.",
        "treatment": "Regular watering, staking, and balanced NPK fertilization.",
        "pesticide": None, "prevention": "Crop rotation; mulching; drip irrigation; proper spacing.",
        "severity_level": SeverityLevel.LOW, "is_healthy": True,
    },
]


async def seed_database():
    async with AsyncSessionLocal() as db:
        try:
            print("🌱 Starting database seed ...")

            # ── Admin user ────────────────────────────────────────────────────
            from sqlalchemy import select
            existing = (await db.execute(
                select(User).where(User.email == "admin@leafdoc.ai")
            )).scalar_one_or_none()

            import os
            if existing and os.getenv("RESET_ADMIN_PASSWORD", "").lower() == "true" and os.getenv("ADMIN_PASSWORD"):
                existing.password_hash = hash_password(os.getenv("ADMIN_PASSWORD"))
                existing.is_active = True
                print("✅ Admin password reset from ADMIN_PASSWORD")

            if not existing:
                import secrets
                # Never ship a fixed, well-known admin password to a public site.
                admin_pw = os.getenv("ADMIN_PASSWORD") or secrets.token_urlsafe(12)
                admin = User(
                    username      = "admin",
                    email         = "admin@leafdoc.ai",
                    password_hash = hash_password(admin_pw),
                    full_name     = "LeafDoc Admin",
                    role          = UserRole.ADMIN,
                    is_active     = True,
                )
                db.add(admin)
                await db.flush()
                print("✅ Admin user created: admin@leafdoc.ai")
                if not os.getenv("ADMIN_PASSWORD"):
                    print(f"   One-time admin password (save it now): {admin_pw}")

            # ── Crops ─────────────────────────────────────────────────────────
            crop_map = {}
            for crop_data in CROPS + CROPS_INDIA:
                existing = (await db.execute(
                    select(Crop).where(Crop.name == crop_data["name"])
                )).scalar_one_or_none()
                if not existing:
                    crop = Crop(**crop_data)
                    db.add(crop)
                    await db.flush()
                    crop_map[crop_data["name"]] = crop.id
                    print(f"   🌱 Crop: {crop_data['name']}")
                else:
                    crop_map[crop_data["name"]] = existing.id

            print(f"✅ {len(CROPS) + len(CROPS_INDIA)} crops seeded")

            # ── Diseases ──────────────────────────────────────────────────────
            disease_count = 0
            for d in DISEASES + DISEASES_INDIA:
                existing = (await db.execute(
                    select(Disease).where(Disease.class_label == d["class_label"])
                )).scalar_one_or_none()

                if not existing:
                    disease = Disease(
                        crop_id        = crop_map[d["crop"]],
                        class_label    = d["class_label"],
                        name           = d["name"],
                        description    = d.get("description"),
                        cause          = d.get("cause"),
                        symptoms       = d.get("symptoms"),
                        treatment      = d.get("treatment"),
                        pesticide      = d.get("pesticide"),
                        prevention     = d.get("prevention"),
                        severity_level = d.get("severity_level", SeverityLevel.MEDIUM),
                        is_healthy     = d.get("is_healthy", False),
                    )
                    db.add(disease)
                    disease_count += 1

            await db.commit()
            print(f"✅ {disease_count} diseases seeded")
            print("🎉 Database seed complete!")

        except Exception as e:
            await db.rollback()
            print(f"❌ Seed failed: {e}")
            raise


if __name__ == "__main__":
    asyncio.run(init_db())
    asyncio.run(seed_database())
