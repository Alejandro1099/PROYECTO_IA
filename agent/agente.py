# agente.py
# Agente de riesgo crediticio: consulta la API, interpreta la predicción y toma una decisión


from cliente_api import solicitar_prediccion
from reglas import NIVELES, DECISIONES, NOTA_REVISION, nivel_confianza, generar_justificacion


def evaluar_solicitud(datos):
    """Flujo completo del agente para una solicitud de crédito."""

    # 1. Consultar la API
    resultado, error = solicitar_prediccion(datos)

    # 2. Si hubo un error, no se toma ninguna decisión
    if error:
        return {"exito": False, "error": error}

    # 3. Interpretar la predicción
    nivel = resultado["risk_level"]
    score = resultado["score"]
    confianza = nivel_confianza(score)

    # 4. Aplicar la regla de decisión
    decision = DECISIONES[nivel]
    if confianza == "baja":
        decision += " " + NOTA_REVISION

    # 5. Justificar la decisión
    justificacion = generar_justificacion(datos, nivel, score, confianza, DECISIONES[nivel])

    return {
        "exito": True,
        "nivel_riesgo": NIVELES[nivel],
        "score": score,
        "confianza": confianza,
        "decision": decision,
        "justificacion": justificacion,
    }


def mostrar_resultado(nombre, respuesta):
    """Imprime el resultado del agente en la terminal."""
    print("=" * 60)
    print(nombre)
    print("=" * 60)
    if respuesta["exito"]:
        print("Nivel de riesgo:", respuesta["nivel_riesgo"])
        print("Score:", respuesta["score"], f"(confianza {respuesta['confianza']})")
        print("Decisión:", respuesta["decision"])
        print("\nJustificación:\n" + respuesta["justificacion"])
    else:
        print("ERROR:", respuesta["error"])
    print()


# ---------------- PRUEBAS DESDE LA TERMINAL ----------------
if __name__ == "__main__":

    perfil_favorable = {
        "Age": 45, "Annual_Income": 90000.0, "Num_Bank_Accounts": 2, "Num_Credit_Card": 3,
        "Interest_Rate": 6, "Num_of_Loan": 1, "Delay_from_due_date": 3,
        "Num_of_Delayed_Payment": 2, "Num_Credit_Inquiries": 1, "Outstanding_Debt": 500.0,
        "Credit_Utilization_Ratio": 28.0, "Credit_History_Age": 300,
        "Credit_Mix": "Good", "Payment_of_Min_Amount": "No",
    }

    perfil_intermedio = {
        "Age": 33, "Annual_Income": 40000.0, "Num_Bank_Accounts": 5, "Num_Credit_Card": 5,
        "Interest_Rate": 14, "Num_of_Loan": 3, "Delay_from_due_date": 18,
        "Num_of_Delayed_Payment": 12, "Num_Credit_Inquiries": 5, "Outstanding_Debt": 1500.0,
        "Credit_Utilization_Ratio": 32.0, "Credit_History_Age": 180,
        "Credit_Mix": "Standard", "Payment_of_Min_Amount": "Yes",
    }

    perfil_riesgoso = {
        "Age": 25, "Annual_Income": 15000.0, "Num_Bank_Accounts": 8, "Num_Credit_Card": 8,
        "Interest_Rate": 28, "Num_of_Loan": 7, "Delay_from_due_date": 45,
        "Num_of_Delayed_Payment": 20, "Num_Credit_Inquiries": 12, "Outstanding_Debt": 4000.0,
        "Credit_Utilization_Ratio": 38.0, "Credit_History_Age": 60,
        "Credit_Mix": "Bad", "Payment_of_Min_Amount": "Yes",
    }

    datos_invalidos = dict(perfil_favorable, Age=10, Credit_Mix="Excelente")

    mostrar_resultado("Perfil favorable", evaluar_solicitud(perfil_favorable))
    mostrar_resultado("Perfil intermedio", evaluar_solicitud(perfil_intermedio))
    mostrar_resultado("Perfil riesgoso", evaluar_solicitud(perfil_riesgoso))
    mostrar_resultado("Datos inválidos", evaluar_solicitud(datos_invalidos))
