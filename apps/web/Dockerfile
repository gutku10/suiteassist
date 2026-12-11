# Build context must be the monorepo root (see docker-compose.yml).
FROM node:20-alpine AS build

WORKDIR /src
COPY packages/types ./packages/types
COPY packages/api-client ./packages/api-client
COPY apps/web ./apps/web

WORKDIR /src/apps/web
ARG VITE_API_BASE_URL=http://localhost:8000
ENV VITE_API_BASE_URL=$VITE_API_BASE_URL
RUN npm ci && npm run build

FROM nginx:1.27-alpine
COPY apps/web/nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /src/apps/web/dist /usr/share/nginx/html
EXPOSE 80
HEALTHCHECK --interval=10s --timeout=3s --retries=5 \
  CMD wget -qO- http://127.0.0.1/health >/dev/null || exit 1
