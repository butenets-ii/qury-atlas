FROM python:3.13.18-slim-trixie
WORKDIR /app
ENV PYTHONUNBUFFERED=1 PYTHONUTF8=1 ATLAS_DATA=/data
COPY atlas.py storage.py adapters.py execution.py handoff.py ./
COPY web/index.html web/app.js web/app.css web/mark.svg ./web/
USER 18741:18741
EXPOSE 8080
CMD ["python", "-B", "atlas.py", "--container"]
