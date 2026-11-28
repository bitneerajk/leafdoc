# LeafDoc – Free Cloud Deployment Guide

Stack: **Colab** (train) → **Neon** (Postgres) → **Render** (FastAPI API) → **Vercel** (React UI). All free tiers.

## 1. Train the model (Google Colab, free T4 GPU)
1. Make this repo **public** (or put a token in the clone URL – never share a notebook containing a token).
2. Open `ml/colab/LeafDoc_Training_Colab.ipynb` in Colab → Runtime → T4 GPU → Run all.
3. It downloads PlantVillage (TFDS, ~828 MB), splits 70/15/15, trains MobileNetV2, converts to TFLite and downloads a zip.
4. Unzip and copy `leafdoc_model.tflite` and `class_labels.json` into `backend/app/models/`.
5. Note the **real test accuracy** printed (also in `metadata.json`) – put these measured numbers in report Chapter 5.
6. Remove `*.tflite` from `.gitignore` if you want to commit the model (≈ 3–10 MB), then commit it.

## 2. Database (Neon)
1. neon.tech → new project → copy the connection string (`postgresql://...neon.tech/...?sslmode=require`).
2. Paste it as-is; the app converts it to the asyncpg form automatically.
3. Seed from your computer (creates tables, 14 crops, 38 diseases, admin user):
   ```
   cd backend
   export DATABASE_URL="<neon string>"
   export ADMIN_PASSWORD="<choose a strong password>"
   python -m app.db.seed
   ```
   If `ADMIN_PASSWORD` is unset a random one is printed **once**.

## 3. API (Render)
1. render.com → New → Blueprint → select this repo (uses `render.yaml`).
2. Set `DATABASE_URL` (Neon string) and `ALLOWED_ORIGINS` (temporarily `*`-free: use your Vercel URL after step 4).
3. Deploy. Check `https://<service>.onrender.com/health` → `model_loaded: true`, `database: connected`.

## 4. Frontend (Vercel)
1. vercel.com → Import repo → Root Directory `frontend`.
2. Environment variable `VITE_API_URL=https://<service>.onrender.com`.
3. Deploy, then set Render's `ALLOWED_ORIGINS` to the Vercel URL and redeploy the API.

## Free-tier caveats
- Render sleeps after 15 min idle: first request takes 30+ s.
- Render disk is ephemeral: uploaded leaf images vanish on restart (predictions in the DB remain).
- 512 MB RAM: that is why production uses TFLite (`requirements-prod.txt`, no TensorFlow).
- Verify `PYTHON_VERSION` in `render.yaml` and dashboard labels against current Render docs.
