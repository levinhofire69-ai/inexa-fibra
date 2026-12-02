import base64
import textwrap
import urllib.parse
from datetime import datetime
from pathlib import Path

import gspread
import streamlit as st
from google.oauth2.service_account import Credentials


# =========================================================
# PAGE CONFIG
# =========================================================
st.set_page_config(
    page_title="Inexa Telecom | Fibra Óptica em Mato Grosso",
    page_icon="📡",
    layout="wide",
    initial_sidebar_state="collapsed",
)


# =========================================================
# CONSTANTES
# =========================================================
WHATSAPP_EDUARDO = "5566992247094"
VENDEDOR_REF = "Ricardo"
NOME_PLANILHA_GOOGLE = "Leads_Inexa_Ricardo"

# ✅ BUG #8: usar BASE_DIR (resolve no Cloud)
BASE_DIR = Path(__file__).parent if "__file__" in globals() else Path.cwd()
LOGO_FILE = BASE_DIR / "image_a07785.png"
BANNER_EXCLUSIVOS = BASE_DIR / "image_950398.jpg"
BANNER_PREMIUM = BASE_DIR / "image_950e7d.jpg"


# =========================================================
# PLANOS
# =========================================================
PLANOS = [
    {
        "mega": "500",
        "streamings": "WATCH + UNIVERSAL",
        "itens": ["+ 24 canais ao vivo", "+ Roteador em comodato", "+ Instalação gratuita (CPF aprovado)"],
        "valor": "99",
        "selecao": "500 MEGA (WATCH + UNIVERSAL + 24 canais) — R$ 99,00/mês",
        "popular": False,
    },
    {
        "mega": "600",
        "streamings": "WATCH + TELECINE",
        "itens": ["+ 26 canais ao vivo", "+ Roteador em comodato", "+ Instalação gratuita (CPF aprovado)"],
        "valor": "129",
        "selecao": "600 MEGA (WATCH + TELECINE + 26 canais) — R$ 129,00/mês",
        "popular": False,
    },
    {
        "mega": "700",
        "streamings": "WATCH + TELECINE + HBO MAX",
        "itens": ["+ 26 canais ao vivo", "+ Roteador em comodato", "+ Instalação gratuita (CPF aprovado)"],
        "valor": "159",
        "selecao": "700 MEGA (WATCH + TELECINE + HBO MAX + 26 canais) — R$ 159,00/mês",
        "popular": True,  # ✅ destaque de conversão
    },
    {
        "mega": "800",
        "streamings": "WATCH + SPORTV + ESPN + HBO MAX + TELECINE",
        "itens": ["+ 71 canais ao vivo", "+ Roteador em comodato", "+ Instalação gratuita (CPF aprovado)"],
        "valor": "199",
        "selecao": "800 MEGA (WATCH + SPORTV + ESPN + HBO MAX + TELECINE + 71 canais) — R$ 199,00/mês",
        "popular": False,
    },
    {
        "mega": "900",
        "streamings": "WATCH + TELECINE + ESPN + SPORTV + PREMIERE",
        "itens": ["+ 76 canais ao vivo", "+ Roteador em comodato", "+ Instalação gratuita (CPF aprovado)"],
        "valor": "249",
        "selecao": "900 MEGA (WATCH + TELECINE + ESPN + SPORTV + PREMIERE + 76 canais) — R$ 249,00/mês",
        "popular": False,
    },
]

OPCOES_PLANOS_FORM = [p["selecao"] for p in PLANOS] + [
    "NEGATIVADO — Plano 100 Mbps (pode aumentar • taxa de adesão maior)"
]

MODALIDADES = [
    "Análise de CPF (Aprovado = Instalação Gratuita)",
    "Negativado (Plano 100 Mbps, pode aumentar • Taxa de adesão maior)",
]


# =========================================================
# HELPERS
# =========================================================
def _btn_width_kwargs():
    """✅ BUG #1: compatível com Streamlit antigo e novo."""
    try:
        v = st.__version__.split(".")
        if int(v[0]) > 1 or (int(v[0]) == 1 and int(v[1]) >= 42):
            return {"width": "stretch"}
    except Exception:
        pass
    return {"use_container_width": True}


def carregar_logo_base64(caminho: Path):
    try:
        if caminho.exists():
            return base64.b64encode(caminho.read_bytes()).decode("utf-8")
    except Exception:
        pass
    return None


