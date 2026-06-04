# Base: Node 22 on Debian Bookworm slim.
# Node is the harder dep to install from scratch, so we use the Node image
# and add Python on top of it.
FROM node:22-bookworm-slim

ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# ── System packages ──────────────────────────────────────────────────────────
# Python 3.11 + ffmpeg + every library headless Chrome needs on Linux.
RUN apt-get update && apt-get install -y --no-install-recommends \
    python3.11 python3.11-venv \
    ffmpeg \
    libnss3 libatk-bridge2.0-0 libxkbcommon0 \
    libxcomposite1 libxdamage1 libxrandr2 libgbm1 \
    libpango-1.0-0 libcairo2 libasound2 libxfixes3 \
    libxext6 libx11-xcb1 libdrm2 libglib2.0-0 \
    libatk1.0-0 libcups2 libdbus-1-3 \
    libfontconfig1 ca-certificates \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# ── HyperFrames CLI + bundled Chrome ─────────────────────────────────────────
# Install globally so `npx hyperframes` always finds it without re-downloading.
RUN npm install -g hyperframes@latest --silent
# Pre-download the bundled Chromium (avoids a 2-min delay on the first render).
RUN hyperframes browser install || true

# ── Python venv ───────────────────────────────────────────────────────────────
COPY pyproject.toml ./
COPY src/ ./src/

RUN python3.11 -m venv /app/.venv \
    && /app/.venv/bin/pip install --upgrade pip --quiet \
    && /app/.venv/bin/pip install -e . --quiet \
    && /app/.venv/bin/pip install python-multipart --quiet

# ── Runtime env ───────────────────────────────────────────────────────────────
ENV PATH="/app/.venv/bin:$PATH" \
    VIDEO_AGENT_LOG=json \
    VIDEO_AGENT_OUT=/app/out \
    # 1 Chrome worker keeps memory under 512 MB (Render free tier limit).
    VIDEO_AGENT_RENDER_WORKERS=1

RUN mkdir -p /app/out

EXPOSE 8000

CMD ["uvicorn", "video_agent.server:app", \
     "--host", "0.0.0.0", "--port", "8000", \
     "--timeout-keep-alive", "300"]
