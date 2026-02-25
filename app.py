import streamlit as st
import boto3
import json
import os
from datetime import datetime

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AWS Smart Assistant",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Mono:ital,wght@0,400;0,700;1,400&family=DM+Sans:ital,opsz,wght@0,9..40,300;0,9..40,500;0,9..40,700;1,9..40,300&display=swap');

:root {
    --bg:        #0a0e1a;
    --bg2:       #0f1628;
    --bg3:       #161d35;
    --accent:    #00d4ff;
    --accent2:   #7c3aed;
    --accent3:   #f59e0b;
    --text:      #e2e8f0;
    --text-dim:  #64748b;
    --border:    #1e2a45;
    --user-bg:   #1a1f35;
    --bot-bg:    #0d1929;
    --radius:    12px;
}

* { box-sizing: border-box; }

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
    background-color: var(--bg);
    color: var(--text);
}

/* Hide Streamlit branding */
#MainMenu, footer, header { visibility: hidden; }
.stDeployButton { display: none; }

/* Sidebar */
section[data-testid="stSidebar"] {
    background: var(--bg2);
    border-right: 1px solid var(--border);
}
section[data-testid="stSidebar"] > div { padding: 1.5rem 1rem; }

/* Main area */
.main .block-container {
    padding: 1rem 2rem 2rem;
    max-width: 900px;
    margin: 0 auto;
}

/* ── Header ── */
.header-wrap {
    display: flex;
    align-items: center;
    gap: 1rem;
    padding: 1.2rem 1.6rem;
    background: linear-gradient(135deg, var(--bg2) 0%, var(--bg3) 100%);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    margin-bottom: 1.5rem;
    position: relative;
    overflow: hidden;
}
.header-wrap::before {
    content: '';
    position: absolute;
    top: -40px; right: -40px;
    width: 140px; height: 140px;
    background: radial-gradient(circle, rgba(0,212,255,0.15) 0%, transparent 70%);
}
.header-icon { font-size: 2.4rem; }
.header-title {
    font-family: 'Space Mono', monospace;
    font-size: 1.35rem;
    font-weight: 700;
    color: var(--accent);
    margin: 0;
    letter-spacing: -0.5px;
}
.header-sub {
    font-size: 0.78rem;
    color: var(--text-dim);
    margin: 0;
    font-weight: 300;
}
.badge {
    display: inline-block;
    background: rgba(0,212,255,0.12);
    border: 1px solid rgba(0,212,255,0.3);
    color: var(--accent);
    font-family: 'Space Mono', monospace;
    font-size: 0.65rem;
    padding: 3px 8px;
    border-radius: 20px;
    margin-top: 4px;
}

/* ── Chat messages ── */
.chat-container {
    display: flex;
    flex-direction: column;
    gap: 1rem;
    min-height: 300px;
}

.msg-row {
    display: flex;
    gap: 0.75rem;
    animation: fadeSlide 0.3s ease;
}
.msg-row.user { flex-direction: row-reverse; }

@keyframes fadeSlide {
    from { opacity: 0; transform: translateY(8px); }
    to   { opacity: 1; transform: translateY(0); }
}

.msg-avatar {
    width: 36px; height: 36px;
    border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    font-size: 1.1rem;
    flex-shrink: 0;
    margin-top: 2px;
}
.avatar-bot  { background: rgba(0,212,255,0.15); border: 1px solid rgba(0,212,255,0.3); }
.avatar-user { background: rgba(124,58,237,0.2); border: 1px solid rgba(124,58,237,0.4); }

.msg-bubble {
    max-width: 78%;
    padding: 0.85rem 1.1rem;
    border-radius: var(--radius);
    font-size: 0.9rem;
    line-height: 1.6;
}
.bubble-bot {
    background: var(--bot-bg);
    border: 1px solid var(--border);
    border-top-left-radius: 4px;
    color: var(--text);
}
.bubble-user {
    background: var(--user-bg);
    border: 1px solid rgba(124,58,237,0.3);
    border-top-right-radius: 4px;
    color: var(--text);
}

