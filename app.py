import urllib.parse
from datetime import datetime
from pathlib import Path
import gspread
import streamlit as st
from google.oauth2.service_account import Credentials

st.set_page_config(
    page_title="Inexa Telecom | Fibra Gamer & Entretenimento",
    page_icon="🎮",
    layout="wide",
)

# --- CONFIGURAÇÕES ---
WHATSAPP_EDUARDO = "5566992247094"
VENDEDOR_REF = "Ricardo"
NOME_PLANILHA_GOOGLE = "Leads_Inexa_Ricardo"
BANNER_EXCLUSIVOS = Path("image_950398.jpg")
BANNER_PREMIUM = Path("image_950e7d.jpg")

PLANOS_EXCLUSIVOS = [
    {
        "badge": "ESSENCIAL TECH",
        "tag_plano": "PLANO UP",
        "mega": "500",
        "preco_int": "99",
        "preco_dec": ",00",
        "destaque": False,
        "beneficios": [
            "Universal + 24 canais ao vivo",
            "+20 mil títulos no App da Watch",
            "Equipamentos em comodato (12m fidelidade)",
            "Instalação grátis (CPF aprovado)",
        ],
        "selecao": "UP — 500 Mega (Universal + 24 canais ao vivo + Watch) — R$ 99,00/mês",
    },
    {
        "badge": "MAIS ESCOLHIDO • PRO",
        "tag_plano": "PLANO PRO",
        "mega": "600",
        "preco_int": "129",
        "preco_dec": ",00",
        "destaque": True,
        "beneficios": [
            "Telecine + 26 canais ao vivo",
            "+20 mil títulos no App da Watch",
            "Equipamentos em comodato (12m fidelidade)",
            "Instalação grátis (CPF aprovado)",
        ],
        "selecao": "PRO — 600 Mega (Telecine + 26 canais ao vivo + Watch) — R$ 129,00/mês",
    },
    {
        "badge": "STREAMING & GAMES",
        "tag_plano": "PLANO ULTRA",
        "mega": "700",
        "preco_int": "159",
        "preco_dec": ",00",
        "destaque": False,
        "beneficios": [
            "HBO Max + Telecine + 26 canais",
            "+20 mil títulos no App da Watch",
            "Equipamentos em comodato (12m fidelidade)",
            "Instalação grátis (CPF aprovado)",
        ],
        "selecao": "ULTRA — 700 Mega (HBO Max + Telecine + 26 canais ao vivo + Watch) — R$ 159,00/mês",
    },
]

PLANOS_PREMIUM = [
    {
        "badge": "CINEMA & ARENA",
        "tag_plano": "PREMIUM CINEMA",
        "mega": "800",
        "preco_int": "199",
        "preco_dec": ",00",
        "destaque": False,
        "beneficios": [
            "HBO Max + Telecine + SporTV + ESPN",
            "71 canais ao vivo + App da Watch",
            "Equipamentos em comodato (12m fidelidade)",
            "Instalação grátis (CPF aprovado)",
        ],
        "selecao": "PREMIUM CINEMA — 800 Mega (HBO Max + Telecine + SporTV + ESPN + 71 canais) — R$ 199,00/mês",
    },
    {
        "badge": "ULTRA PERFORMANCE",
        "tag_plano": "PREMIUM SPORTS",
        "mega": "900",
        "preco_int": "249",
        "preco_dec": ",00",
        "destaque": True,
        "beneficios": [
            "Telecine + SporTV + ESPN + Premiere",
            "79 canais ao vivo + App da Watch",
            "Equipamentos em comodato (12m fidelidade)",
            "Instalação grátis (CPF aprovado)",
        ],
        "selecao": "PREMIUM SPORTS — 900 Mega (Telecine + SporTV + ESPN + Premiere + 79 canais) — R$ 249,00/mês",
    },
]

OPCOES_PLANO_FORM = [p["selecao"] for p in PLANOS_EXCLUSIVOS + PLANOS_PREMIUM] + [
    "NEGATIVADO — Plano 100 Mbps (pode aumentar • taxa de adesão maior)"
]

MODALIDADES = [
    "Análise de CPF (Aprovado = Instalação Gratuita)",
    "Negativado (Plano 100 Mbps, pode aumentar • Taxa de adesão maior)",
]

