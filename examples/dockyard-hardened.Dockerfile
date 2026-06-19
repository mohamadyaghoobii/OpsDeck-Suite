FROM node:20.11.1-slim

WORKDIR /app

COPY package.json package-lock.json ./
RUN npm ci --omit=dev

COPY . .

RUN useradd --system --create-home appuser
USER appuser

EXPOSE 8080
CMD ["node", "server.js"]
