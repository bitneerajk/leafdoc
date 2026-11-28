# ── LeafDoc Frontend – Dockerfile ─────────────────────────────
# Multi-stage: Node build → Nginx serve

# ── Stage 1: Build React app ────────────────────────────────────
FROM node:20-alpine AS builder

WORKDIR /app

COPY package*.json ./
RUN npm ci --silent

COPY . .
RUN npm run build

# ── Stage 2: Serve with Nginx ───────────────────────────────────
FROM nginx:1.25-alpine AS runtime

# Copy built React app
COPY --from=builder /app/dist /usr/share/nginx/html

# Nginx config for React Router (SPA)
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