# --- CSS TECH + GAMER ALTO CONTRASTE ---
st.markdown(
    """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

        #MainMenu, footer, header {visibility: hidden;}

        html, body, [class*="css"] {
            font-family: 'Plus Jakarta Sans', sans-serif;
            color: #F1F5F9;
        }

        .stApp {
            background-color: #090A0F;
            background-image:
                linear-gradient(rgba(239, 35, 60, 0.045) 1px, transparent 1px),
                linear-gradient(90deg, rgba(239, 35, 60, 0.045) 1px, transparent 1px),
                radial-gradient(circle at 15% 0%, rgba(239, 35, 60, 0.22) 0%, transparent 45%),
                radial-gradient(circle at 85% 10%, rgba(56, 189, 248, 0.10) 0%, transparent 40%);
            background-size: 32px 32px, 32px 32px, 100% 100%, 100% 100%;
        }

        .block-container {
            max-width: 1080px;
            padding-top: 1.2rem;
            padding-bottom: 3.5rem;
        }

        /* Topbar Gamer/Tech */
        .tech-nav {
            background: rgba(17, 20, 30, 0.92);
            border: 1px solid rgba(255, 255, 255, 0.10);
            border-radius: 16px;
            padding: 14px 22px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 20px;
            backdrop-filter: blur(10px);
        }
        .tech-brand {
            display: flex;
            align-items: center;
            gap: 10px;
        }
        .tech-logo-main {
            font-family: 'Space Grotesk', sans-serif;
            font-size: 1.65rem;
            font-weight: 700;
            color: #FF2A42;
            letter-spacing: -0.03em;
            text-shadow: 0 0 18px rgba(255, 42, 66, 0.35);
        }
        .tech-logo-sub {
            font-size: 0.72rem;
            font-weight: 700;
            color: #CBD5E1;
            letter-spacing: 0.14em;
            text-transform: uppercase;
        }
        .tech-status {
            background: rgba(34, 197, 94, 0.14);
            border: 1px solid rgba(34, 197, 94, 0.35);
            color: #86EFAC;
            font-size: 0.78rem;
            font-weight: 700;
            padding: 6px 13px;
            border-radius: 999px;
        }

        /* Hero Gamer/Tech */
        .hero-tech {
            background: linear-gradient(135deg, rgba(153, 17, 27, 0.92) 0%, rgba(24, 27, 41, 0.96) 62%, rgba(12, 14, 22, 0.98) 100%);
            border: 1px solid rgba(255, 42, 66, 0.38);
            border-radius: 22px;
            padding: 34px 30px;
            margin-bottom: 26px;
            box-shadow: 0 20px 45px rgba(0, 0, 0, 0.55);
        }
        .hero-kicker {
            display: inline-block;
            background: rgba(255, 42, 66, 0.22);
            border: 1px solid rgba(255, 42, 66, 0.5);
            color: #FCA5A5;
            font-size: 0.76rem;
            font-weight: 800;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            padding: 5px 13px;
            border-radius: 999px;
            margin-bottom: 12px;
        }
        .hero-tech h1 {
            font-family: 'Space Grotesk', sans-serif;
            font-size: 2.25rem;
            font-weight: 700;
            line-height: 1.14;
            color: #FFFFFF;
            margin: 0 0 12px 0;
        }
        .hero-tech p {
            font-size: 1rem;
            color: #E2E8F0;
            line-height: 1.6;
            margin: 0 0 20px 0;
            max-width: 760px;
        }
        .hero-chips {
            display: flex;
            flex-wrap: wrap;
            gap: 10px;
        }
        .hero-chip {
            background: rgba(10, 12, 18, 0.75);
            border: 1px solid rgba(255, 255, 255, 0.14);
            color: #F8FAFC;
            font-size: 0.84rem;
            font-weight: 600;
            padding: 8px 14px;
            border-radius: 10px;
        }

        /* Section Header */
        .sec-title-box {
            margin: 8px 0 18px 0;
        }
        .sec-title-box h2 {
            font-family: 'Space Grotesk', sans-serif;
            font-size: 1.6rem;
            font-weight: 700;
            color: #FFFFFF;
            margin: 0 0 4px 0;
        }
        .sec-title-box p {
            color: #94A3B8;
            font-size: 0.94rem;
            margin: 0;
        }

        /* Plan Cards */
        .gamer-card {
            background: #121520;
            border: 1px solid rgba(255, 255, 255, 0.10);
            border-radius: 20px;
            padding: 22px 18px;
            text-align: center;
            margin-bottom: 14px;
            box-shadow: 0 12px 28px rgba(0, 0, 0, 0.45);
            transition: transform 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease;
        }
        .gamer-card:hover {
            transform: translateY(-4px);
            border-color: rgba(255, 42, 66, 0.65);
            box-shadow: 0 16px 34px rgba(255, 42, 66, 0.18);
        }
        .gamer-card-pro {
            background: linear-gradient(180deg, #1A1423 0%, #121520 100%);
            border: 1.5px solid #FF2A42;
            box-shadow: 0 14px 36px rgba(255, 42, 66, 0.22);
        }
        .card-pill {
            display: inline-block;
            background: rgba(255, 255, 255, 0.08);
            color: #E2E8F0;
            font-size: 0.69rem;
            font-weight: 800;
            letter-spacing: 0.06em;
            padding: 4px 11px;
            border-radius: 999px;
            margin-bottom: 10px;
        }
        .gamer-card-pro .card-pill {
            background: #FF2A42;
            color: #FFFFFF;
        }
        .card-plan-label {
            font-size: 0.82rem;
            font-weight: 700;
            color: #94A3B8;
            text-transform: uppercase;
            letter-spacing: 0.08em;
        }
        .card-mega {
            font-family: 'Space Grotesk', sans-serif;
            font-size: 2.95rem;
            font-weight: 700;
            color: #FFFFFF;
            line-height: 1.05;
            margin: 6px 0;
        }
        .card-mega span {
            font-size: 1.05rem;
            color: #38BDF8;
            font-weight: 700;
        }
        .card-price-box {
            background: rgba(255, 255, 255, 0.04);
            border: 1px solid rgba(255, 255, 255, 0.08);
            border-radius: 14px;
            padding: 10px 8px;
            margin: 12px 0 14px 0;
        }
        .card-rs {
            font-size: 0.85rem;
            color: #CBD5E1;
            font-weight: 700;
            vertical-align: top;
        }
        .card-val {
            font-family: 'Space Grotesk', sans-serif;
            font-size: 2.05rem;
            font-weight: 700;
            color: #FF2A42;
            line-height: 1;
        }
        .card-cent {
            font-size: 0.95rem;
            font-weight: 700;
            color: #FF2A42;
        }
        .card-per {
            font-size: 0.8rem;
            color: #94A3B8;
            font-weight: 600;
        }
        .card-list {
            list-style: none;
            padding: 0;
            margin: 0;
            text-align: left;
            font-size: 0.85rem;
            color: #E2E8F0;
        }
        .card-list li {
            padding: 6px 0;
            border-bottom: 1px solid rgba(255, 255, 255, 0.06);
        }
        .card-list li:last-child {
            border-bottom: none;
        }
        .bullet-cyan {
            color: #38BDF8;
            font-weight: 800;
            margin-right: 6px;
        }

        /* Rules Cards */
        .rule-box {
            background: #121520;
            border: 1px solid rgba(255, 255, 255, 0.10);
            border-top: 3px solid #FF2A42;
            border-radius: 16px;
            padding: 18px;
            height: 100%;
        }
        .rule-title {
            font-family: 'Space Grotesk', sans-serif;
            font-size: 1rem;
            font-weight: 700;
            color: #FFFFFF;
            margin-bottom: 8px;
        }
        .rule-text {
            font-size: 0.86rem;
            color: #CBD5E1;
            line-height: 1.55;
            margin: 0;
        }

        /* Form Container & High-Contrast Inputs */
        .form-box {
            background: #121520;
            border: 1px solid rgba(255, 255, 255, 0.12);
            border-top: 4px solid #FF2A42;
            border-radius: 20px;
            padding: 26px 24px;
            margin-top: 12px;
            box-shadow: 0 16px 38px rgba(0, 0, 0, 0.5);
        }
        .form-box h3 {
            font-family: 'Space Grotesk', sans-serif;
            color: #FFFFFF !important;
            margin-bottom: 4px;
        }
        .form-box label,
        .form-box .stMarkdown p,
        div[data-testid="stWidgetLabel"] p {
            color: #F1F5F9 !important;
            font-weight: 600 !important;
            font-size: 0.9rem !important;
        }
        .stTextInput input,
        .stTextArea textarea,
        div[data-baseweb="select"] > div {
            background-color: #1B2030 !important;
            color: #FFFFFF !important;
            border: 1px solid rgba(255, 255, 255, 0.18) !important;
            border-radius: 10px !important;
        }
        .stTextInput input::placeholder,
        .stTextArea textarea::placeholder {
            color: #94A3B8 !important;
            opacity: 1 !important;
        }
        div[data-testid="stForm"] {
            border: none !important;
            padding: 0 !important;
        }
        div[data-testid="stFormSubmitButton"] > button {
            width: 100%;
            background: linear-gradient(90deg, #FF2A42 0%, #B91C1C 100%);
            color: #FFFFFF !important;
            font-size: 1rem;
            font-weight: 700;
            border: none;
            border-radius: 12px;
            padding: 0.78rem 1.2rem;
            box-shadow: 0 8px 24px rgba(255, 42, 66, 0.35);
        }
        div[data-testid="stFormSubmitButton"] > button:hover {
            background: linear-gradient(90deg, #FF4157 0%, #DC2626 100%);
            color: #FFFFFF !important;
        }

        /* Tabs */
        button[data-baseweb="tab"] {
            color: #CBD5E1 !important;
            font-weight: 700 !important;
        }
        button[data-baseweb="tab"][aria-selected="true"] {
            color:
