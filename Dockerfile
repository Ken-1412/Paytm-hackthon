FROM node:22-slim AS frontend
WORKDIR /app
COPY package.json package-lock.json tsconfig.json ./
COPY web ./web
RUN npm ci && npm run build

FROM python:3.13-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    OPENBLAS_NUM_THREADS=1

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY api ./api
COPY fixtures ./fixtures
COPY migrations ./migrations
COPY --from=frontend /app/web/dist ./web/dist
COPY --from=frontend /app/node_modules/dejavu-fonts-ttf/ttf/DejaVuSans.ttf ./node_modules/dejavu-fonts-ttf/ttf/DejaVuSans.ttf

RUN python api/model.py \
    && useradd --create-home --shell /usr/sbin/nologin appuser \
    && chown -R appuser:appuser /app

USER appuser
EXPOSE 8040
CMD ["sh", "-c", "exec uvicorn api.main:app --host 0.0.0.0 --port ${PORT:-8040} --proxy-headers --forwarded-allow-ips='*' --no-access-log"]
