FROM python:3.14-slim

WORKDIR /app

COPY server.py station.py agent.py ./

ENV HELIOS_HOST=0.0.0.0

EXPOSE 8081

CMD ["python3", "-u", "server.py"]
