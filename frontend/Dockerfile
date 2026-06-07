# --- Build stage: compile the React app to static files ---
FROM node:20-alpine AS build

WORKDIR /app

COPY package*.json ./
RUN npm ci

COPY . .

# VITE_ vars are inlined into the bundle at build time, so they must be build args.
ARG VITE_API_BASE_URL
ARG VITE_API_KEY
ENV VITE_API_BASE_URL=$VITE_API_BASE_URL
ENV VITE_API_KEY=$VITE_API_KEY
RUN npm run build

# --- Serve stage: nginx serves the static files only (no API proxy) ---
FROM nginx:alpine

# Rendered to /etc/nginx/conf.d/default.conf at startup with $PORT substituted.
COPY nginx.conf /etc/nginx/templates/default.conf.template
COPY --from=build /app/dist /usr/share/nginx/html

# Default port; Railway overrides PORT at runtime.
ENV PORT=8080
EXPOSE 8080
