FROM node:22-alpine
WORKDIR /srv/web
COPY package*.json .
RUN npm ci
COPY . .
RUN npm run build && mkdir -p node_modules/.vite && chown -R node:node node_modules/.vite
USER node
CMD ["npm","run","dev","--","--host","0.0.0.0"]
