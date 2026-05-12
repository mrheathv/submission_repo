from agent.nearby_accounts import nearby_accounts_handler
import base64
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent))

import streamlit as st
from agent import (
    agent_answer,
    open_work_handler,
    text_to_sql_handler,
    Tool,
    register_tool
)
from database import db_query


def get_sales_agents() -> list:
    """Fetch list of unique sales agents from the database"""
    try:
        df = db_query("SELECT DISTINCT sales_agent FROM sales_teams ORDER BY sales_agent")
        return df['sales_agent'].tolist()
    except:
        return ["Unknown"]


# Register the text_to_sql tool
register_tool(Tool(
    name="text_to_sql",
    description="Generate and execute SQL queries from natural language questions about the sales database. Use this for flexible, ad-hoc queries about accounts, deals, interactions, products, and sales teams.",
    parameters={
        "type": "object",
        "properties": {
            "question": {
                "type": "string",
                "description": "The natural language question to convert to SQL."
            }
        },
        "required": ["question"]
    },
    handler=text_to_sql_handler
))

# Register the open_work tool
register_tool(Tool(
    name="open_work",
    description="Get a list of outstanding work items and tasks that need attention. This shows deals in 'Engaging' stage from the last 30 days. Use this for questions about 'what to work on', 'outstanding items', 'tasks today', or 'open work'.",
    parameters={
        "type": "object",
        "properties": {
            "limit": {
                "type": "integer",
                "description": "Maximum number of items to return (default: 25)"
            },
            "sales_agent": {
                "type": "string",
                "description": "Optional: filter by sales agent name"
            }
        }
    },
    handler=open_work_handler
))

# Register the nearby_accounts tool
register_tool(Tool(
    name="nearby_accounts",
    description=(
        "Use this tool when the user asks about nearby accounts, travel, visiting accounts, "
        "radius-based searches, distance, or identifying accounts close to a location."
    ),
    parameters={
        "type": "object",
        "properties": {
            "question": {
                "type": "string",
                "description": "Natural language request describing the location and radius."
            }
        },
        "required": ["question"]
    },
    handler=nearby_accounts_handler
))

# --- Helper to load local image as base64 ---
def get_base64_image(image_path):
    with open(image_path, "rb") as f:
        return base64.b64encode(f.read()).decode()


# ── PAGE CONFIG ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="American Equity AI",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Path to your eagle logo
image_path = Path("app/source/eagle.png")

# Encode image
encoded_image = get_base64_image(image_path) if image_path.exists() else ""

# ── STYLES ────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@600;700&family=DM+Sans:wght@300;400;500;600&display=swap');

:root {
    --navy:       #0B2545;
    --navy-mid:   #13376b;
    --navy-light: #1a4a8a;
    --gold:       #C9972B;
    --gold-light: #E8B84B;
    --cream:      #F4F0E8;
    --white:      #FFFFFF;
    --border:     rgba(11,37,69,0.12);
    --card-bg:    rgba(255,255,255,0.85);
}

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif !important;
}

.stApp {
    background: var(--cream);
    color: var(--navy);
}

