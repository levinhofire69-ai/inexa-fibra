import urllib.parse
from datetime import datetime
from pathlib import Path
import gspread
import streamlit as st
from google.oauth2.service_account import Credentials

st.set_page_config(
    page_title="Inexa Telecom | Internet Fibra Óptica",
    page_icon="📡",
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
        "badge": "IDEAL PARA O DIA A DIA",
        "tag_plano": "PLANO UP",
        "mega": "500",
        "preco_int": "99",
        "preco_dec": ",00",
        "destaque": False,
        "beneficios": [
            "Universal + 24 canais ao vivo",
            "+20 mil títulos no App da Watch",
            "Wi-Fi em regime de comodato",
            "Instalação grátis (CPF aprovado)",
        ],
        "selecao": "UP — 500 Mega (Universal + 24 canais ao vivo + Watch) — R$ 99,00/mês",
    },
    {
        "badge": "MAIS ESCOLHIDO",
        "tag_plano": "PLANO PRO",
        "mega": "600",
        "preco_int": "129",
        "preco_dec": ",00",
        "destaque": True,
        "beneficios": [
            "Telecine + 26 canais ao vivo",
            "+20 mil títulos no App da Watch",
            "Wi-Fi em regime de comodato",
            "Instalação grátis (CPF aprovado)",
        ],
        "selecao": "PRO — 600 Mega (Telecine + 26 canais ao vivo + Watch) — R$ 129,00/mês",
    },
    {
        "badge": "FILMES & SÉRIES",
        "tag_plano": "PLANO ULTRA",
        "mega": "700",
        "preco_int": "159",
        "preco_dec": ",00",
        "destaque": False,
        "beneficios": [
            "HBO Max + Telecine + 26 canais",
            "+20 mil títulos no App da Watch",
            "Wi-Fi em regime de comodato",
            "Instalação grátis (CPF aprovado)",
        ],
        "selecao": "ULTRA — 700 Mega (HBO Max + Telecine + 26 canais ao vivo + Watch) — R$ 159,00/mês",
    },
]