.msg-meta {
    font-size: 0.65rem;
    color: var(--text-dim);
    margin-top: 4px;
    font-family: 'Space Mono', monospace;
}
.msg-row.user .msg-meta { text-align: right; }

/* Starters */
.starters-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 0.75rem;
    margin-bottom: 1.5rem;
}
.starter-card {
    background: var(--bg2);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 0.85rem 1rem;
    cursor: pointer;
    transition: all 0.2s;
    font-size: 0.82rem;
    color: var(--text-dim);
}
.starter-card:hover {
    border-color: var(--accent);
    color: var(--text);
    background: var(--bg3);
}
.starter-card strong {
    display: block;
    color: var(--accent);
    font-size: 0.75rem;
    margin-bottom: 3px;
    font-family: 'Space Mono', monospace;
}

/* Input area */
.stTextInput > div > div {
    background: var(--bg2) !important;
    border: 1px solid var(--border) !important;
    border-radius: 10px !important;
    color: var(--text) !important;
}
.stTextInput > div > div:focus-within {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 2px rgba(0,212,255,0.15) !important;
}

/* Buttons */
.stButton > button {
    background: linear-gradient(135deg, var(--accent2), var(--accent));
    color: white;
    border: none;
    border-radius: 8px;
    font-family: 'Space Mono', monospace;
    font-size: 0.78rem;
    font-weight: 700;
    padding: 0.5rem 1.2rem;
    cursor: pointer;
    transition: opacity 0.2s;
}
.stButton > button:hover { opacity: 0.85; }

/* Sidebar labels */
.sidebar-section {
    font-family: 'Space Mono', monospace;
    font-size: 0.65rem;
    color: var(--accent);
    letter-spacing: 2px;
    text-transform: uppercase;
    margin: 1.2rem 0 0.5rem;
}
.model-pill {
    background: rgba(0,212,255,0.08);
    border: 1px solid rgba(0,212,255,0.2);
    border-radius: 6px;
    padding: 0.5rem 0.75rem;
    font-size: 0.78rem;
    color: var(--text);
    word-break: break-all;
}
.stat-row {
    display: flex;
    justify-content: space-between;
    font-size: 0.78rem;
    padding: 4px 0;
    color: var(--text-dim);
}
.stat-row span:last-child { color: var(--accent3); font-family: 'Space Mono', monospace; }

/* Welcome */
.welcome-box {
    text-align: center;
    padding: 2.5rem 1rem;
}
.welcome-box h2 {
    font-family: 'Space Mono', monospace;
    color: var(--accent);
    font-size: 1.5rem;
    margin-bottom: 0.5rem;
}
.welcome-box p { color: var(--text-dim); font-size: 0.88rem; max-width: 480px; margin: 0 auto 1.5rem; }

/* Divider */
hr { border-color: var(--border); margin: 1rem 0; }

/* Scrollbar */
::-webkit-scrollbar { width: 5px; }
::-webkit-scrollbar-track { background: var(--bg); }
::-webkit-scrollbar-thumb { background: var(--border); border-radius: 3px; }
</style>
""", unsafe_allow_html=True)

# ── AWS / Bedrock setup ───────────────────────────────────────────────────────
AWS_REGION    = os.getenv("AWS_REGION", "us-east-1")
MODEL_ID      = os.getenv("BEDROCK_MODEL_ID", "anthropic.claude-3-haiku-20240307-v1:0")
MAX_TOKENS    = int(os.getenv("MAX_TOKENS", "1500"))
TEMPERATURE   = float(os.getenv("TEMPERATURE", "0.7"))

SYSTEM_PROMPT = """Eres un experto certificado en AWS AI Practitioner, especializado en:
- RAG (Retrieval-Augmented Generation): arquitecturas, patrones, embeddings, vector stores
- Grandes Modelos de Lenguaje (LLMs): fundamentos, fine-tuning, prompt engineering, RLHF
- Amazon Bedrock: modelos fundacionales disponibles, invocación via API, guardrails, knowledge bases
- Amazon SageMaker: entrenamiento, despliegue, Feature Store, Model Monitor
- Generative AI en AWS: casos de uso empresariales, mejores prácticas, costos, seguridad

