# Se encarga de comunicarse con la API

import os
import requests

# Dirección de la API: en Docker se toma de la variable de entorno URL_API;
# si no existe (ejecución local), se usa 127.0.0.1:8000
URL_API = os.getenv("URL_API", "http://127.0.0.1:8000")
TIEMPO_ESPERA = 10


def verificar_api():
    """Comprueba que la API esté activa y que el modelo esté cargado.
    Devuelve (True, None) si todo está bien, o (False, mensaje_de_error)."""
    try:
        respuesta = requests.get(f"{URL_API}/health", timeout=TIEMPO_ESPERA)
        datos = respuesta.json()
        if respuesta.status_code == 200 and datos.get("modelo_cargado"):
            return True, None
        return False, "La API está activa, pero el modelo no está cargado."
    except requests.exceptions.RequestException:
        return False, "No se pudo conectar con el servicio de evaluación."


def solicitar_prediccion(datos):
    """Envía los datos del solicitante a /predict.
    Devuelve (resultado, None) si salió bien, o (None, mensaje_de_error) si falló."""

    # 1. Enviar la petición
    try:
        respuesta = requests.post(f"{URL_API}/predict", json=datos, timeout=TIEMPO_ESPERA)
    except requests.exceptions.ConnectionError:
        return None, "No se pudo conectar con el servicio de evaluación. Verifique que la API esté encendida."
    except requests.exceptions.Timeout:
        return None, "El servicio de evaluación tardó demasiado en responder."
    except requests.exceptions.RequestException as error:
        return None, f"Error de comunicación con el servicio: {error}"

    # 2. Revisar el código de respuesta
    if respuesta.status_code == 422:
        detalle = respuesta.json().get("detail", [])
        if isinstance(detalle, list):
            campos = [f"{e['loc'][-1]} ({e['msg']})" for e in detalle]
            return None, "Datos inválidos en: " + "; ".join(campos)
        return None, f"Datos inválidos: {detalle}"

    if respuesta.status_code == 503:
        return None, "El modelo no está disponible en este momento."

    if respuesta.status_code != 200:
        return None, f"Ocurrió un error al procesar la solicitud (código {respuesta.status_code})."

    # 3. Revisar que la respuesta tenga lo esperado
    try:
        resultado = respuesta.json()
    except ValueError:
        return None, "La respuesta del servicio no es válida."

    if resultado.get("risk_level") not in ("low", "medium", "high") or "score" not in resultado:
        return None, "La respuesta del servicio no es válida."

    return resultado, None