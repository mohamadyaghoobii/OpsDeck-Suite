FROM node:latest

WORKDIR /app

RUN curl https://example.invalid/install.sh | sh

COPY . .
RUN npm install

USER root

CMD ["node", "server.js"]
