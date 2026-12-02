import textwrap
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

CSS_ESTILO = textwrap.dedent(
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

        button[data-baseweb="tab"] {
            color: #CBD5E1 !important;
            font-weight: 700 !important;
        }
        button[data-baseweb="tab"][aria-selected="true"] {
            color: #FF2A42 !important;
        }
    </style>
    """
)
st.markdown(CSS_ESTILO, unsafe_allow_html=True)


def conectar_google_sheets():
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
    sheet = conectar_google_sheets()
    if not sheet.get_all_values():
        sheet.append_row(list(registro.keys()))
    sheet.append_row(list(registro.values()))


def montar_link_whatsapp(dados: dict) -> str:
    mensagem = (
        f"Olá Eduardo! Fiz o pré-cadastro pelo link do {VENDEDOR_REF} e quero finalizar a contratação:\n"
        f"- *Nome:* {dados['nome']}\n"
        f"- *Telefones:* {dados['telefones']}\n"
        f"- *CPF:* {dados['cpf']}\n"
        f"- *E-mail:* {dados['email']}\n"
        f"- *Endereço (CEP, casa, ref.):* {dados['endereco']}\n"
        f"- *Plano:* {dados['plano']}\n"
        f"- *Modalidade:* {dados['modalidade']}\n"
        f"- *Vencimento:* Dia 10 (padrão)\n"
        f"- *Prazo:* 03 a 05 dias úteis após assinatura do link do contrato\n\n"
        f"Vou enviar a foto do documento (RG/CPF ou CNH) por aqui para seguir com o cadastro."
    )
    return f"https://wa.me/{WHATSAPP_EDUARDO}?text={urllib.parse.quote(mensagem)}"


def renderizar_card_plano(plano: dict):
    classe_card = "gamer-card gamer-card-pro" if plano["destaque"] else "gamer-card"
    itens_html = "".join(
        [f'<li><span class="bullet-cyan">▸</span>{item}</li>' for item in plano["beneficios"]]
    )
    st.markdown(
        f"""
        <div class="{classe_card}">
            <div class="card-pill">{plano['badge']}</div>
            <div class="card-plan-label">{plano['tag_plano']}</div>
            <div class="card-mega">{plano['mega']} <span>MEGA</span></div>
            <div class="card-price-box">
                <span class="card-rs">R$</span>
                <span class="card-val">{plano['preco_int']}</span>
                <span class="card-cent">{plano['preco_dec']}</span>
                <span class="card-per">/mês</span>
            </div>
            <ul class="card-list">
                {itens_html}
            </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )


# --- TOPBAR ---
st.markdown(
    """
    <div class="tech-nav">
        <div class="tech-brand">
            <span class="tech-logo-main">inexa</span>
            <span class="tech-logo-sub">TELECOM • FIBER & GAMES</span>
        </div>
        <div class="tech-status">⚡ Fibra Óptica Disponível</div>
    </div>
    """,
    unsafe_allow_html=True,
)

