# app.py
# Interfaz con Gradio para el agente de riesgo crediticio
# Ejecutar desde la carpeta agent/ (con la API encendida):  python app.py

import gradio as gr

from agente import evaluar_solicitud
from cliente_api import verificar_api

EMOJIS = {"Bajo": "🟢 Bajo", "Medio": "🟡 Medio", "Alto": "🔴 Alto"}


def estado_api():
    """Texto que indica si la API está disponible."""
    activa, error = verificar_api()
    if activa:
        return "**Estado del servicio:** 🟢 API conectada"
    return f"**Estado del servicio:** 🔴 {error}"


def evaluar(edad, ingreso, cuentas, tarjetas, tasa, prestamos, atraso,
            pagos_atrasados, consultas, deuda, uso_credito, historial,
            mezcla, pago_minimo):
    """Recibe los valores del formulario, llama al agente y devuelve los resultados."""

    # Validación simple de las cajas numéricas (pueden quedar vacías)
    if ingreso is None or deuda is None:
        return "—", "—", "⚠️ Complete el ingreso anual y la deuda pendiente.", ""

    # Diccionario con los nombres que espera la API
    datos = {
        "Age": int(edad),
        "Annual_Income": float(ingreso),
        "Num_Bank_Accounts": int(cuentas),
        "Num_Credit_Card": int(tarjetas),
        "Interest_Rate": int(tasa),
        "Num_of_Loan": int(prestamos),
        "Delay_from_due_date": int(atraso),
        "Num_of_Delayed_Payment": int(pagos_atrasados),
        "Num_Credit_Inquiries": int(consultas),
        "Outstanding_Debt": float(deuda),
        "Credit_Utilization_Ratio": float(uso_credito),
        "Credit_History_Age": int(historial),
        "Credit_Mix": mezcla,
        "Payment_of_Min_Amount": pago_minimo,
    }

    respuesta = evaluar_solicitud(datos)

    if not respuesta["exito"]:
        return "—", "—", f"❌ {respuesta['error']}", ""

    nivel = EMOJIS[respuesta["nivel_riesgo"]]
    score = f"{respuesta['score']:.2f} (confianza {respuesta['confianza']})"
    return nivel, score, respuesta["decision"], respuesta["justificacion"]


# ---------------- INTERFAZ ----------------
with gr.Blocks(title="Agente de Riesgo Crediticio") as demo:

    gr.Markdown("# 🏦 Agente de Evaluación de Riesgo Crediticio")
    gr.Markdown("Complete los datos del solicitante y presione **Evaluar solicitud**.")
    estado = gr.Markdown()

    with gr.Row():
        # -------- Columna izquierda: formulario --------
        with gr.Column():
            gr.Markdown("### 👤 Datos personales")
            edad = gr.Slider(18, 100, value=30, step=1, label="Edad")
            ingreso = gr.Number(value=40000, label="Ingreso anual", minimum=0)

            gr.Markdown("### 💳 Productos financieros")
            cuentas = gr.Slider(0, 11, value=3, step=1, label="Número de cuentas bancarias")
            tarjetas = gr.Slider(0, 11, value=4, step=1, label="Número de tarjetas de crédito")
            prestamos = gr.Slider(0, 9, value=2, step=1, label="Número de préstamos")
            tasa = gr.Slider(1, 34, value=12, step=1, label="Tasa de interés (%)")

            gr.Markdown("### 📅 Historial de pagos")
            atraso = gr.Slider(-5, 100, value=10, step=1, label="Días promedio de atraso en pagos")
            pagos_atrasados = gr.Slider(0, 28, value=5, step=1, label="Número de pagos atrasados")
            pago_minimo = gr.Radio(["Yes", "No"], value="No", label="¿Paga solo el monto mínimo?")

            gr.Markdown("### 📊 Situación crediticia")
            consultas = gr.Slider(0, 17, value=3, step=1, label="Consultas de crédito recientes")
            deuda = gr.Number(value=1000, label="Deuda pendiente", minimum=0)
            uso_credito = gr.Slider(0, 100, value=30, step=0.1, label="Uso del crédito (%)")
            historial = gr.Slider(0, 600, value=180, step=1, label="Antigüedad crediticia (meses)")
            mezcla = gr.Radio(["Bad", "Standard", "Good"], value="Standard", label="Mezcla de créditos")

        # -------- Columna derecha: resultados --------
        with gr.Column():
            gr.Markdown("### 📋 Resultado de la evaluación")
            salida_nivel = gr.Textbox(label="Nivel de riesgo", interactive=False)
            salida_score = gr.Textbox(label="Score", interactive=False)
            salida_decision = gr.Textbox(label="Decisión del agente", interactive=False)
            salida_justificacion = gr.Textbox(label="Justificación", lines=15, interactive=False)

            boton_evaluar = gr.Button("Evaluar solicitud", variant="primary")
            boton_estado = gr.Button("Verificar conexión con la API")

    campos = [edad, ingreso, cuentas, tarjetas, tasa, prestamos, atraso,
              pagos_atrasados, consultas, deuda, uso_credito, historial,
              mezcla, pago_minimo]
    salidas = [salida_nivel, salida_score, salida_decision, salida_justificacion]

    gr.ClearButton(components=campos + salidas, value="Limpiar")

    # Ejemplos precargados (mismo orden que la lista "campos")
    # Reemplácelos por casos reales de X_test, uno de cada nivel de riesgo
    gr.Examples(
        examples=[
            [45, 90000, 2, 3, 6, 1, 3, 2, 1, 500, 28.0, 300, "Good", "No"],
            [33, 40000, 5, 5, 14, 3, 18, 12, 5, 1500, 32.0, 180, "Standard", "Yes"],
            [25, 15000, 8, 8, 28, 7, 45, 20, 12, 4000, 38.0, 60, "Bad", "Yes"],
        ],
        inputs=campos,
        label="Ejemplos: perfil favorable, intermedio y riesgoso",
    )

    # Acciones
    boton_evaluar.click(fn=evaluar, inputs=campos, outputs=salidas)
    boton_estado.click(fn=estado_api, outputs=estado)
    demo.load(fn=estado_api, outputs=estado)   # revisa la API al abrir la página


if __name__ == "__main__":
    demo.launch()