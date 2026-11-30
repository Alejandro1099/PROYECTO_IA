# schemas.py
# Define cómo deben ser los datos que entran y salen de la API (validación con Pydantic)

from typing import Literal
from pydantic import BaseModel, Field


class SolicitudCredito(BaseModel):
    """Datos del solicitante que se envían al endpoint /predict."""

    Age: int = Field(..., ge=18, le=100, description="Edad en años")
    Annual_Income: float = Field(..., gt=0, description="Ingreso anual")
    Num_Bank_Accounts: int = Field(..., ge=0, le=11, description="Número de cuentas bancarias")
    Num_Credit_Card: int = Field(..., ge=0, le=11, description="Número de tarjetas de crédito")
    Interest_Rate: int = Field(..., ge=1, le=34, description="Tasa de interés (%)")
    Num_of_Loan: int = Field(..., ge=0, le=9, description="Número de préstamos")
    Delay_from_due_date: int = Field(..., ge=-5, le=100, description="Días promedio de atraso en pagos")
    Num_of_Delayed_Payment: int = Field(..., ge=0, le=28, description="Número de pagos atrasados")
    Num_Credit_Inquiries: int = Field(..., ge=0, le=17, description="Número de consultas de crédito")
    Outstanding_Debt: float = Field(..., ge=0, description="Deuda pendiente")
    Credit_Utilization_Ratio: float = Field(..., ge=0, le=100, description="Porcentaje de uso del crédito")
    Credit_History_Age: int = Field(..., ge=0, le=600, description="Antigüedad crediticia en meses")
    Credit_Mix: Literal["Bad", "Standard", "Good"] = Field(..., description="Calidad de la mezcla de créditos")
    Payment_of_Min_Amount: Literal["Yes", "No"] = Field(..., description="¿Paga solo el monto mínimo?")

    # Ejemplo que aparece precargado en /docs
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "Age": 35,
                    "Annual_Income": 45000.0,
                    "Num_Bank_Accounts": 3,
                    "Num_Credit_Card": 4,
                    "Interest_Rate": 8,
                    "Num_of_Loan": 2,
                    "Delay_from_due_date": 5,
                    "Num_of_Delayed_Payment": 3,
                    "Num_Credit_Inquiries": 2,
                    "Outstanding_Debt": 800.0,
                    "Credit_Utilization_Ratio": 30.5,
                    "Credit_History_Age": 250,
                    "Credit_Mix": "Good",
                    "Payment_of_Min_Amount": "No",
                }
            ]
        }
    }


class RespuestaPrediccion(BaseModel):
    """Respuesta que devuelve el endpoint /predict."""

    risk_level: str    # "low", "medium" o "high"
    risk_class: int    # 0, 1 o 2
    score: float       # probabilidad de la clase predicha (0 a 1)
