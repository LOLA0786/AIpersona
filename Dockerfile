FROM node:22-alpine AS ui
WORKDIR /ui
COPY package*.json ./
RUN npm ci --no-audit --no-fund
COPY index.html vite.config.js ./
COPY launch/ ./launch/
COPY src/main.jsx src/App.jsx src/price.css ./src/
RUN npm run build

FROM python:3.12-slim AS data
WORKDIR /build
COPY panel/__init__.py panel/model.py panel/build.py ./panel/
COPY data/production_personas/ ./data/production_personas/
COPY vaults/uae_50k/personas/ ./vaults/uae_50k/personas/
COPY vaults/africa_50k/personas/ ./vaults/africa_50k/personas/
RUN python -m panel.build

FROM python:3.12-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1
COPY panel/requirements.txt ./panel/
RUN pip install --no-cache-dir -r panel/requirements.txt
COPY panel/__init__.py panel/model.py panel/api.py panel/web.py ./panel/
COPY --from=data /build/panel/rows.csv ./panel/
COPY --from=ui /ui/dist ./dist/
USER 10001:10001
CMD ["sh", "-c", "exec uvicorn panel.web:app --host 0.0.0.0 --port ${PORT:-8000}"]
