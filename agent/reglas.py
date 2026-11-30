# Interpreta la predicción, aplica las reglas de decisión y redacta la justificación

NIVELES = {"low": "Bajo", "medium": "Medio", "high": "Alto"}

# Reglas mínimas del agente
DECISIONES = {
    "high": "Rechazar solicitud y recomendar educación financiera.",
    "medium": "Solicitar documentación adicional y evaluar nuevamente.",
    "low": "Aprobar solicitud con condiciones estándar.",
}

NOTA_REVISION = "Se recomienda revisión manual por un analista."


def nivel_confianza(score):
    """Clasifica qué tan seguro está el modelo de su predicción."""
    if score >= 0.80:
        return "alta"
    elif score >= 0.60:
        return "media"
    else:
        return "baja"


def factores_de_riesgo(datos):
    """Datos del solicitante que aumentan el riesgo."""
    factores = []
    if datos["Delay_from_due_date"] > 30:
        factores.append(f"Promedio alto de días de atraso en pagos ({datos['Delay_from_due_date']} días).")
    if datos["Num_of_Delayed_Payment"] > 15:
        factores.append(f"Muchos pagos atrasados ({datos['Num_of_Delayed_Payment']}).")
    if datos["Credit_Mix"] == "Bad":
        factores.append("Mezcla de créditos calificada como mala.")
    if datos["Payment_of_Min_Amount"] == "Yes":
        factores.append("Acostumbra pagar solo el monto mínimo.")
    if datos["Interest_Rate"] > 20:
        factores.append(f"Tasa de interés alta ({datos['Interest_Rate']}%).")
    if datos["Num_Credit_Inquiries"] > 8:
        factores.append(f"Muchas consultas de crédito recientes ({datos['Num_Credit_Inquiries']}).")
    if datos["Outstanding_Debt"] > 2500:
        factores.append(f"Deuda pendiente elevada ({datos['Outstanding_Debt']:,.2f}).")
    if datos["Num_of_Loan"] >= 6:
        factores.append(f"Número alto de préstamos activos ({datos['Num_of_Loan']}).")
    return factores


def factores_favorables(datos):
    """Datos del solicitante que reducen el riesgo."""
    factores = []
    if datos["Credit_Mix"] == "Good":
        factores.append("Mezcla de créditos calificada como buena.")
    if datos["Delay_from_due_date"] <= 10:
        factores.append("Pocos días de atraso en sus pagos.")
    if datos["Num_of_Delayed_Payment"] <= 5:
        factores.append("Pocos pagos atrasados.")
    if datos["Payment_of_Min_Amount"] == "No":
        factores.append("No se limita a pagar el monto mínimo.")
    if datos["Credit_History_Age"] >= 240:
        factores.append(f"Historial crediticio largo ({datos['Credit_History_Age'] // 12} años).")
    if datos["Interest_Rate"] <= 10:
        factores.append(f"Tasa de interés baja ({datos['Interest_Rate']}%).")
    return factores


def generar_justificacion(datos, nivel, score, confianza, decision):
    """Redacta el texto que explica por qué se tomó la decisión."""
    texto = (f"El modelo clasificó la solicitud como riesgo {NIVELES[nivel]} "
             f"con una probabilidad de {score:.2f} (confianza {confianza}).\n")

    riesgos = factores_de_riesgo(datos)
    favorables = factores_favorables(datos)

    if riesgos:
        texto += "\nFactores de riesgo detectados:\n"
        for f in riesgos:
            texto += f"  - {f}\n"

    if favorables:
        texto += "\nFactores favorables:\n"
        for f in favorables:
            texto += f"  - {f}\n"

    texto += f"\nDecisión: {decision}"
    if confianza == "baja":
        texto += f"\nNota: {NOTA_REVISION}"

    return texto