PLANOS_PREMIUM = [
    {
        "badge": "CINEMA & ESPORTES",
        "tag_plano": "PREMIUM CINEMA",
        "mega": "800",
        "preco_int": "199",
        "preco_dec": ",00",
        "destaque": False,
        "beneficios": [
            "HBO Max + Telecine + SporTV + ESPN",
            "71 canais ao vivo + App da Watch",
            "Wi-Fi em regime de comodato",
            "Instalação grátis (CPF aprovado)",
        ],
        "selecao": "PREMIUM CINEMA — 800 Mega (HBO Max + Telecine + SporTV + ESPN + 71 canais) — R$ 199,00/mês",
    },
    {
        "badge": "EXPERIÊNCIA MÁXIMA",
        "tag_plano": "PREMIUM SPORTS",
        "mega": "900",
        "preco_int": "249",
        "preco_dec": ",00",
        "destaque": True,
        "beneficios": [
            "Telecine + SporTV + ESPN + Premiere",
            "79 canais ao vivo + App da Watch",
            "Wi-Fi em regime de comodato",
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

# --- CSS IDENTIDADE INEXA TELECOM ---
st.markdown(
    """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

        #MainMenu, footer, header {visibility: hidden;}

        html, body, [class*="css"] {
            font-family: 'Plus Jakarta Sans', sans-serif;
        }

        .stApp {
            background-color: #F6F7F9;
            color: #18181B;
        }

        .block-container {
            max-width: 1080px;
            padding-top: 1.2rem;
            padding-bottom: 3.5rem;
        }

        /* Navbar */
        .inexa-nav {
            background: #FFFFFF;
            border: 1px solid #E4E4E7;
            border-radius: 16px;
            padding: 14px 24px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 18px;
            box-shadow: 0 4px 16px rgba(0, 0, 0, 0.03);
        }
        .inexa-logo {
            display: flex;
            align-items: baseline;
            gap: 6px;
        }
        .inexa-logo-main {
            font-size: 1.65rem;
            font-weight: 800;
            color: #D91E2A;
            letter-spacing: -0.04em;
        }
        .inexa-logo-sub {
            font-size: 0.72rem;
            font-weight: 700;
            color: #52525B;
            letter-spacing: 0.14em;
            text-transform: uppercase;
        }
        .nav-pill {
            background: #FEF2F2;
            color: #D91E2A;
            border: 1px solid #FECACA;
            font-size: 0.8rem;
            font-weight: 700;
            padding: 6px 14px;
            border-radius: 999px;
        }

        /* Hero Banner */
        .hero-inexa {
            background: linear-gradient(125deg, #D91E2A 0%, #99111B 58%, #1F1F23 100%);
            border-radius: 22px;
            padding: 36px 32px;
            color: #FFFFFF;
            margin-bottom: 26px;
            box-shadow: 0 18px 36px rgba(217, 30, 42, 0.18);
            position: relative;
            overflow: hidden;
        }
        .hero-tag {
            display: inline-block;
            background: rgba(255, 255, 255, 0.16);
            backdrop-filter: blur(6px);
            color: #FFFFFF;
            font-size: 0.78rem;
            font-weight: 700;
            padding: 6px 14px;
            border-radius: 999px;
            margin-bottom: 14px;
            letter-spacing: 0.04em;
            text-transform: uppercase;
        }
        .hero-inexa h1 {
            font-size: 2.3rem;
            font-weight: 800;
            line-height: 1.15;
            margin: 0 0 12px 0;
            color: #FFFFFF;
            letter-spacing: -0.02em;
        }
        .hero-inexa p {
            font-size: 1.02rem;
            color: rgba(255, 255, 255, 0.9);
            margin: 0 0 20px 0;
            max-width: 720px;
            line-height: 1.55;
        }
        .hero-badges-row {
            display: flex;
            flex-wrap: wrap;
            gap: 10px;
        }
        .hero-mini-badge {
            background: rgba(0, 0, 0, 0.28);
            border: 1px solid rgba(255, 255, 255, 0.18);
            padding: 7px 14px;
            border-radius: 10px;
            font-size: 0.84rem;
            font-weight: 600;
            color: #FFFFFF;
        }

        /* Section Titles */
        .sec-header {
            text-align: center;
            margin: 10px 0 20px 0;
        }
        .sec-header h2 {
            font-size: 1.65rem;
            font-weight: 800;
            color: #18181B;
            margin: 0 0 4px 0;
            letter-spacing: -0.02em;
        }
        .sec-header p {
            color: #52525B;
            font-size: 0.95rem;
            margin: 0;
        }

        /* Plan Cards */
        .card-plano {
            background: #FFFFFF;
            border: 1px solid #E4E4E7;
            border-radius: 20px;
            padding: 24px 20px;
            text-align: center;
            box-shadow: 0 8px 24px rgba(0, 0, 0, 0.04);
            transition: all 0.2s ease;
            margin-bottom: 14px;
            position: relative;
        }
        .card-plano:hover {
            transform: translateY(-4px);
            box-shadow: 0 14px 30px rgba(217, 30, 42, 0.12);
            border-color: #D91E2A;
        }
        .card-plano-destaque {
            border: 2px solid #D91E2A;
            box-shadow: 0 14px 32px rgba(217, 30, 42, 0.14);
        }
        .plano-ribbon {
            display: inline-block;
            background: #F4F4F5;
            color: #3F3F46;
            font-size: 0.7rem;
            font-weight: 800;
            padding: 4px 12px;
            border-radius: 999px;
            letter-spacing: 0.05em;
            margin-bottom: 10px;
        }
        .card-plano-destaque .plano-ribbon {
            background: #D91E2A;
            color: #FFFFFF;
        }
        .plano-nome-tag {
            font-size: 0.85rem;
            font-weight: 700;
            color: #71717A;
            text-transform: uppercase;
            letter-spacing: 0.06em;
        }
        .plano-mega {
            font-size: 3.1rem;
            font-weight: 800;
            color: #18181B;
            line-height: 1.05;
            margin: 4px 0;
            letter-spacing: -0.03em;
        }
        .plano-mega span {
            font-size: 1.15rem;
            font-weight: 700;
            color: #D91E2A;
        }
        .plano-preco-box {
            background: #FAFAFA;
            border: 1px solid #F4F4F5;
            border-radius: 14px;
            padding: 10px 8px;
            margin: 14px 0 16px 0;
        }
        .plano-rs {
            font-size: 0.9rem;
            font-weight: 700;
            color: #52525B;
            vertical-align: top;
        }
        .plano-valor {
            font-size: 2.1rem;
            font-weight: 800;
            color: #D91E2A;
            line-height: 1;
        }
        .plano-centavos {
            font-size: 1rem;
            font-weight: 700;
            color: #D91E2A;
        }
        .plano-mes {
            font-size: 0.8rem;
            color: #71717A;
            font-weight: 600;
        }
        .plano-lista {
            list-style: none;
            padding: 0;
            margin: 0;
            text-align: left;
            font-size: 0.86rem;
            color: #3F3F46;
        }
        .plano-lista li {
            padding: 6px 0;
            border-bottom: 1px solid #F4F4F5;
        }
        .plano-lista li:last-child {
            border-bottom: none;
        }
        .check-red {
            color: #D91E2A;
            font-weight: 800;
            margin-right: 6px;
        }

        /* Info Grid */
        .info-card {
            background: #FFFFFF;
            border: 1px solid #E4E4E7;
            border-radius: 16px;
            padding: 18px;
            height: 100%;
            box-shadow: 0 4px 14px rgba(0, 0, 0, 0.02);
        }
        .info-card-title {
            font-size: 0.95rem;
            font-weight: 800;
            color: #18181B;
            margin-bottom: 6px;
        }
        .info-card-text {
            font-size: 0.85rem;
            color: #52525B;
            line-height: 1.5;
            margin: 0;
        }

        /* Form Wrapper */
        .form-wrapper {
            background: #FFFFFF;
            border: 1px solid #E4E4E7;
            border-top: 5px solid #D91E2A;
            border-radius: 20px;
            padding: 28px 26px;
            box-shadow: 0 12px 32px rgba(0, 0, 0, 0.05);
            margin-top: 10px;
        }

        /* Inputs & Submit Button */
        div[data-testid="stForm"] {
            border: none !important;
            padding: 0 !important;
        }
        div[data-testid="stFormSubmitButton"] > button {
            width: 100%;
            background: linear-gradient(90deg, #D91E2A 0%, #B0151F 100%);
            color: #FFFFFF;
            font-size: 1rem;
            font-weight: 700;
            border: none;
            border-radius: 12px;
            padding: 0.78rem 1.2rem;
            box-shadow: 0 8px 20px rgba(217, 30, 42, 0.25);
            transition: all 0.2s ease;
        }
        div[data-testid="stFormSubmitButton"] > button:hover {
            background: linear-gradient(90deg, #B91C1C 0%, #881018 100%);
            color: #FFFFFF;
            transform: translateY(-1px);
        }

        /* Tabs styling */
        button[data-baseweb="tab"] {
            font-weight: 700 !important;
            color: #3F3F46 !important;
        }
        button[data-baseweb="tab"][aria-selected="true"] {
            color: #D91E2A !important;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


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
    classe_card = "card-plano card-plano-destaque" if plano["destaque"] else "card-plano"
    itens_html = "".join(
        [f'<li><span class="check-red">✓</span>{item}</li>' for item in plano["beneficios"]]
    )
    st.markdown(
        f"""
        <div class="{classe_card}">
            <div class="plano-ribbon">{plano['badge']}</div>
            <div class="plano-nome-tag">{plano['tag_plano']}</div>
            <div class="plano-mega">{plano['mega']} <span>Mega</span></div>
            <div class="plano-preco-box">
                <span class="plano-rs">R$</span>
                <span class="plano-valor">{plano['preco_int']}</span>
                <span class="plano-centavos">{plano['preco_dec']}</span>
                <span class="plano-mes">/mês</span>
            </div>
            <ul class="plano-lista">
                {itens_html}
            </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )


# --- NAVBAR ---
st.markdown(
    """
    <div class="inexa-nav">
        <div class="inexa-logo">
            <span class="inexa-logo-main">inexa</span>
            <span class="inexa-logo-sub">TELECOM</span>
        </div>
        <div class="nav-pill">📡 Fibra Óptica • Atendimento Direto</div>
    </div>
    """,
    unsafe_allow_html=True,
)

# --- HERO ---
st.markdown(
    """
    <div class="hero-inexa">
        <div class="hero-tag">Internet 100% Fibra Óptica + Streaming</div>
        <h1>Ultravelocidade com mais entretenimento pelo mesmo preço</h1>
        <p>
            Escolha seu plano de 500 a 900 Mega com App da Watch incluso.
            Sendo aprovado na análise de CPF, a <b>instalação é gratuita</b>. Também temos opção para <b>negativados</b> (100 Mbps+).
        </p>
        <div class="hero-badges-row">
            <div class="hero-mini-badge">✅ Instalação Grátis (CPF aprovado)</div>
            <div class="hero-mini-badge">🔓 Negativados: 100 Mbps+ (taxa de adesão maior)</div>
            <div class="hero-mini-badge">⚡ Instalação em 03 a 05 dias úteis</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# --- VITRINE DE PLANOS ---
st.markdown(
    """
    <div class="sec-header">
        <h2>Escolha o plano ideal para sua casa</h2>
        <p>Todos os planos incluem equipamentos em regime de comodato e +20 mil títulos no App da Watch</p>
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
        with st.expander("🖼️ Ver tabela oficial — Planos Exclusivos"):
            st.image(str(BANNER_EXCLUSIVOS), use_container_width=True)

with tab2:
    cols_p = st.columns(2)
    for idx, plano in enumerate(PLANOS_PREMIUM):
        with cols_p[idx]:
            renderizar_card_plano(plano)
    if BANNER_PREMIUM.exists():
        with st.expander("🖼️ Ver tabela oficial — Planos Premium"):
            st.image(str(BANNER_PREMIUM), use_container_width=True)

st.write("")

# --- CONDIÇÕES EM GRID ---
c_info1, c_info2, c_info3 = st.columns(3)
with c_info1:
    st.markdown(
        """
        <div class="info-card">
            <div class="info-card-title">🔍 Análise de CPF ou Negativado</div>
            <p class="info-card-text">
                Realizamos análise no CPF; sendo aprovado, a <b>instalação é gratuita</b>. Para <b>negativados</b>, o plano inicial é de <b>100 Mbps</b> (pode aumentar) com <b>taxa de adesão maior</b>.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
with c_info2:
    st.markdown(
        """
        <div class="info-card">
            <div class="info-card-title">📄 Contrato, Vencimento e Prazo</div>
            <p class="info-card-text">
                Equipamentos em regime de <b>comodato</b> e fidelização de <b>12 meses</b>. Vencimento padrão <b>dia 10</b> e instalação em <b>03 a 05 dias úteis</b> após assinatura do link do contrato.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
with c_info3:
    st.markdown(
        """
        <div class="info-card">
            <div class="info-card-title">🪪 Documentação Necessária</div>
            <p class="info-card-text">
                Preencha o pré-cadastro abaixo com e-mail, telefones, CEP, nome/número da casa e referência. No WhatsApp, envie a foto do <b>RG/CPF ou CNH</b>.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

# --- FORMULÁRIO DE PRÉ-CADASTRO ---
st.markdown('<div class="form-wrapper">', unsafe_allow_html=True)
st.markdown("### 📝 Pré-Cadastro Online")
st.caption("Preencha seus dados abaixo para registrar seu pedido e ir direto para o WhatsApp de atendimento.")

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

    submitted = st.form_submit_button("Registrar pré-cadastro e finalizar no WhatsApp")

if submitted:
    if not all([nome.strip(), telefones.strip(), cpf.strip(), email.strip(), endereco.strip()]):
        st.error("Por favor, preencha todos os campos obrigatórios (*) antes de continuar.")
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
        st.success("Pré-cadastro registrado com sucesso! Clique no botão abaixo para abrir o WhatsApp e enviar a foto do documento (RG/CPF ou CNH).")
        st.link_button("👉 Abrir WhatsApp do Eduardo agora", link_wa, use_container_width=True)

st.markdown("</div>", unsafe_allow_html=True)