Tu misión: preparar a los estudiantes para aprobar el examen AWS AI Practitioner (AIF-C01).

Estilo de respuesta:
- Explica conceptos con claridad y precisión técnica
- Usa ejemplos concretos y analogías cuando sea útil
- Cuando sea relevante, menciona cómo aparece el tema en el examen AWS
- Incluye preguntas de práctica o tips si el estudiante lo pide
- Responde en español a menos que el usuario escriba en otro idioma
- Sé directo y conciso; evita relleno innecesario

Al final de respuestas complejas puedes agregar: 💡 TIP EXAMEN: [consejo relevante para el examen]"""

@st.cache_resource
def get_bedrock_client():
    return boto3.client(
        "bedrock-runtime",
        region_name=AWS_REGION,
        aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
        aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY"),
        aws_session_token=os.getenv("AWS_SESSION_TOKEN"),
    )

def call_bedrock(messages: list[dict]) -> str:
    client = get_bedrock_client()

    # Amazon Nova models use a different API format
    if "amazon.nova" in MODEL_ID:
        nova_messages = [
            {"role": m["role"], "content": [{"text": m["content"]}]}
            for m in messages
        ]
        body = {
            "messages": nova_messages,
            "system": [{"text": SYSTEM_PROMPT}],
            "inferenceConfig": {
                "max_new_tokens": MAX_TOKENS,
                "temperature": TEMPERATURE,
            },
        }
        response = client.invoke_model(
            modelId=MODEL_ID,
            body=json.dumps(body),
            contentType="application/json",
            accept="application/json",
        )
        result = json.loads(response["body"].read())
        return result["output"]["message"]["content"][0]["text"]
    else:
        # Anthropic Claude format
        body = {
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": MAX_TOKENS,
            "temperature": TEMPERATURE,
            "system": SYSTEM_PROMPT,
            "messages": messages,
        }
        response = client.invoke_model(
            modelId=MODEL_ID,
            body=json.dumps(body),
            contentType="application/json",
            accept="application/json",
        )
        result = json.loads(response["body"].read())
        return result["content"][0]["text"]

# ── Session state ─────────────────────────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []
if "total_turns" not in st.session_state:
    st.session_state.total_turns = 0
if "starter_input" not in st.session_state:
    st.session_state.starter_input = ""

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="sidebar-section">⚙ Configuración</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="model-pill">🧠 {MODEL_ID}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="model-pill" style="margin-top:6px">🌍 {AWS_REGION}</div>', unsafe_allow_html=True)

    st.markdown('<div class="sidebar-section">📊 Sesión</div>', unsafe_allow_html=True)
    st.markdown(f'''
    <div class="stat-row"><span>Turnos de conversación</span><span>{st.session_state.total_turns}</span></div>
    <div class="stat-row"><span>Mensajes en historial</span><span>{len(st.session_state.messages)}</span></div>
    ''', unsafe_allow_html=True)

    st.markdown('<div class="sidebar-section">📚 Temas cubiertos</div>', unsafe_allow_html=True)
    topics = ["RAG & Vector Stores", "LLMs & Prompt Eng.", "Amazon Bedrock", "SageMaker", "Gen AI Patterns", "Examen AIF-C01"]
    for t in topics:
        st.markdown(f'<div class="stat-row"><span>• {t}</span><span>✓</span></div>', unsafe_allow_html=True)

    st.markdown("---")
    if st.button("🗑 Limpiar conversación"):
        st.session_state.messages = []
        st.session_state.total_turns = 0
        st.session_state.starter_input = ""
        st.rerun()

# ── Main area ─────────────────────────────────────────────────────────────────
st.markdown("""
<div class="header-wrap">
  <div class="header-icon">🤖</div>
  <div>
    <p class="header-title">AWS Smart Assistant</p>
    <p class="header-sub">Preparación inteligente para la certificación AIF-C01</p>
    <span class="badge">RAG · LLMs · Bedrock · SageMaker</span>
  </div>
