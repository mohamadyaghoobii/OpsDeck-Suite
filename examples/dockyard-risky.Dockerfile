FROM node:latest
RUN curl https://example.invalid/install.sh | sh
WORKDIR /app
COPY . .
CMD ["node", "server.js"]
