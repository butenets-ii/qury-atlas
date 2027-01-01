FROM python:3.13.18-slim-trixie@sha256:8ecf205d1da0963036b80808e1d91b2a92c6eb305ecf9e663b5b4934e33d0f1f
WORKDIR /app
ENV PYTHONUNBUFFERED=1 PYTHONUTF8=1 ATLAS_DATA=/data
COPY atlas.py storage.py adapters.py execution.py handoff.py office.py operations.py calendar_export.py project_changes.py owner_requests.py reply_merge.py project_transfer.py transfer_validation.py recovery.py received.py model_routes.py permits.py local_model.py generation.py ./
COPY web/index.html web/app.js web/app.css web/mark.svg ./web/
RUN mkdir -m 0700 /data && chown 18741:18741 /data
USER 18741:18741
EXPOSE 8080
CMD ["python", "-B", "atlas.py", "--container"]