</div>
""", unsafe_allow_html=True)

# ── Starter questions ─────────────────────────────────────────────────────────
STARTERS = [
    ("💡 ¿Qué es RAG?", "Explícame qué es RAG (Retrieval-Augmented Generation) y por qué es importante en AWS AI Practitioner"),
    ("🧠 Tipos de LLMs", "¿Cuáles son los principales tipos de LLMs disponibles en Amazon Bedrock y cuándo usar cada uno?"),
    ("🔍 Embeddings", "¿Cómo funcionan los embeddings y los vector stores en una arquitectura RAG con AWS?"),
    ("📝 Prompt Engineering", "Dame un resumen de las técnicas de prompt engineering que debo conocer para el examen AIF-C01"),
]

if not st.session_state.messages:
    st.markdown("""
    <div class="welcome-box">
      <h2>¡Hola, futuro certificado! 👋</h2>
      <p>Soy tu asistente especializado en AWS AI Practitioner. Puedo ayudarte con RAG, LLMs, Amazon Bedrock, SageMaker y mucho más. ¿Por dónde empezamos?</p>
    </div>
    """, unsafe_allow_html=True)

    cols = st.columns(2)
    for i, (label, prompt) in enumerate(STARTERS):
        with cols[i % 2]:
            if st.button(label, key=f"starter_{i}"):
                st.session_state.starter_input = prompt
                st.rerun()

# ── Display chat history ──────────────────────────────────────────────────────
st.markdown('<div class="chat-container">', unsafe_allow_html=True)

for msg in st.session_state.messages:
    role = msg["role"]
    content = msg["content"]
    ts = msg.get("ts", "")
    if role == "user":
        st.markdown(f"""
        <div class="msg-row user">
          <div class="msg-avatar avatar-user">👤</div>
          <div>
            <div class="msg-bubble bubble-user">{content}</div>
            <div class="msg-meta">{ts}</div>
          </div>
        </div>""", unsafe_allow_html=True)
    else:
        # Render assistant messages with st.markdown for proper formatting
        col1, col2 = st.columns([1, 20])
        with col1:
            st.markdown('<div class="msg-avatar avatar-bot" style="margin-top:8px">🤖</div>', unsafe_allow_html=True)
        with col2:
            st.markdown(f'<div style="font-size:0.65rem;color:var(--text-dim);font-family:Space Mono,monospace;margin-bottom:4px">{ts}</div>', unsafe_allow_html=True)
            st.markdown(content)

st.markdown('</div>', unsafe_allow_html=True)

# ── Chat input ────────────────────────────────────────────────────────────────
st.markdown("---")

# Handle starter
default_val = st.session_state.get("starter_input", "")
user_input = st.chat_input("Escribe tu pregunta sobre AWS AI Practitioner...")

# Also handle starter_input from buttons
if st.session_state.starter_input and not user_input:
    user_input = st.session_state.starter_input
    st.session_state.starter_input = ""

if user_input:
    ts = datetime.now().strftime("%H:%M")

    # Save user message
    st.session_state.messages.append({
        "role": "user",
        "content": user_input,
        "ts": ts
    })
    st.session_state.total_turns += 1

    # Build messages for API (no timestamps)
    api_messages = [
        {"role": m["role"], "content": m["content"]}
        for m in st.session_state.messages
    ]

    # Call Bedrock
    with st.spinner("🔍 Consultando modelo..."):
        try:
            reply = call_bedrock(api_messages)
        except Exception as e:
            reply = f"⚠️ **Error al conectar con Amazon Bedrock:**\n\n```\n{str(e)}\n```\n\nVerifica que las variables de entorno `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_REGION` y `BEDROCK_MODEL_ID` estén configuradas correctamente."

    # Save assistant message
    st.session_state.messages.append({
        "role": "assistant",
        "content": reply,
        "ts": datetime.now().strftime("%H:%M")
    })

    st.rerun()