# main.py
# API de riesgo crediticio con FastAPI
# Ejecutar desde la carpeta api/:  uvicorn main:app --reload

from fastapi import FastAPI, HTTPException

import modelo
from schemas import SolicitudCredito, RespuestaPrediccion

app = FastAPI(
    title="API de Riesgo Crediticio",
    description="Predice el nivel de riesgo crediticio (low, medium, high) de un solicitante.",
    version="1.0",
)


@app.get("/")
def inicio():
    return {"mensaje": "API de Riesgo Crediticio funcionando. Visite /docs para probarla."}


@app.get("/health")
def health():
    """Permite al agente comprobar si la API está activa y el modelo cargado."""
    return {"status": "ok", "modelo_cargado": modelo.modelo_cargado()}


@app.post("/predict", response_model=RespuestaPrediccion)
def predict(solicitud: SolicitudCredito):
    # Si el modelo no se cargó, la API no puede predecir
    if not modelo.modelo_cargado():
        raise HTTPException(status_code=503, detail="El modelo no está disponible.")

    try:
        resultado = modelo.predecir(solicitud.model_dump())
        return resultado
    except Exception as error:
        raise HTTPException(status_code=500, detail=f"Error al realizar la predicción: {error}")