/* MAIN BODY WATERMARK (EXCLUDES SIDEBAR) */
[data-testid="stAppViewContainer"]::before {
    content: "";
    position: fixed;

    /* start AFTER sidebar */
    left: 300px;
    top: 0;

    width: calc(100% - 300px);
    height: 100%;

    background-image: url("data:image/png;base64,""" + encoded_image + """");

    background-repeat: no-repeat;
    background-size: contain;
    background-position: center;

    opacity: 0.20;
    filter: contrast(3.5) brightness(0.75);

    pointer-events: none;
    z-index: 0;
}

# /* Eagle watermark */
# .stApp::before {
#     content: "🦅";
#     position: fixed;
#     top: 50%;
#     left: 58%;
#     transform: translate(-50%, -50%);
#     font-size: 460px;
#     opacity: 0.15;
#     pointer-events: none;
#     z-index: 0;
#     line-height: 1;
# }




/* Sidebar */
section[data-testid="stSidebar"] {
    background: var(--navy) !important;
    border-right: 1px solid rgba(201,151,43,0.25) !important;
}
section[data-testid="stSidebar"] > div {
    padding-top: 0 !important;
}
section[data-testid="stSidebar"] * {
    color: var(--white) !important;
}

.sb-header {
    padding: 22px 16px 16px;
    text-align: center;
    border-bottom: 2px solid var(--gold);
    background: linear-gradient(170deg, #0d2d52 0%, #0B2545 100%);
}
.sb-sub {
    font-size: 0.6rem;
    letter-spacing: 2.5px;
    text-transform: uppercase;
    color: var(--gold-light) !important;
    margin-top: 8px;
}
.sb-section {
    margin: 10px 12px;
    padding: 12px 14px;
    border-radius: 10px;
    background: rgba(255,255,255,0.05);
    border: 1px solid rgba(201,151,43,0.15);
}
.sb-section-title {
    font-size: 0.6rem;
    letter-spacing: 2.5px;
    text-transform: uppercase;
    color: var(--gold-light) !important;
    margin-bottom: 10px;
    font-weight: 600;
}
.agent-row {
    display: flex;
    align-items: center;
    gap: 10px;
    margin-top: 8px;
}
.agent-initials {
    width: 34px;
    height: 34px;
    border-radius: 50%;
    background: linear-gradient(135deg, #C9972B, #1a4a8a);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 0.75rem;
    font-weight: 700;
    color: white;
    flex-shrink: 0;
}
.agent-name { font-size: 0.85rem; font-weight: 600; }
.agent-status {
    font-size: 0.68rem;
    color: rgba(232,184,75,0.85) !important;
    display: flex;
    align-items: center;
    gap: 5px;
    margin-top: 2px;
}
.green-dot {
    width: 7px; height: 7px;
    border-radius: 50%;
    background: #22c55e;
    display: inline-block;
    flex-shrink: 0;
}
.step-row {
    display: flex;
    align-items: flex-start;
    gap: 9px;
    margin-bottom: 9px;
    font-size: 0.8rem;
    line-height: 1.4;
}
.step-badge {
    width: 20px; height: 20px;
    border-radius: 50%;
    background: var(--gold);
    color: var(--navy) !important;
    font-size: 0.65rem;
    font-weight: 700;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    margin-top: 1px;
}

/* Main header */
.main-header {
    display: flex;
    align-items: center;
    gap: 16px;
    padding: 20px 26px;
    background: linear-gradient(130deg, var(--navy) 0%, var(--navy-mid) 100%);
    border-radius: 14px;
    margin-bottom: 20px;
    box-shadow: 0 6px 28px rgba(11,37,69,0.16);
    position: relative;
    overflow: hidden;
}
.main-header::after {
    content: "";
    position: absolute;
    right: -30px; top: -30px;
    width: 160px; height: 160px;
    border-radius: 50%;
    background: rgba(201,151,43,0.07);
    pointer-events: none;
}
.h-icon {
    width: 52px; height: 52px;
    background: linear-gradient(135deg, var(--gold), var(--gold-light));
    border-radius: 12px;
    display: flex; align-items: center; justify-content: center;
    font-size: 1.7rem;
    flex-shrink: 0;
    box-shadow: 0 4px 12px rgba(201,151,43,0.3);
}
.h-title {
    font-family: 'Playfair Display', serif;
    font-size: 1.45rem;
    font-weight: 700;
    color: white;
    line-height: 1.2;
}
.h-sub {
    font-size: 0.72rem;
    color: rgba(232,184,75,0.85);
    letter-spacing: 1.8px;
    text-transform: uppercase;
    margin-top: 3px;
}
.h-badge {
    margin-left: auto;
    background: rgba(34,197,94,0.12);
    border: 1px solid rgba(34,197,94,0.3);
    border-radius: 20px;
    padding: 5px 13px;
    font-size: 0.68rem;
    color: #86efac !important;
    letter-spacing: 1px;
    display: flex;
    align-items: center;
    gap: 6px;
    white-space: nowrap;
}
.live-dot {
    width: 7px; height: 7px;
    border-radius: 50%;
    background: #22c55e;
    display: inline-block;
    flex-shrink: 0;
}

/* Chat */
.stChatMessage {
    border-radius: 12px !important;
    margin-bottom: 10px !important;
    box-shadow: 0 2px 8px rgba(11,37,69,0.06) !important;
    border: 1px solid var(--border) !important;
}
[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) {
    background: linear-gradient(135deg, var(--navy) 0%, var(--navy-mid) 100%) !important;
}
[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) p {
    color: var(--white) !important;
}
[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]) {
    background: var(--card-bg) !important;
}

/* Chat input — force white border */
[data-testid="stBottom"] {
    background: #1a1a2e !important;
    padding: 14px 16px !important;
}
[data-testid="stChatInput"],
[data-testid="stChatInput"] > div,
.stChatInputContainer,
div[data-testid="stChatInputContainer"] {
    border: 2.5px solid #FFFFFF !important;
    border-radius: 14px !important;
    background: #1e2a3a !important;
    box-shadow: 0 0 0 1px rgba(255,255,255,0.15), 0 6px 24px rgba(0,0,0,0.4) !important;
    outline: none !important;
}
.stChatInputContainer:focus-within,
div[data-testid="stChatInputContainer"]:focus-within {
    border-color: var(--gold) !important;
    box-shadow: 0 0 0 1px var(--gold), 0 6px 28px rgba(201,151,43,0.3) !important;
}
.stChatInputContainer textarea,
[data-testid="stChatInput"] textarea {
    # color: #FFFFFF !important;
    color: #000000 !important;
    font-size: 0.95rem !important;
    background: transparent !important;
}
.stChatInputContainer textarea::placeholder,
[data-testid="stChatInput"] textarea::placeholder {
    color: rgba(255,255,255,0.5) !important;
    font-size: 0.92rem !important;
}

/* Selectbox */
.stSelectbox div[data-baseweb="select"] > div {
    border-radius: 8px !important;
    background: rgba(255,255,255,0.08) !important;
    border-color: rgba(201,151,43,0.25) !important;
}

::-webkit-scrollbar { width: 4px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: rgba(11,37,69,0.18); border-radius: 10px; }

#MainMenu, footer, header { visibility: hidden; }

/* Allow watermark to be visible */
[data-testid="stMain"], 
[data-testid="stHeader"] {
    background: transparent !important;
}

</style>
""", unsafe_allow_html=True)

# ── SIDEBAR ───────────────────────────────────────────────────────────────────
with st.sidebar:

    # Logo header — uses your actual logo file
    st.markdown('<div class="sb-header">', unsafe_allow_html=True)
    try:
        st.image("data/american_equity_logo.png", width=130)
    except Exception:
        st.markdown('<div style="font-size:2.4rem;margin-bottom:4px;">🦅</div>'
                    '<div style="font-family:Georgia,serif;font-size:1rem;font-weight:700;color:white;">American Equity</div>',
                    unsafe_allow_html=True)
    st.markdown('<div class="sb-sub">Investment Life Insurance</div></div>', unsafe_allow_html=True)

    # Active agent
    agents = get_sales_agents()
    if "current_user" not in st.session_state:
        st.session_state.current_user = agents[0] if agents else "Unknown"

    st.markdown('<div class="sb-section"><div class="sb-section-title">Active Agent</div>', unsafe_allow_html=True)
    selected_agent = st.selectbox(
        "Agent",
        options=agents,
        index=agents.index(st.session_state.current_user) if st.session_state.current_user in agents else 0,
        label_visibility="collapsed"
    )
    st.session_state.current_user = selected_agent
    initials = "".join([n[0] for n in selected_agent.split()[:2]]) if selected_agent != "Unknown" else "?"

    st.markdown(f"""
        <div class="agent-row">
            <div class="agent-initials">{initials}</div>
            <div>
                <div class="agent-name">{selected_agent}</div>
                <div class="agent-status">
                    <span class="green-dot"></span>Active session
                </div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # How it works
    st.markdown("""
    <div class="sb-section">
        <div class="sb-section-title">How it works</div>
        <div class="step-row"><div class="step-badge">1</div><div>Ask a question in plain English</div></div>
        <div class="step-row"><div class="step-badge">2</div><div>AI selects the right tool</div></div>
        <div class="step-row"><div class="step-badge">3</div><div>Query runs with your context</div></div>
        <div class="step-row" style="margin-bottom:0"><div class="step-badge">4</div><div>Results appear in chat</div></div>
    </div>
    """, unsafe_allow_html=True)

    # Group - 4 (team member)
    st.markdown("""
    <div class="sb-section">
        <div class="sb-section-title">Group - 4</div>
        <div class="step-row"><div class="step-badge">1</div><div>Shahzad Choudhary</div></div>
        <div class="step-row"><div class="step-badge">2</div><div>Heath Verhasselt</div></div>
        <div class="step-row"><div class="step-badge">3</div><div>Wanying Li</div></div>
        <div class="step-row" style="margin-bottom:0"><div class="step-badge">4</div><div>Divyesh Senthilkumar</div></div>
    </div>
    """, unsafe_allow_html=True)


# ── MAIN ──────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="main-header">
    <div class="h-icon">🤖</div>
    <div>
        <div class="h-title">AI Sales Assistant</div>
        <div class="h-sub">American Equity · Powered by AI</div>
    </div>
    <div class="h-badge"><span class="live-dot"></span>Live</div>
</div>
""", unsafe_allow_html=True)

# ── CHAT ──────────────────────────────────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": f"👋 Hello! I'm your American Equity AI Sales Assistant, acting as **{st.session_state.current_user}**.\n\nAsk me anything about your sales data — accounts, deals, pipeline, interactions, or nearby accounts."
        }
    ]

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

user_question = st.chat_input("✏️  Ask me anything about your sales...")
if user_question:
    st.session_state.messages.append({"role": "user", "content": user_question})
    with st.chat_message("user"):
        st.markdown(user_question)

    with st.chat_message("assistant"):
        with st.spinner("Analyzing your data..."):
            reply = agent_answer(user_question)
            st.markdown(reply)

    st.session_state.messages.append({"role": "assistant", "content": reply})
