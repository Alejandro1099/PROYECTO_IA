# Manual de Instalación – Agente de Evaluación de Riesgo Crediticio

29 de noviembre de 2026 · Alejandro

## 1. Introducción

Este manual explica cómo instalar y ejecutar el sistema de evaluación de riesgo crediticio, de dos formas: con Docker (recomendada, un solo comando) o de forma local con un entorno virtual de Python.

El sistema tiene cuatro componentes:

| Componente | Tecnología | Función | Puerto |
| --- | --- | --- | --- |
| Modelo predictivo | scikit-learn (Árbol de decisión) | Clasifica el riesgo en bajo (0), medio (1) o alto (2) | — |
| API | FastAPI + Uvicorn | Expone el modelo en el endpoint `POST /predict` | 8999 |
| Agente | Python + requests | Consulta la API, interpreta la predicción y toma la decisión | — |
| Interfaz | Gradio | Formulario donde el usuario captura la solicitud y ve el resultado | 7860 |

![Arquitectura del sistema · 2 contenedores](docs/arquitectura.png)

El usuario solo interactúa con la interfaz; el agente envía los datos por HTTP a la API, que es la única que carga el modelo y devuelve el nivel de riesgo con su score.

Proyecto final de Inteligencia Artificial, Universidad Nacional Autónoma de Honduras, Facultad de Ingeniería, III PAC 2026.

## 2. Requisitos previos

El sistema se desarrolló y probó en Ubuntu con Python 3.12. Los requisitos dependen del tipo de instalación:

| Requisito | Instalación con Docker | Instalación local | Cómo verificarlo |
| --- | --- | --- | --- |
| Sistema operativo | Linux, Windows o macOS | Linux (probado en Ubuntu); Windows con ajustes | — |
| Git | Sí | Sí | `git --version` |
| Docker Engine + Docker Compose | Sí | No | `docker --version` y `docker compose version` |
| Python 3.12 | No | Sí | `python3 --version` |
| python3-venv y python3-pip | No | Sí (Ubuntu) | `python3 -m venv --help` |
| Navegador web | Sí | Sí | — |
| Conexión a internet | Solo la primera vez | Solo la primera vez | — |

Los puertos **8999** (API) y **7860** (interfaz) deben estar libres. Si alguno está ocupado, consulte la sección 9.

En Ubuntu, los paquetes de Python se instalan con:

```bash
sudo apt update
sudo apt install git python3-venv python3-pip
```

Para usar Docker sin `sudo`, agregue su usuario al grupo `docker` y vuelva a iniciar sesión:

```bash
sudo usermod -aG docker $USER
newgrp docker
```

## 3. Estructura del proyecto

```
PROYECTO_IA/
├── api/
│   ├── main.py             # Aplicación FastAPI y endpoints (/, /health, /predict)
│   ├── modelo.py           # Carga del modelo y función de predicción
│   ├── schemas.py          # Validación de entrada y salida con Pydantic
│   ├── requirements.txt    # Dependencias de la API
│   └── Dockerfile
├── agent/
│   ├── app.py              # Interfaz Gradio
│   ├── agente.py           # Flujo principal del agente
│   ├── cliente_api.py      # Comunicación con la API y manejo de errores
│   ├── reglas.py           # Reglas de decisión y justificación
│   ├── requirements.txt    # Dependencias del agente
│   └── Dockerfile
├── model/
│   ├── modelo_arbol.joblib # Árbol de decisión entrenado
│   └── escalador.joblib    # StandardScaler ajustado
├── notebooks/              # Limpieza de datos y entrenamiento
├── data/                   # Dataset (no incluido en el repositorio si supera 100 MB)
├── docs/                   # Manuales, capturas y gráficas
├── docker-compose.yml
├── .dockerignore
├── .gitignore
├── requirements.txt        # Dependencias completas del entorno de desarrollo
└── README.md
```

## 4. Obtener el proyecto

Clone el repositorio y entre a la carpeta del proyecto:

```bash
git clone https://github.com/Alejandro1099/PROYECTO_IA.git
cd PROYECTO_IA
```

Verifique que existan los archivos del modelo, ya que la API no puede funcionar sin ellos:

```bash
ls model/
```

Debe ver `modelo_arbol.joblib` y `escalador.joblib`. Si no aparecen, genérelos siguiendo la sección 7.

Todos los comandos de este manual se ejecutan desde la carpeta raíz `PROYECTO_IA`, salvo que se indique otra.

## 5. Instalación con Docker (recomendada)

Docker Compose construye y levanta dos contenedores: `riesgo_api` (API con el modelo) y `riesgo_agente` (agente con la interfaz Gradio). El agente espera a que la API esté lista antes de arrancar.

1. Construya las imágenes y levante los contenedores:

   ```bash
   docker compose up --build -d
   ```

   La primera vez tarda varios minutos, porque descarga la imagen de Python e instala las librerías.

2. Verifique que ambos contenedores estén activos:

   ```bash
   docker compose ps
   ```

   `riesgo_api` debe aparecer como *healthy* y `riesgo_agente` como *running*.

3. Abra en el navegador:
   - Interfaz del agente: http://localhost:7860
   - Documentación de la API: http://localhost:8999/docs

Si en `docker-compose.yml` se cambió el puerto de la API (por ejemplo `"8999:8000"`), use ese puerto en el navegador: http://localhost:8999/docs.

**Comandos de uso frecuente:**

| Acción | Comando |
| --- | --- |
| Ver los registros de todo el sistema | `docker compose logs -f` |
| Ver solo los registros de la API | `docker compose logs -f api` |
| Detener solo la API (probar el manejo de errores) | `docker compose stop api` |
| Volver a iniciar la API | `docker compose start api` |
| Reconstruir después de cambiar el código | `docker compose up --build -d` |
| Detener y eliminar los contenedores | `docker compose down` |

