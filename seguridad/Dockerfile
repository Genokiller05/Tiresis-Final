FROM node:24-alpine AS build
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM node:24-alpine AS runtime
WORKDIR /app
ENV NODE_ENV=production
COPY package*.json ./
RUN npm ci --omit=dev
COPY server.js cameraStreamManager.js ./
COPY middleware ./middleware
COPY database ./database
COPY scripts ./scripts
COPY data ./data
COPY --from=build /app/dist ./dist
EXPOSE 3000
CMD ["sh", "-c", "node scripts/migrate-db.js && node server.js"]
