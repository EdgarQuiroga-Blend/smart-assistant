# 🤖 AWS AI Practitioner Assistant

Asistente conversacional especializado en preparación para la certificación **AWS AI Practitioner (AIF-C01)**, construido con **Streamlit** e integrado con **Amazon Bedrock**.

---

## 📋 Tema elegido

**RAG (Retrieval-Augmented Generation) y uso de LLMs** — Dominio AWS AI Practitioner

El asistente cubre:
- RAG: arquitectura, embeddings, vector stores, chunking
- Grandes Modelos de Lenguaje (LLMs): fundamentos, fine-tuning, RLHF, prompt engineering
- Amazon Bedrock: modelos fundacionales, Knowledge Bases, Guardrails
- Amazon SageMaker: entrenamiento, despliegue, MLOps
- Generative AI en AWS: patrones de diseño, costos, seguridad

---

## 🏗 Arquitectura

```
┌─────────────────────────────────────────────┐
│             Usuario (Navegador)             │
└────────────────────┬────────────────────────┘
                     │ HTTP :8501
┌────────────────────▼────────────────────────┐
│          Streamlit App (Docker)             │
│                                             │
│  • Interfaz chat con historial de sesión    │
│  • System prompt especializado (AIF-C01)    │
│  • Gestión de estado con session_state      │
└────────────────────┬────────────────────────┘
                     │ boto3 / HTTPS
┌────────────────────▼────────────────────────┐
│           Amazon Bedrock                    │
│   bedrock-runtime.invoke_model()            │
│                                             │
│   Modelo: Claude 3 Haiku / Sonnet / Opus    │
│   (o cualquier modelo habilitado)           │
└─────────────────────────────────────────────┘
```

---

## ⚡ Inicio rápido

### Prerrequisitos
- Docker y Docker Compose instalados
- Cuenta AWS con acceso a **Amazon Bedrock** habilitado
- Permisos IAM: `bedrock:InvokeModel`

### 1. Clonar el repositorio

```bash
git clone https://github.com/<tu-usuario>/aws-ai-practitioner-assistant.git
cd aws-ai-practitioner-assistant
```

### 2. Configurar variables de entorno

```bash
cp .env.example .env
# Edita .env con tus credenciales AWS reales
nano .env
```

### 3. Habilitar el modelo en Bedrock

Ve a la consola AWS → **Amazon Bedrock** → **Model access** → solicita acceso al modelo elegido (ej. Claude 3 Haiku).

### 4. Ejecutar con Docker Compose

```bash
docker compose up --build
```

Abre el navegador en: **http://localhost:8501**

---

## 🐳 Comandos Docker

```bash
# Construir imagen
docker build -t aws-ai-practitioner-assistant .

# Ejecutar contenedor directamente
docker run -p 8501:8501 \
  -e AWS_ACCESS_KEY_ID=tu_key \
  -e AWS_SECRET_ACCESS_KEY=tu_secret \
  -e AWS_REGION=us-east-1 \
  -e BEDROCK_MODEL_ID=anthropic.claude-3-haiku-20240307-v1:0 \
  aws-ai-practitioner-assistant

# Ver logs
docker compose logs -f

# Detener
docker compose down
```

---

## ⚙️ Variables de entorno

| Variable | Descripción | Default |
|---|---|---|
| `AWS_ACCESS_KEY_ID` | ID de clave de acceso AWS | *(requerido)* |
| `AWS_SECRET_ACCESS_KEY` | Clave secreta AWS | *(requerido)* |
| `AWS_SESSION_TOKEN` | Token de sesión (solo STS/SSO) | *(opcional)* |
| `AWS_REGION` | Región AWS de Bedrock | `us-east-1` |
| `BEDROCK_MODEL_ID` | ID del modelo fundacional | `anthropic.claude-3-haiku-20240307-v1:0` |
| `MAX_TOKENS` | Máximo de tokens en la respuesta | `1500` |
| `TEMPERATURE` | Temperatura del modelo (0-1) | `0.7` |

---

## 🧠 Modelos disponibles en Bedrock

| Modelo | ID | Notas |
|---|---|---|
| Claude 3 Haiku | `anthropic.claude-3-haiku-20240307-v1:0` | Rápido, económico |
| Claude 3 Sonnet | `anthropic.claude-3-sonnet-20240229-v1:0` | Balance calidad/costo |
| Claude 3 Opus | `anthropic.claude-3-opus-20240229-v1:0` | Máxima calidad |
| Amazon Titan | `amazon.titan-text-express-v1` | Modelo nativo AWS |
| AI21 Jurassic-2 | `ai21.j2-ultra-v1` | Alternativa AI21 Labs |

---

## 📁 Estructura del proyecto

```
aws-ai-practitioner-assistant/
├── app.py                  # Aplicación principal Streamlit
├── requirements.txt        # Dependencias Python
├── Dockerfile              # Imagen Docker multi-stage
├── docker-compose.yml      # Orquestación de contenedor
├── .env.example            # Plantilla de variables de entorno
├── .gitignore              # Exclusiones Git (incluye .env)
├── .streamlit/
│   └── config.toml         # Configuración tema Streamlit
└── README.md               # Este archivo
```

---

## 🔐 Seguridad

- ✅ El archivo `.env` está en `.gitignore` — **nunca** se sube a GitHub
- ✅ El contenedor corre con usuario no-root (`appuser`)
- ✅ Imagen Docker multi-stage para minimizar superficie de ataque
- ✅ Sin credenciales hardcodeadas en el código

---

## 💡 Diseño del System Prompt

El asistente usa un system prompt que:
1. Define el **rol**: experto AWS AI Practitioner
2. Especifica el **dominio**: RAG, LLMs, Bedrock, SageMaker, GenAI
3. Establece el **estilo**: técnico pero didáctico, tips de examen
4. Gestiona el **idioma**: responde en español por defecto

---

## 🛠 Desarrollo local (sin Docker)

```bash
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env       # Configura tus credenciales
streamlit run app.py
```

---

## 📚 Recursos AWS

- [Documentación Amazon Bedrock](https://docs.aws.amazon.com/bedrock/)
- [Guía del examen AIF-C01](https://aws.amazon.com/certification/certified-ai-practitioner/)
- [Amazon Bedrock Pricing](https://aws.amazon.com/bedrock/pricing/)

---

*Ejercicio práctico — AWS AI Practitioner Assistant con Amazon Bedrock*
