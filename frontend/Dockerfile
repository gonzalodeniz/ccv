# syntax=docker/dockerfile:1
# Imagen del frontend (SPEC-007 §4): build Vite → nginx-unprivileged
# sirviendo estáticos, sin root (SEC-19). El enrutado de /api al backend
# es responsabilidad de Traefik (DC-05, H0-T08), no de nginx.

FROM node:24-alpine AS builder

WORKDIR /app

# Capa de dependencias cacheable: solo se invalida si cambia el lockfile.
COPY package.json package-lock.json ./
RUN npm ci

COPY index.html tsconfig.json vite.config.ts ./
COPY src ./src
RUN npm run build


FROM nginxinc/nginx-unprivileged:stable-alpine

# nginx-unprivileged corre como usuario `nginx` (UID 101), sin root (SEC-19),
# y escucha en 8080 (no privilegiado).
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=builder /app/dist /usr/share/nginx/html

EXPOSE 8080
