FROM node:24-alpine AS derleme
WORKDIR /uygulama
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM nginx:alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=derleme /uygulama/dist /usr/share/nginx/html