LOGO_B64 = carregar_logo_base64(LOGO_FILE)
LOGO_HTML = (
    f'<img src="data:image/png;base64,{LOGO_B64}" alt="Inexa Telecom" '
    f'style="height:46px;width:auto;object-fit:contain;">'
    if LOGO_B64
    else '<span style="font-size:1.6rem;font-weight:900;color:#D61C24;">inexa TELECOM</span>'
)


# =========================================================
# GOOGLE SHEETS (✅ BUG #4: cached)
# =========================================================
@st.cache_resource(show_spinner=False)
def _get_sheet():
    scopes = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive",
    ]
    creds = Credentials.from_service_account_info(
        st.secrets["gcp_service_account"], scopes=scopes
    )
    client = gspread.authorize(creds)
    return client.open(NOME_PLANILHA_GOOGLE).sheet1


def salvar_lead(registro: dict) -> None:
    sheet = _get_sheet()
    if not sheet.get_all_values():
        sheet.append_row(list(registro.keys()))
    sheet.append_row(list(registro.values()))


def montar_link_whatsapp(dados: dict) -> str:
    mensagem = (
        f"Olá Eduardo! Novo pré-cadastro (Ref. interna: {VENDEDOR_REF}):\n"
        f"- *Nome:* {dados['nome']}\n"
        f"- *Telefones:* {dados['telefones']}\n"
        f"- *CPF:* {dados['cpf']}\n"
        f"- *E-mail:* {dados['email']}\n"
        f"- *Endereço:* {dados['endereco']}\n"
        f"- *Plano:* {dados['plano']}\n"
        f"- *Modalidade:* {dados['modalidade']}\n"
        f"- *Vencimento:* Dia 10 (padrão)\n"
        f"- *Prazo:* 03 a 05 dias úteis após assinatura do link do contrato\n\n"
        f"Vou enviar a foto do documento (RG/CPF ou CNH) por aqui para seguir com o cadastro."
    )
    return f"https://wa.me/{WHATSAPP_EDUARDO}?text={urllib.parse.quote(mensagem)}"


