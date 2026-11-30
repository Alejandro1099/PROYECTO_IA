# Imagen de la API (FastAPI + modelo)
FROM python:3.12-slim

WORKDIR /app

# Instalar dependencias primero
COPY api/requirements.txt api/requirements.txt
RUN pip install --no-cache-dir -r api/requirements.txt

# Copiar el código de la API y el modelo
COPY api/ api/
COPY model/ model/

WORKDIR /app/api
EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
