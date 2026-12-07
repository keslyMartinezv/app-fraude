# syntax=docker/dockerfile:1

FROM node:20-alpine AS build
WORKDIR /app

COPY package*.json ./
RUN if [ -f package-lock.json ]; then npm ci; else npm install; fi

COPY . .
RUN npm run build

# Flatten the Angular output directory (handles dist/<project> and dist/<project>/browser).
RUN mkdir -p /app/dist-output && \
    IDX=$(find /app/dist -name index.html | head -n 1) && \
    DIR=$(dirname "$IDX") && \
    cp -r "$DIR"/. /app/dist-output/

FROM nginx:alpine AS runtime
WORKDIR /usr/share/nginx/html

COPY --from=build /app/dist-output /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80

HEALTHCHECK --interval=30s --timeout=10s --start-period=10s --retries=3 \
    CMD wget --spider -q http://localhost/ || exit 1

CMD ["nginx", "-g", "daemon off;"]