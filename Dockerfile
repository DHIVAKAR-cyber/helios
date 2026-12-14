FROM python:3.14-slim

RUN groupadd --gid 10001 helios \
    && useradd --uid 10001 --gid 10001 \
       --no-create-home --shell /usr/sbin/nologin helios \
    && mkdir -p /data \
    && chown 10001:10001 /data

WORKDIR /app

COPY server.py station.py agent.py ./

ENV HELIOS_HOST=0.0.0.0
ENV HELIOS_DB_PATH=/data/central.db

EXPOSE 8081

USER 10001:10001

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD ["python3", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8081/health', timeout=3).close()"]

CMD ["python3", "-u", "server.py"]
