FROM python:3.10-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PIP_NO_CACHE_DIR=1 \
    PORT=8000 \
    WEB_CONCURRENCY=1

WORKDIR /app

RUN groupadd --gid 10001 truelens \
    && useradd --uid 10001 --gid truelens --create-home truelens

COPY requirements.runtime.txt .

# CPU-only wheels keep the inference image smaller than CUDA-enabled builds.
RUN pip install --upgrade pip setuptools wheel

RUN pip install typing-extensions==4.12.2

RUN pip install --index-url https://download.pytorch.org/whl/cpu \
        torch==2.7.0 torchvision==0.22.0

RUN pip install -r requirements.runtime.txt
#RUN pip install --index-url https://download.pytorch.org/whl/cpu \
      #  torch==2.7.0 torchvision==0.22.0 \
    #&& pip install -r requirements.runtime.txt'''

COPY app ./app
COPY datasets ./datasets
COPY ml_models ./ml_models
COPY scripts ./scripts
COPY main.py .

RUN mkdir -p /app/generated_reports \
    && chown -R truelens:truelens /app

USER truelens

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
    CMD python -c "import os, urllib.request; urllib.request.urlopen('http://127.0.0.1:' + os.getenv('PORT', '8000') + '/api/v1/ready', timeout=3)"

CMD ["sh", "-c", "exec uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000} --workers ${WEB_CONCURRENCY:-1}"]