# =========================================================
# CSS
# =========================================================
CSS = textwrap.dedent("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@500;600;700;800;900&display=swap');

    #MainMenu, footer, header {visibility: hidden;}

    html, body, [class*="css"], .stApp {
        font-family: 'Montserrat', sans-serif;
        color: #111827;
    }
    .stApp { background: #F4F5F7; }

    .block-container {
        max-width: 1180px;
        padding-top: 0.8rem;
        padding-bottom: 3rem;
    }

    @keyframes fadeSlideUp {
        0% { opacity: 0; transform: translateY(16px); }
        100% { opacity: 1; transform: translateY(0); }
    }
    @keyframes pulseGlow {
        0%,100% { box-shadow: 0 8px 22px rgba(214,28,36,.28); transform: scale(1); }
        50% { box-shadow: 0 12px 30px rgba(214,28,36,.46); transform: scale(1.015); }
    }
    @keyframes shineSweep {
        0% { left: -120%; }
        60%,100% { left: 140%; }
    }
    @keyframes floatDot {
        0%,100% { transform: translateY(0); }
        50% { transform: translateY(-3px); }
    }

    /* ---------- HEADER ---------- */
    .top-red-bar {
        background: linear-gradient(90deg,#B9121B,#D61C24 50%,#B9121B);
        color: #fff; font-size: .78rem; font-weight: 600;
        padding: 8px 18px; border-radius: 10px 10px 0 0;
        display: flex; justify-content: space-between; align-items: center;
        animation: fadeSlideUp .45s ease both;
    }
    .live-dot {
        display: inline-block; width: 8px; height: 8px;
        background: #4ADE80; border-radius: 50%; margin-right: 6px;
        animation: floatDot 1.6s infinite ease-in-out;
    }
    .white-header {
        background: #fff; padding: 14px 24px; border-radius: 0 0 12px 12px;
        box-shadow: 0 6px 20px rgba(0,0,0,.06);
        display: flex; justify-content: space-between; align-items: center;
        margin-bottom: 20px; flex-wrap: wrap; gap: 12px;
        animation: fadeSlideUp .55s ease both;
    }
    .header-links { display: flex; gap: 20px; font-size: .85rem; font-weight: 700; color: #1F2937; }
    .header-links a { color: inherit; text-decoration: none; transition: color .2s, transform .2s; }
    .header-links a:hover { color: #D61C24; transform: translateY(-1px); }
    .header-tag-fibra {
        background: #FEF2F2; color: #D61C24; border: 1px solid #FECACA;
        padding: 6px 14px; border-radius: 999px;
        font-size: .78rem; font-weight: 700;
    }

    /* ---------- HERO ---------- */
    .inexa-hero {
        position: relative; overflow: hidden;
        background: radial-gradient(circle at 78% 35%, #F22932, #C8141C 55%, #8F0910);
        border-radius: 20px; padding: 38px 34px; color: #fff;
        margin-bottom: 22px;
        box-shadow: 0 16px 36px rgba(214,28,36,.24);
        animation: fadeSlideUp .65s ease both;
    }
    .inexa-hero::after {
        content: ""; position: absolute; top: 0; left: -120%;
        width: 55%; height: 100%;
        background: linear-gradient(115deg, transparent 0%, rgba(255,255,255,.14) 50%, transparent 100%);
        animation: shineSweep 5.5s infinite ease-in-out; pointer-events: none;
    }
    .hero-kicker {
        font-size: .85rem; font-weight: 700; letter-spacing: .08em;
        text-transform: uppercase; color: #FFE4E6; margin-bottom: 6px;
    }
    .hero-main-title {
        font-size: 2.65rem; font-weight: 900; line-height: 1.08;
        color: #fff; margin: 0 0 18px 0;
    }
    .hero-sub-label {
        font-size: .82rem; font-weight: 700; letter-spacing: .08em;
        text-transform: uppercase; color: #FECDD3; margin-bottom: 6px;
    }
    .hero-price-row { display: flex; align-items: baseline; gap: 14px; flex-wrap: wrap; margin-bottom: 18px; }
    .hero-mega-pill {
        background: #111827; color: #fff; font-size: 1.25rem; font-weight: 800;
        padding: 8px 16px; border-radius: 10px; border: 1px solid rgba(255,255,255,.16);
    }
    .hero-rs { font-size: 1.1rem; font-weight: 700; color: #FFE4E6; }
    .hero-val { font-size: 3.1rem; font-weight: 900; color: #fff; line-height: 1; }
    .hero-mes { font-size: .95rem; font-weight: 600; color: #FFE4E6; }
    .hero-info-strip {
        background: rgba(17,24,39,.38); border: 1px solid rgba(255,255,255,.22);
        border-radius: 12px; padding: 12px 16px;
        font-size: .88rem; color: #fff; line-height: 1.55;
    }

    /* ---------- TRUST BAR ---------- */
    .trust-bar {
        display: grid; grid-template-columns: repeat(4, 1fr);
        gap: 12px; margin-bottom: 30px;
        animation: fadeSlideUp .7s ease both;
    }
    .trust-item {
        background: #fff; border: 1px solid #E5E7EB; border-radius: 14px;
        padding: 14px 12px; text-align: center;
        box-shadow: 0 4px 14px rgba(15,23,42,.04);
    }
    .trust-item .ico { font-size: 1.5rem; display: block; margin-bottom: 4px; }
    .trust-item .lbl { font-size: .76rem; font-weight: 700; color: #1F2937; }

    /* ---------- PLANOS ---------- */
    .plans-heading { text-align: center; margin-bottom: 26px; animation: fadeSlideUp .7s ease both; }
    .plans-mini-tag { color: #D61C24; font-size: .82rem; font-weight: 700; margin-bottom: 6px; animation: floatDot 2.4s infinite ease-in-out; }
    .plans-heading h2 { font-size: 2.15rem; font-weight: 800; color: #111827; margin: 0 0 6px 0; }
    .plans-heading h2 span { color: #D61C24; }
    .plans-heading p { color: #4B5563; font-size: .92rem; margin: 0; }

    .site-plan-card {
        position: relative;
        background: #fff; border: 1px solid #E5E7EB; border-radius: 18px;
        padding: 28px 20px 22px 20px; text-align: center;
        box-shadow: 0 8px 24px rgba(15,23,42,.05);
        margin-bottom: 18px;
        min-height: 430px;                 /* ✅ BUG #6: altura uniforme */
        display: flex; flex-direction: column; justify-content: space-between;
        transition: transform .28s cubic-bezier(.22,1,.36,1), box-shadow .28s, border-color .28s;
        animation: fadeSlideUp .75s ease both;
    }
    .site-plan-card:hover {
        transform: translateY(-7px) scale(1.01);
        box-shadow: 0 18px 36px rgba(214,28,36,.16);
        border-color: #F87171;
    }
    .site-plan-card.is-popular {
        border: 2px solid #D61C24;
        box-shadow: 0 12px 30px rgba(214,28,36,.18);
    }
    .site-plan-card.is-popular:hover {
        transform: translateY(-7px) scale(1.03);
    }
    .popular-badge {
        position: absolute; top: -14px; left: 50%; transform: translateX(-50%);
        background: #D61C24; color: #fff;
        padding: 5px 16px; border-radius: 999px;
        font-size: .72rem; font-weight: 800; letter-spacing: .05em;
        text-transform: uppercase;
        box-shadow: 0 4px 12px rgba(214,28,36,.35);
        white-space: nowrap;
    }
    .card-mega-title { font-size: 1.7rem; font-weight: 900; color: #111827; margin-bottom: 10px; }
    .card-mega-title span { color: #D61C24; font-weight: 800; font-size: 1.15rem; }
    .card-streaming-line {
        font-size: .84rem; font-weight: 800; color: #111827; letter-spacing: .02em;
        min-height: 40px; display: flex; align-items: center; justify-content: center;
        margin-bottom: 10px;
    }
    .card-perks { list-style: none; padding: 0; margin: 0 0 16px 0; font-size: .8rem; color: #374151; line-height: 1.65; }
    .card-apartir { font-size: .78rem; color: #4B5563; text-align: left; padding-left: 10px; }
    .card-price-big { margin: 4px 0 6px 0; color: #111827; }
    .card-price-rs { font-size: .85rem; font-weight: 700; color: #374151; }
    .card-price-num { font-size: 2.35rem; font-weight: 900; color: #111827; letter-spacing: -.03em; }
    .card-price-cents { font-size: .95rem; font-weight: 700; color: #374151; }
    .card-consultor { font-size: .76rem; color: #4B5563; margin-bottom: 14px; }
    .card-btn-visual {
        display: block; text-decoration: none;
        background: linear-gradient(90deg,#D61C24,#E11D48);
        color: #fff !important; font-weight: 700; font-size: .88rem;
        padding: 10px 16px; border-radius: 999px;
        transition: transform .2s, filter .2s;
    }
    .site-plan-card:hover .card-btn-visual { filter: brightness(1.07); transform: scale(1.02); }

    /* ---------- INFO PANEL ---------- */
    .info-panel {
        background: #fff; border: 1px solid #E5E7EB; border-left: 5px solid #D61C24;
        border-radius: 16px; padding: 20px 22px; margin-bottom: 22px;
        box-shadow: 0 6px 18px rgba(15,23,42,.04);
        animation: fadeSlideUp .8s ease both;
    }
    .info-panel h3 { font-size: 1.15rem; font-weight: 800; color: #111827; margin: 0 0 10px 0; }
    .info-panel p, .info-panel li { font-size: .88rem; color: #1F2937; line-height: 1.65; }

    /* ---------- FORM HEADER ---------- */
    .form-header-title { font-size: 1.45rem; font-weight: 800; color: #111827 !important; margin: 10px 0 4px 0; }
    .form-header-sub { font-size: .9rem; font-weight: 500; color: #374151 !important; margin: 0 0 14px 0; }

    /* ---------- FORM ---------- */
    div[data-testid="stForm"] {
        background: #fff !important;
        border: 1px solid #D1D5DB !important;
        border-top: 5px solid #D61C24 !important;
        border-radius: 18px !important;
        padding: 24px !important;
        box-shadow: 0 10px 26px rgba(15,23,42,.06) !important;
        animation: fadeSlideUp .85s ease both;
    }
    div[data-testid="stForm"] label,
    div[data-testid="stForm"] [data-testid="stWidgetLabel"] p,
    div[data-testid="stForm"] .stMarkdown p {
        color: #111827 !important; font-weight: 700 !important;
        font-size: .88rem !important; opacity: 1 !important;
    }
    div[data-testid="stForm"] input,
    div[data-testid="stForm"] textarea {
        background-color: #1F2937 !important;
        color: #fff !important;
        -webkit-text-fill-color: #fff !important;
        border: 1px solid #374151 !important;
        border-radius: 10px !important;
    }
    div[data-testid="stForm"] input::placeholder,
    div[data-testid="stForm"] textarea::placeholder {
        color: #D1D5DB !important;
        -webkit-text-fill-color: #D1D5DB !important;
        opacity: 1 !important;
    }
    div[data-testid="stForm"] [data-baseweb="select"] > div {
        background-color: #1F2937 !important;
        color: #fff !important;
        border: 1px solid #374151 !important;
        border-radius: 10px !important;
    }
    div[data-testid="stForm"] [data-baseweb="select"] span,
    div[data-testid="stForm"] [data-baseweb="select"] div {
        color: #fff !important;
        -webkit-text-fill-color: #fff !important;
    }

    /* ✅ BUG #2: dropdown do selectbox legível */
    div[data-baseweb="popover"] { background: #fff !important; }
    div[data-baseweb="popover"] ul[role="listbox"] { background: #fff !important; }
    div[data-baseweb="popover"] li[role="option"] {
        color: #111827 !important;
        background: #fff !important;
        font-weight: 600 !important;
    }
    div[data-baseweb="popover"] li[role="option"]:hover,
    div[data-baseweb="popover"] li[role="option"][aria-selected="true"] {
        background: #FEF2F2 !important;
        color: #D61C24 !important;
    }

    /* ---------- BOTÃO SUBMIT ---------- */
    div[data-testid="stFormSubmitButton"] > button,
    div[data-testid="stForm"] button[kind="primaryFormSubmit"] {
        width: 100%;
        background: linear-gradient(90deg,#D61C24,#E11D48);
        color: #fff !important;
        -webkit-text-fill-color: #fff !important;
        font-weight: 700; font-size: .98rem;
        border: none; border-radius: 999px;
        padding: .78rem 1.4rem;
        animation: pulseGlow 2.8s infinite ease-in-out;
        transition: transform .2s, background .2s;
    }
    div[data-testid="stFormSubmitButton"] > button:hover,
    div[data-testid="stForm"] button[kind="primaryFormSubmit"]:hover {
        background: linear-gradient(90deg,#B0141B,#BE123C);
        transform: translateY(-2px);
    }

    /* ---------- SUCCESS STATE ---------- */
    .success-box {
        background: #F0FDF4; border: 2px solid #4ADE80; border-radius: 18px;
        padding: 28px; text-align: center; margin-bottom: 16px;
        animation: fadeSlideUp .6s ease both;
    }
    .success-box h3 { color: #065F46; font-size: 1.4rem; font-weight: 800; margin: 0 0 8px 0; }
    .success-box p { color: #047857; font-size: .95rem; margin: 0 0 18px 0; }

    /* ---------- RESPONSIVE ---------- */
    @media (max-width: 768px) {
        .block-container { padding-left: .8rem; padding-right: .8rem; }
        .hero-main-title { font-size: 1.9rem; }
        .hero-val { font-size: 2.3rem; }
        .inexa-hero { padding: 26px 20px; }
        .trust-bar { grid-template-columns: repeat(2, 1fr); }
        .white-header { padding: 12px 16px; }
        .header-links { display: none; }
        .plans-heading h2 { font-size: 1.6rem; }
        .site-plan-card { min-height: auto; padding: 22px 16px; }
        .card-price-num { font-size: 2rem; }
    }
    </style>
""")
st.markdown(CSS, unsafe_allow_html=True)


# =========================================================
# STATE (✅ BUG #3 e #5: controla sucesso + aviso)
# =========================================================
if "lead_enviado" not in st.session_state:
    st.session_state.lead_enviado = False
    st.session_state.wa_link = ""
    st.session_state.save_error = None


# =========================================================
# HEADER
# =========================================================
st.markdown(
    f"""
    <div class="top-red-bar">
        <span><span class="live-dot"></span>Mato Grosso • Fibra Óptica</span>
        <span>Atendimento digital rápido</span>
    </div>
    <div class="white-header">
        <div>{LOGO_HTML}</div>
        <div class="header-links">
            <a href="#planos">Planos</a>
            <a href="#condicoes">Regras</a>
            <a href="#pre-cadastro">Pré-Cadastro</a>
        </div>
        <div class="header-tag-fibra">⚡ 100% Fibra Óptica</div>
    </div>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# HERO
# =========================================================
st.markdown(
    """
    <div class="inexa-hero">
        <div class="hero-kicker">CONECTAMOS O MATO GROSSO COM</div>
        <h1 class="hero-main-title">Fibra Óptica<br>de Qualidade</h1>
        <div class="hero-sub-label">PLANOS À PARTIR DE</div>
        <div class="hero-price-row">
            <span class="hero-mega-pill">500 Mega</span>
            <span class="hero-rs">R$</span>
            <span class="hero-val">99</span>
            <span class="hero-mes">,00/mês</span>
        </div>
        <div class="hero-info-strip">
            ✅ <b>Análise de CPF:</b> aprovado, <b>instalação gratuita</b> &nbsp;|&nbsp;
            🔓 <b>Negativados:</b> plano inicial <b>100 Mbps</b> (pode aumentar) com <b>taxa de adesão maior</b> &nbsp;|&nbsp;
            📅 Vencimento <b>dia 10</b> • <b>03 a 05 dias úteis</b> após assinatura do contrato.
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# TRUST BAR (novo — aumenta confiança)
# =========================================================
st.markdown(
    """
    <div class="trust-bar">
        <div class="trust-item"><span class="ico">⚡</span><span class="lbl">100% Fibra Óptica</span></div>
        <div class="trust-item"><span class="ico">🛡️</span><span class="lbl">Instalação Gratuita*</span></div>
        <div class="trust-item"><span class="ico">🎬</span><span class="lbl">Streamings Inclusos</span></div>
        <div class="trust-item"><span class="ico">🤝</span><span class="lbl">Atendimento Humano</span></div>
    </div>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# PLANOS
# =========================================================
st.markdown(
    '<div id="planos"></div>'
    """
    <div class="plans-heading">
        <div class="plans-mini-tag">📡 Nossos Planos</div>
        <h2>O plano <span>perfeito</span> para você!</h2>
        <p>Fibra óptica de verdade, com entretenimento incluso e sem taxa escondida.</p>
    </div>
    """,
    unsafe_allow_html=True,
)


def render_card(p: dict) -> str:
    perks_html = "".join(f"<li>{item}</li>" for item in p["itens"])
    popular_class = "is-popular" if p["popular"] else ""
    badge_html = '<div class="popular-badge">🔥 Mais Popular</div>' if p["popular"] else ""
    return f"""
    <div class="site-plan-card {popular_class}">
        {badge_html}
        <div>
            <div class="card-mega-title">📡 {p['mega']} <span>MEGA</span></div>
            <div class="card-streaming-line">{p['streamings']}</div>
            <ul class="card-perks">{perks_html}</ul>
        </div>
        <div>
            <div class="card-apartir">A partir de</div>
            <div class="card-price-big">
                <span class="card-price-rs">R$</span>
                <span class="card-price-num">{p['valor']}</span>
                <span class="card-price-cents">,00/mês</span>
            </div>
            <div class="card-consultor">Atendimento rápido via WhatsApp</div>
            <a href="#pre-cadastro" class="card-btn-visual">Contratar 👇</a>
        </div>
    </div>
    """


c1, c2, c3 = st.columns(3)
with c1:
    st.markdown(render_card(PLANOS[0]), unsafe_allow_html=True)
with c2:
    st.markdown(render_card(PLANOS[1]), unsafe_allow_html=True)
with c3:
    st.markdown(render_card(PLANOS[2]), unsafe_allow_html=True)

_, p1, p2, _ = st.columns([0.15, 1.35, 1.35, 0.15])
with p1:
    st.markdown(render_card(PLANOS[3]), unsafe_allow_html=True)
with p2:
    st.markdown(render_card(PLANOS[4]), unsafe_allow_html=True)

# Banners promocionais
if BANNER_EXCLUSIVOS.exists() or BANNER_PREMIUM.exists():
    with st.expander("🖼️ Ver artes promocionais"):
        if BANNER_EXCLUSIVOS.exists():
            st.image(str(BANNER_EXCLUSIVOS), use_container_width=True)
        if BANNER_PREMIUM.exists():
            st.image(str(BANNER_PREMIUM), use_container_width=True)


# =========================================================
# CONDIÇÕES
# =========================================================
st.markdown(
    '<div id="condicoes"></div>'
    """
    <div class="info-panel">
        <h3>📋 Condições para contratação</h3>
        <ul style="margin-bottom:0; padding-left:18px;">
            <li><b>Análise de CPF:</b> sendo aprovado, a <b>instalação é gratuita</b>.</li>
            <li><b>Negativados:</b> plano inicial de <b>100 Mbps</b> (pode aumentar) com <b>taxa de adesão maior</b>.</li>
            <li><b>Equipamentos e fidelidade:</b> <b>comodato</b> e <b>fidelização de 12 meses</b>.</li>
            <li><b>Vencimento e prazo:</b> vencimento <b>dia 10</b>; <b>03 a 05 dias úteis</b> após assinatura do contrato.</li>
            <li><b>Cadastro:</b> preencha abaixo e, no WhatsApp, envie a foto do documento (<b>RG/CPF ou CNH</b>).</li>
        </ul>
    </div>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# FORM / SUCCESS
# =========================================================
st.markdown('<div id="pre-cadastro"></div>', unsafe_allow_html=True)

if not st.session_state.lead_enviado:
    st.markdown(
        """
        <div class="form-header-title">📝 Pré-Cadastro Rápido</div>
        <p class="form-header-sub">Preencha seus dados para registrar o pedido e seguir direto para o atendimento no WhatsApp.</p>
        """,
        unsafe_allow_html=True,
    )

    with st.form("form_pre_cadastro_inexa", clear_on_submit=False):
        col_esq, col_dir = st.columns(2)
        with col_esq:
            nome = st.text_input("Nome completo *", placeholder="Ex.: João da Silva")
            telefones = st.text_input("Telefones para contato *", placeholder="Ex.: (66) 99999-9999 / (66) 98888-8888")
            cpf = st.text_input("CPF *", placeholder="000.000.000-00")
        with col_dir:
            email = st.text_input("E-mail *", placeholder="cliente@exemplo.com")
            plano_escolhido = st.selectbox("Plano que deseja contratar *", OPCOES_PLANOS_FORM)
            modalidade_escolhida = st.selectbox("Modalidade *", MODALIDADES)

        endereco = st.text_area(
            "CEP, nome e número da casa e ponto de referência *",
            placeholder="Ex.: CEP 78700-000, Rua das Flores, casa/nº 120, próximo ao mercado...",
            height=88,
        )
        submitted = st.form_submit_button("Registrar e ir para o WhatsApp")

    if submitted:
        if not all([nome.strip(), telefones.strip(), cpf.strip(), email.strip(), endereco.strip()]):
            st.error("Preencha todos os campos obrigatórios (*) antes de continuar.")
        else:
            registro = {
                "data_hora": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "indicado_por": VENDEDOR_REF,
                "nome": nome.strip(),
                "telefones": telefones.strip(),
                "cpf": cpf.strip(),
                "email": email.strip(),
                "endereco": endereco.strip().replace("\n", " | "),
                "plano": plano_escolhido,
                "modalidade": modalidade_escolhida,
                "vencimento": "Dia 10 (padrão)",
            }
            erro = None
            try:
                salvar_lead(registro)
            except Exception as e:
                erro = str(e)

            st.session_state.lead_enviado = True
            st.session_state.wa_link = montar_link_whatsapp(registro)
            st.session_state.save_error = erro
            st.rerun()

else:
    # ✅ BUG #3 e #5: tela de sucesso substitui o formulário
    st.markdown(
        """
        <div class="success-box">
            <h3>✅ Pré-cadastro registrado!</h3>
            <p>Falta só 1 passo: clique no botão abaixo para falar no WhatsApp<br>e enviar a foto do documento (RG/CPF ou CNH).</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if st.session_state.get("save_error"):
        st.warning(
            "⚠️ Aviso interno: não foi possível gravar na planilha agora. "
            "Mas seu atendimento pelo WhatsApp segue normalmente."
        )

    st.link_button(
        "👉 Finalizar no WhatsApp agora",
        st.session_state.wa_link,
        **_btn_width_kwargs(),
    )

    if st.button("➕ Fazer novo cadastro", **_btn_width_kwargs()):
        st.session_state.lead_enviado = False
        st.session_state.wa_link = ""
        st.session_state.save_error = None
        st.rerun()