## 6. Instalación local (sin Docker)

La API y la interfaz se ejecutan al mismo tiempo, por lo que se necesitan **dos terminales**, ambas con el entorno virtual activado.

1. Cree el entorno virtual en la raíz del proyecto:

   ```bash
   python3 -m venv venv
   ```

2. Actívelo. Al inicio de la línea de la terminal debe aparecer `(venv)`:

   ```bash
   source venv/bin/activate
   ```

   En Windows el comando es `venv\Scripts\activate`.

3. Instale las dependencias:

   ```bash
   pip install -r requirements.txt
   ```

4. **Terminal 1:** inicie la API. Debe aparecer el mensaje "Modelo y escalador cargados correctamente".

   ```bash
   cd api
   uvicorn main:app --reload
   ```

5. **Terminal 2:** active el entorno e inicie la interfaz:

   ```bash
   source venv/bin/activate
   cd agent
   python app.py
   ```

6. Abra en el navegador http://127.0.0.1:7860 (interfaz) y http://127.0.0.1:8999/docs (API).

La API debe ejecutarse desde la carpeta `api/` y la interfaz desde `agent/`, porque cada archivo importa a los demás de su carpeta por nombre. Para detener cada servicio, presione **Ctrl + C** en su terminal.

Si la API se ejecuta en otro puerto (por ejemplo `uvicorn main:app --port 8999`), indique la dirección al agente antes de iniciar la interfaz:

```bash
export URL_API=http://127.0.0.1:8999
python app.py
```

## 7. Reentrenar el modelo (opcional)

El repositorio ya incluye el modelo entrenado. Este paso solo es necesario si faltan los archivos de `model/` o si se quiere entrenar de nuevo.

1. Descargue el dataset [Credit Score Classification](https://www.kaggle.com/datasets/parisrohan/credit-score-classification) de Kaggle y copie `train.csv` en la carpeta `data/`. No use `test.csv`: no incluye la columna objetivo `Credit_Score`.
2. Con el entorno virtual activo, abra Jupyter:

   ```bash
   jupyter notebook
   ```

3. Ejecute el notebook de limpieza (`notebooks/PROYECTO_IA.ipynb`) con **Kernel → Restart & Run All**. Genera `data/credit_clean.csv`.
4. Ejecute el notebook de entrenamiento (`notebooks/03_entrenamiento.ipynb`) de la misma forma. Genera `model/modelo_arbol.joblib` y `model/escalador.joblib`.

Los notebooks usan rutas absolutas de la computadora de desarrollo (`/home/desarrolloti/Escritorio/proyecto_IA/...`). En otra computadora, actualice esas rutas antes de ejecutarlos.

Si usa Docker, reconstruya las imágenes después de reentrenar para que la API cargue el modelo nuevo: `docker compose up --build -d`.

## 8. Verificación de la instalación

La instalación es correcta si se cumplen las seis comprobaciones:

| # | Comprobación | Resultado esperado |
| --- | --- | --- |
| 1 | Abrir http://localhost:8999/health | `{"status":"ok","modelo_cargado":true}` |
| 2 | Abrir http://localhost:8999/docs, desplegar `POST /predict`, **Try it out** → **Execute** | Respuesta 200 con `risk_level`, `risk_class` y `score` |
| 3 | En `/docs`, enviar `Age` = 10 | Respuesta 422 indicando el campo `Age` |
| 4 | Abrir http://localhost:7860 | Estado "🟢 API conectada" |
| 5 | Elegir un ejemplo y presionar **Evaluar solicitud** | Nivel de riesgo, score, decisión y justificación |
| 6 | Detener la API y presionar **Evaluar solicitud** | Mensaje "No se pudo conectar con el servicio de evaluación", sin que la interfaz falle |

También puede probar la API desde la terminal:

```bash
curl http://localhost:8999/health
```

## 9. Solución de problemas comunes

| Problema | Causa | Solución |
| --- | --- | --- |
| `[Errno 98] Address already in use` al iniciar uvicorn | El puerto 8000 lo usa otra ejecución de la API u otro programa | Buscar el proceso con `sudo lsof -i :8000` y cerrarlo con `kill <PID>`, o usar otro puerto: `uvicorn main:app --reload --port 8999` |
| `port is already allocated` al usar Docker | El puerto lo usa otro contenedor o la API local | Revisar con `docker ps` y detener el contenedor, o cambiar el puerto del host en `docker-compose.yml`: `"8999:8000"` |
| `externally-managed-environment` al usar pip | Ubuntu bloquea pip fuera de un entorno virtual | Activar el entorno con `source venv/bin/activate` antes de instalar |
| "ERROR: no se encontraron los archivos del modelo" | Faltan los archivos de `model/` | Verificar `ls model/` o reentrenar (sección 7) |
| `ModuleNotFoundError: No module named 'schemas'` | La API se inició fuera de la carpeta `api/` | Ejecutar `cd api` antes de `uvicorn main:app` |
| La interfaz muestra "🔴 No se pudo conectar" | La API está detenida o en otro puerto | Iniciar la API, o definir `URL_API` con el puerto correcto (sección 6) |
| `permission denied` al usar Docker | El usuario no pertenece al grupo `docker` | `sudo usermod -aG docker $USER` y volver a iniciar sesión |
| Avisos de versión de scikit-learn al cargar el modelo | El modelo se carga con una versión distinta a la del entrenamiento | Instalar las versiones exactas de `requirements.txt` |