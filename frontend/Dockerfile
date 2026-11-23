FROM node:24-bookworm-slim
ENV NEXT_TELEMETRY_DISABLED=1
WORKDIR /app
RUN chown node:node /app
COPY --chown=node:node . .
USER node
RUN if [ -f package-lock.json ]; then npm ci; else npm install; fi && npm run build
ENV NODE_ENV=production
CMD ["npm", "start"]
