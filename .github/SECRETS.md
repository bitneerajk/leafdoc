# 🔐 LeafDoc – GitHub Secrets Setup Guide

Add these secrets in your GitHub repo:
Settings → Secrets and variables → Actions → New repository secret

## Required Secrets

| Secret Name           | Description                              | Example                              |
|:----------------------|:-----------------------------------------|:-------------------------------------|
| `SSH_PRIVATE_KEY`     | Private key to SSH into production server | `-----BEGIN RSA PRIVATE KEY-----...`  |
| `SSH_USER`            | SSH username on production server         | `ubuntu`                             |
| `SSH_HOST`            | Production server IP or hostname          | `65.21.123.456`                      |
| `PRODUCTION_DOMAIN`   | Your production domain                    | `leafdoc.yourdomain.com`             |
| `VITE_API_URL`        | Backend API URL for frontend build        | `https://api.leafdoc.yourdomain.com` |
| `CODECOV_TOKEN`       | Codecov.io token for coverage reports     | `abc123...`                          |

---

## Setting Up Production Server (Ubuntu 22.04)

```bash
# 1. SSH into your server
ssh ubuntu@YOUR_SERVER_IP

# 2. Install Docker & Docker Compose
curl -fsSL https://get.docker.com | sh
sudo usermod -aG docker $USER
newgrp docker

# 3. Create app directory
sudo mkdir -p /opt/leafdoc
sudo chown $USER:$USER /opt/leafdoc

# 4. Create production .env
cat > /opt/leafdoc/.env << EOF
SECRET_KEY=your-super-secret-key-here
JWT_SECRET_KEY=your-jwt-secret-key-here
DATABASE_URL=postgresql+asyncpg://leafdoc_user:leafdoc_pass@db:5432/leafdoc_db
EOF

# 5. Add your SSH public key to authorized_keys
# (So GitHub Actions can SSH in)
echo "YOUR_PUBLIC_KEY" >> ~/.ssh/authorized_keys
```

---

## Free Deployment Options

| Platform    | Cost  | Notes                          | URL                        |
|:------------|:------|:-------------------------------|:---------------------------|
| Railway     | Free  | Easy Docker deploy             | https://railway.app        |
| Render      | Free  | FastAPI + PostgreSQL supported | https://render.com         |
| Fly.io      | Free  | Good for containers            | https://fly.io             |
| Oracle Cloud| Free  | Free VM always                 | https://cloud.oracle.com   |

---

## Deploy to Railway (Easiest)

```bash
# Install Railway CLI
npm install -g @railway/cli

# Login
railway login

# Create project
railway init

# Deploy backend
cd backend
railway up

# Add PostgreSQL
railway add postgresql

# Set environment variables
railway variables set SECRET_KEY=your-secret
railway variables set JWT_SECRET_KEY=your-jwt-secret
```
