# Shades production image (Phase 13): the built website and the API in one image. The same image
# runs the worker with a different command. Build context: the root folder that holds backend/ and
# frontend/ (see deploy/compose.prod.yml). Works on Arm (AWS t4g, Oracle Ampere) and x86.

# ── 1. Build the website ──────────────────────────────────────────────────────────────────────
FROM node:24-bookworm-slim AS web
WORKDIR /src/frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY frontend/ ./
# Vite bakes these into the JavaScript at build time; they come from deploy/.env.prod.
ARG VITE_API_URL
ARG VITE_MAPBOX_TOKEN
ARG VITE_GOOGLE_CLIENT_ID=
ARG VITE_ANALYTICS_PROVIDER=
ARG VITE_ANALYTICS_SRC=
ARG VITE_ANALYTICS_SITE_ID=
ARG VITE_ANALYTICS_DASHBOARD_URL=
ENV VITE_API_URL=$VITE_API_URL \
    VITE_MAPBOX_TOKEN=$VITE_MAPBOX_TOKEN \
    VITE_GOOGLE_CLIENT_ID=$VITE_GOOGLE_CLIENT_ID \
    VITE_GOOGLE_AUTH_MOCK=false \
    VITE_ANALYTICS_PROVIDER=$VITE_ANALYTICS_PROVIDER \
    VITE_ANALYTICS_SRC=$VITE_ANALYTICS_SRC \
    VITE_ANALYTICS_SITE_ID=$VITE_ANALYTICS_SITE_ID \
    VITE_ANALYTICS_DASHBOARD_URL=$VITE_ANALYTICS_DASHBOARD_URL
RUN test -n "$VITE_API_URL" || (echo "VITE_API_URL is empty: set it in deploy/.env.prod" && exit 1)
RUN npm run build

# ── 2. The API (and worker) ───────────────────────────────────────────────────────────────────
FROM node:24-bookworm-slim AS app
ENV NODE_ENV=production
WORKDIR /app/backend
COPY backend/package.json backend/package-lock.json ./
# Installed on Linux, so native packages (the share-card renderer) get their Linux/Arm builds.
RUN npm ci --omit=dev --no-audit --no-fund && npm cache clean --force
COPY backend/ ./
COPY --from=web /src/frontend/dist /app/frontend/dist
ENV FRONTEND_DIST_DIR=/app/frontend/dist \
    SERVE_FRONTEND=true \
    PORT=5000
USER node
EXPOSE 5000
HEALTHCHECK --interval=15s --timeout=5s --start-period=40s --retries=5 \
  CMD node -e "fetch('http://127.0.0.1:5000/api/v1/health').then(r=>process.exit(r.ok?0:1)).catch(()=>process.exit(1))"
CMD ["node", "server.js"]
