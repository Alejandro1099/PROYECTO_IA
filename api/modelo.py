# modelo.py
# Carga el modelo y el escalador entrenados y hace la predicción

import os
import joblib
import pandas as pd

# Ruta a la carpeta model/ (un nivel arriba de api/)
CARPETA_MODELO = os.path.join(os.path.dirname(__file__), "..", "model")
RUTA_MODELO = os.path.join(CARPETA_MODELO, "modelo_arbol.joblib")
RUTA_ESCALADOR = os.path.join(CARPETA_MODELO, "escalador.joblib")

# Se cargan una sola vez, cuando arranca la API
try:
    modelo = joblib.load(RUTA_MODELO)
    escalador = joblib.load(RUTA_ESCALADOR)
    print("Modelo y escalador cargados correctamente")
except FileNotFoundError:
    modelo = None
    escalador = None
    print("ERROR: no se encontraron los archivos del modelo en", CARPETA_MODELO)

# Mismos mapeos que se usaron en la limpieza y el entrenamiento
CREDIT_MIX = {"Bad": 0, "Standard": 1, "Good": 2}
PAGO_MINIMO = {"No": 0, "Yes": 1}
NIVELES = {0: "low", 1: "medium", 2: "high"}


def modelo_cargado():
    """Indica si el modelo y el escalador están listos para usarse."""
    return modelo is not None and escalador is not None


def predecir(datos):
    """Recibe un diccionario con los datos del solicitante y devuelve la predicción."""
    datos = datos.copy()

    # 1. Convertir los textos a números
    datos["Credit_Mix"] = CREDIT_MIX[datos["Credit_Mix"]]
    datos["Payment_of_Min_Amount"] = PAGO_MINIMO[datos["Payment_of_Min_Amount"]]

    # 2. Crear un DataFrame con las columnas en el mismo orden del entrenamiento
    #    (el escalador recuerda los nombres y el orden de las columnas con que se entrenó)
    df = pd.DataFrame([datos])
    df = df[escalador.feature_names_in_]

    # 3. Escalar y predecir
    datos_escalados = escalador.transform(df)
    clase = int(modelo.predict(datos_escalados)[0])
    score = float(modelo.predict_proba(datos_escalados)[0][clase])

    # 4. Armar la respuesta
    return {
        "risk_level": NIVELES[clase],
        "risk_class": clase,
        "score": round(score, 4),
    }