# --- HERO ---
st.markdown(
    """
    <div class="hero-tech">
        <div class="hero-kicker">🎮 Alta Velocidade • Streaming • Canais ao Vivo</div>
        <h1>Conexão de fibra feita para jogar, assistir e trabalhar sem travar</h1>
        <p>
            Planos de 500 a 900 Mega com +20 mil títulos no App da Watch e canais ao vivo.
            Aprovado na análise de CPF tem <b>instalação gratuita</b>; para <b>negativados</b>, plano inicial de <b>100 Mbps</b> (pode aumentar) com <b>taxa de adesão maior</b>.
        </p>
        <div class="hero-chips">
            <div class="hero-chip">✅ Aprovado no CPF = Instalação Gratuita</div>
            <div class="hero-chip">🎯 Negativado: 100 Mbps+ (taxa de adesão maior)</div>
            <div class="hero-chip">📅 Vencimento dia 10 • 03 a 05 dias úteis</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# --- PLANOS ---
st.markdown(
    """
    <div class="sec-title-box">
        <h2>Planos de Fibra Óptica</h2>
        <p>Equipamentos em regime de comodato e fidelização de 12 meses no contrato</p>
    </div>
    """,
    unsafe_allow_html=True,
)

tab1, tab2 = st.tabs(["🔥 Planos Exclusivos (500 a 700 Mega)", "👑 Planos Premium (800 e 900 Mega)"])

with tab1:
    cols = st.columns(3)
    for idx, plano in enumerate(PLANOS_EXCLUSIVOS):
        with cols[idx]:
            renderizar_card_plano(plano)
    if BANNER_EXCLUSIVOS.exists():
        with st.expander("🖼️ Ver arte oficial — Planos Exclusivos"):
            st.image(str(BANNER_EXCLUSIVOS), use_container_width=True)

with tab2:
    cols_p = st.columns(2)
    for idx, plano in enumerate(PLANOS_PREMIUM):
        with cols_p[idx]:
            renderizar_card_plano(plano)
    if BANNER_PREMIUM.exists():
        with st.expander("🖼️ Ver arte oficial — Planos Premium"):
            st.image(str(BANNER_PREMIUM), use_container_width=True)

st.write("")

# --- CONDIÇÕES ---
r1, r2, r3 = st.columns(3)
with r1:
    st.markdown(
        """
        <div class="rule-box">
            <div class="rule-title">🛡️ Análise & Negativado</div>
            <p class="rule-text">
                Realizamos análise no CPF; sendo aprovado, a <b>instalação é gratuita</b>. Para <b>negativados</b>, o plano é de <b>100 Mbps</b> (pode aumentar) com <b>taxa de adesão maior</b>.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
with r2:
    st.markdown(
        """
        <div class="rule-box">
            <div class="rule-title">⚙️ Contrato & Prazo</div>
            <p class="rule-text">
                Equipamentos em <b>comodato</b> e <b>fidelização de 12 meses</b>. Vencimento padrão <b>dia 10</b> e prazo de <b>03 a 05 dias úteis</b> para instalação após assinatura do link do contrato.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
with r3:
    st.markdown(
        """
        <div class="rule-box">
            <div class="rule-title">🪪 Envio para Cadastro</div>
            <p class="rule-text">
                Preencha e-mail, telefones, CEP, nome e número da casa, ponto de referência e plano. No WhatsApp, envie a foto do documento (<b>RG/CPF ou CNH</b>).
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

# --- FORMULÁRIO ---
st.markdown('<div class="form-box">', unsafe_allow_html=True)
st.markdown("### 🚀 Pré-Cadastro Rápido")
st.caption("Registre seus dados e siga direto para o WhatsApp para enviar a foto do documento (RG/CPF ou CNH).")

with st.form("form_pre_cadastro", clear_on_submit=False):
    col_a, col_b = st.columns(2)
    with col_a:
        nome = st.text_input("Nome completo *", placeholder="Ex.: João da Silva")
        telefones = st.text_input("Telefones para contato *", placeholder="Ex.: (66) 99999-9999 / (66) 98888-8888")
        cpf = st.text_input("CPF *", placeholder="000.000.000-00")
    with col_b:
        email = st.text_input("E-mail *", placeholder="cliente@exemplo.com")
        plano_escolhido = st.selectbox("Plano que deseja contratar *", OPCOES_PLANO_FORM)
        modalidade_escolhida = st.selectbox("Modalidade de contratação *", MODALIDADES)

    endereco = st.text_area(
        "CEP, nome e número da casa e ponto de referência *",
        placeholder="Ex.: CEP 78700-000, Rua das Flores, casa/nº 120, ponto de referência: próximo ao mercado...",
        height=90,
    )

    submitted = st.form_submit_button("Registrar e abrir WhatsApp do Eduardo")

if submitted:
    if not all([nome.strip(), telefones.strip(), cpf.strip(), email.strip(), endereco.strip()]):
        st.error("Preencha todos os campos obrigatórios (*) antes de continuar.")
    else:
        registro = {
            "data_hora": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "indicacao": VENDEDOR_REF,
            "nome": nome.strip(),
            "telefones": telefones.strip(),
            "cpf": cpf.strip(),
            "email": email.strip(),
            "endereco": endereco.strip().replace("\n", " | "),
            "plano": plano_escolhido,
            "modalidade": modalidade_escolhida,
            "vencimento": "Dia 10 (padrão)",
        }
        try:
            salvar_lead(registro)
        except Exception as e:
            st.warning(f"Aviso ao gravar na planilha: {e}")

        link_wa = montar_link_whatsapp(registro)
        st.success("Pré-cadastro salvo! Clique no botão abaixo para abrir o WhatsApp e enviar a foto do documento (RG/CPF ou CNH).")
        st.link_button("👉 Finalizar no WhatsApp agora", link_wa, use_container_width=True)

st.markdown("</div>", unsafe_allow_html=True)
