FROM node:22.21.1-bookworm-slim AS build
WORKDIR /web
COPY apps/frontend/package.json apps/frontend/package-lock.json ./
RUN npm ci
COPY apps/frontend/src ./src
COPY apps/frontend/public ./public
COPY apps/frontend/tsconfig.json apps/frontend/vite.config.ts apps/frontend/index.html ./
RUN npm run build

FROM caddy:2.10.2-alpine
COPY --from=build /web/dist /srv
COPY deploy/linux/Caddyfile.proxy deploy/linux/Caddyfile.https /etc/caddy/
COPY deploy/linux/routes.caddy /etc/caddy/routes.caddy
CMD ["caddy", "run", "--config", "/etc/caddy/Caddyfile.proxy", "--adapter", "caddyfile"]
