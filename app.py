import textwrap
import urllib.parse
from datetime import datetime
from pathlib import Path
import gspread
import streamlit as st
from google.oauth2.service_account import Credentials

st.set_page_config(
    page_title="Inexa Telecom | Fibra Óptica",
    page_icon="📡",
    layout="wide",
)

# --- CONFIGURAÇÕES ---
WHATSAPP_EDUARDO = "5566992247094"
VENDEDOR_REF = "Ricardo"
NOME_PLANILHA_GOOGLE = "Leads_Inexa_Ricardo"
BANNER_EXCLUSIVOS = Path("image_950398.jpg")
BANNER_PREMIUM = Path("image_950e7d.jpg")

PLANOS_LINHA_1 = [
    {
        "mega": "500",
        "streamings": "WATCH + UNIVERSAL",
        "itens": [
            "+ 24 canais ao vivo",
            "+ Roteador em comodato",
            "+ Instalação gratuita (CPF aprovado)",
        ],
        "valor": "99",
        "centavos": ",00",
        "selecao": "500 MEGA (WATCH + UNIVERSAL + 24 canais) — R$ 99,00/mês",
    },
    {
        "mega": "600",
        "streamings": "WATCH + TELECINE",
        "itens": [
            "+ 26 canais ao vivo",
            "+ Roteador em comodato",
            "+ Instalação gratuita (CPF aprovado)",
        ],
        "valor": "129",
        "centavos": ",00",
        "selecao": "600 MEGA (WATCH + TELECINE + 26 canais) — R$ 129,00/mês",
    },
    {
        "mega": "700",
        "streamings": "WATCH + TELECINE + HBO MAX",
        "itens": [
            "+ 26 canais ao vivo",
            "+ Roteador em comodato",
            "+ Instalação gratuita (CPF aprovado)",
        ],
        "valor": "159",
        "centavos": ",00",
        "selecao": "700 MEGA (WATCH + TELECINE + HBO MAX + 26 canais) — R$ 159,00/mês",
    },
]

PLANOS_LINHA_2 = [
    {
        "mega": "800",
        "streamings": "WATCH + SPORTV + ESPN + HBO MAX + TELECINE",
        "itens": [
            "+ 71 canais ao vivo",
            "+ Roteador em comodato",
            "+ Instalação gratuita (CPF aprovado)",
        ],
        "valor": "199",
        "centavos": ",00",
        "selecao": "800 MEGA (WATCH + SPORTV + ESPN + HBO MAX + TELECINE + 71 canais) — R$ 199,00/mês",
    },
    {
        "mega": "900",
        "streamings": "WATCH + TELECINE + ESPN + SPORTV + PREMIERE",
        "itens": [
            "+ 76 canais ao vivo",
            "+ Roteador em comodato",
            "+ Instalação gratuita (CPF aprovado)",
        ],
        "valor": "249",
        "centavos": ",00",
        "selecao": "900 MEGA (WATCH + TELECINE + ESPN + SPORTV + PREMIERE + 76 canais) — R$ 249,00/mês",
    },
]

OPCOES_PLANOS_FORM = [p["selecao"] for p in PLANOS_LINHA_1 + PLANOS_LINHA_2] + [
    "NEGATIVADO — Plano 100 Mbps (pode aumentar • taxa de adesão maior)"
]

MODALIDADES = [
    "Análise de CPF (Aprovado = Instalação Gratuita)",
    "Negativado (Plano 100 Mbps, pode aumentar • Taxa de adesão maior)",
]

CSS_OFICIAL = textwrap.dedent(
    """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@500;600;700;800;900&display=swap');

        #MainMenu, footer, header {visibility: hidden;}

        html, body, [class*="css"] {
            font-family: 'Montserrat', sans-serif;
            color: #1F2937;
        }

        .stApp {
            background-color: #F6F6F7;
        }

        .block-container {
            max-width: 1140px;
            padding-top: 0.6rem;
            padding-bottom: 3rem;
        }

        /* Faixa superior vermelha */
        .top-red-bar {
            background: #D61C24;
            color: #FFFFFF;
            font-size: 0.78rem;
            font-weight: 600;
            padding: 8px 18px;
            border-radius: 10px 10px 0 0;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }

        /* Barra branca principal */
        .white-header {
            background: #FFFFFF;
            padding: 14px 24px;
            border-radius: 0 0 12px 12px;
            box-shadow: 0 4px 16px rgba(0,0,0,0.06);
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 18px;
        }
        .brand-wrap {
            display: flex;
            flex-direction: column;
            line-height: 1;
        }
        .brand-inexa {
            font-size: 2rem;
            font-weight: 900;
            color: #D61C24;
            letter-spacing: -0.04em;
        }
        .brand-telecom {
            font-size: 0.65rem;
            font-weight: 800;
            color: #1F2937;
            letter-spacing: 0.24em;
            margin-top: 2px;
        }
        .header-links {
            display: flex;
            gap: 18px;
            font-size: 0.84rem;
            font-weight: 600;
            color: #4B5563;
        }
        .header-ref-badge {
            background: #FEF2F2;
            color: #D61C24;
            border: 1px solid #FECACA;
            padding: 6px 12px;
            border-radius: 999px;
            font-size: 0.78rem;
            font-weight: 700;
        }

        /* Hero Vermelho estilo Site Inexa */
        .inexa-hero {
            background: radial-gradient(circle at 75% 35%, #F02830 0%, #C8141C 52%, #990B12 100%);
            border-radius: 18px;
            padding: 38px 34px;
            color: #FFFFFF;
            margin-bottom: 34px;
            box-shadow: 0 14px 32px rgba(214, 28, 36, 0.22);
        }
        .hero-kicker {
            font-size: 0.85rem;
            font-weight: 700;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            color: #FFE4E6;
            margin-bottom: 6px;
        }
        .hero-main-title {
            font-size: 2.6rem;
            font-weight: 900;
            line-height: 1.08;
            color: #FFFFFF;
            margin: 0 0 18px 0;
        }
        .hero-sub-label {
            font-size: 0.82rem;
            font-weight: 700;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            color: #FECDD3;
            margin-bottom: 6px;
        }
        .hero-price-row {
            display: flex;
            align-items: baseline;
            gap: 14px;
            flex-wrap: wrap;
            margin-bottom: 18px;
        }
        .hero-mega-pill {
            background: #1F2937;
            color: #FFFFFF;
            font-size: 1.25rem;
            font-weight: 800;
            padding: 8px 16px;
            border-radius: 10px;
        }
        .hero-rs {
            font-size: 1.1rem;
            font-weight: 700;
            color: #FFE4E6;
        }
        .hero-val {
            font-size: 3rem;
            font-weight: 900;
            color: #FFFFFF;
            line-height: 1;
        }
        .hero-mes {
            font-size: 0.95rem;
            font-weight: 600;
            color: #FFE4E6;
        }
        .hero-info-strip {
            background: rgba(17, 24, 39, 0.34);
            border: 1px solid rgba(255, 255, 255, 0.22);
            border-radius: 12px;
            padding: 12px 16px;
            font-size: 0.88rem;
            color: #FFFFFF;
            line-height: 1.5;
        }

        /* Título da seção de planos */
        .plans-heading {
            text-align: center;
            margin-bottom: 26px;
        }
        .plans-mini-tag {
            color: #D61C24;
            font-size: 0.82rem;
            font-weight: 700;
            margin-bottom: 6px;
        }
        .plans-heading h2 {
            font-size: 2.15rem;
            font-weight: 800;
            color: #111827;
            margin: 0 0 6px 0;
        }
        .plans-heading h2 span {
            color: #D61C24;
        }
        .plans-heading p {
            color: #6B7280;
            font-size: 0.92rem;
            margin: 0;
        }

        /* Card branco de plano igual ao site */
        .site-plan-card {
            background: #FFFFFF;
            border: 1px solid #ECECEF;
            border-radius: 18px;
            padding: 26px 20px 22px 20px;
            text-align: center;
            box-shadow: 0 8px 24px rgba(15, 23, 42, 0.05);
            margin-bottom: 18px;
            transition: transform 0.2s ease, box-shadow 0.2s ease;
        }
        .site-plan-card:hover {
            transform: translateY(-4px);
            box-shadow: 0 14px 30px rgba(214, 28, 36, 0.12);
        }
        .card-mega-title {
            font-size: 1.7rem;
            font-weight: 900;
            color: #111827;
            margin-bottom: 10px;
        }
        .card-mega-title span {
            color: #D61C24;
            font-weight: 800;
            font-size: 1.15rem;
        }
        .card-streaming-line {
            font-size: 0.84rem;
            font-weight: 800;
            color: #111827;
            letter-spacing: 0.02em;
            min-height: 40px;
            display: flex;
            align-items: center;
            justify-content: center;
            margin-bottom: 10px;
        }
        .card-perks {
            list-style: none;
            padding: 0;
            margin: 0 0 16px 0;
            font-size: 0.8rem;
            color: #4B5563;
            line-height: 1.65;
        }
        .card-perks b {
            color: #D61C24;
        }
        .card-apartir {
            font-size: 0.78rem;
            color: #6B7280;
            text-align: left;
            padding-left: 10px;
        }
        .card-price-big {
            margin: 4px 0 6px 0;
            color: #111827;
        }
        .card-price-rs {
            font-size: 0.85rem;
            font-weight: 700;
            color: #374151;
        }
        .card-price-num {
            font-size: 2.35rem;
            font-weight: 900;
            color: #111827;
            letter-spacing: -0.03em;
        }
        .card-price-cents {
            font-size: 0.95rem;
            font-weight: 700;
            color: #374151;
        }
        .card-consultor {
            font-size: 0.76rem;
            color: #6B7280;
            margin-bottom: 14px;
        }
        .card-btn-visual {
            background: #D61C24;
            color: #FFFFFF;
            font-weight: 700;
            font-size: 0.88rem;
            padding: 10px 16px;
            border-radius: 999px;
            display: block;
        }

        /* Caixa de regras e cadastro */
        .info-panel {
            background: #FFFFFF;
            border: 1px solid #E5E7EB;
            border-radius: 16px;
            padding: 20px 22px;
            margin-bottom: 20px;
            box-shadow: 0 6px 18px rgba(15, 23, 42, 0.04);
        }
        .info-panel h3 {
            font-size: 1.15rem;
            font-weight: 800;
            color: #111827;
            margin: 0 0 10px 0;
        }
        .info-panel p, .info-panel li {
            font-size: 0.88rem;
            color: #374151;
            line-height: 1.6;
        }

        div[data-testid="stForm"] {
            background: #FFFFFF !important;
            border: 1px solid #E5E7EB !important;
            border-top: 4px solid #D61C24 !important;
            border-radius: 18px !important;
            padding: 24px !important;
            box-shadow: 0 10px 26px rgba(15, 23, 42, 0.05) !important;
        }
        div[data-testid="stFormSubmitButton"] > button {
            width: 100%;
            background: #D61C24;
            color: #FFFFFF !important;
            font-weight: 700;
            font-size: 0.98rem;
            border: none;
            border-radius: 999px;
            padding: 0.75rem 1.4rem;
        }
        div[data-testid="stFormSubmitButton"] > button:hover {
            background: #B0141B;
            color: #FFFFFF !important;
        }
    </style>
    """
)
st.markdown(CSS_OFICIAL, unsafe_allow_html=True)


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
        f"Olá Eduardo! Cliente indicado por *{VENDEDOR_REF}* via pré-cadastro online:\n"
        f"- *Indicado por:* {VENDEDOR_REF}\n"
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


def render_card(p: dict):
    perks_html = "".join([f"<li>{item}</li>" for item in p["itens"]])
    st.markdown(
        f"""
        <div class="site-plan-card">
            <div class="card-mega-title">📡 {p['mega']} <span>MEGA</span></div>
            <div class="card-streaming-line">{p['streamings']}</div>
            <ul class="card-perks">{perks_html}</ul>
            <div class="card-apartir">A partir de</div>
            <div class="card-price-big">
                <span class="card-price-rs">R$</span>
                <span class="card-price-num">{p['valor']}</span>
                <span class="card-price-cents">{p['centavos']}/mês</span>
            </div>
            <div class="card-consultor">Indicação: {VENDEDOR_REF} • Atendimento WhatsApp</div>
            <div class="card-btn-visual">Contratar 👇</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# --- TOPO ESTILO SITE INEXA ---
st.markdown(
    f"""
    <div class="top-red-bar">
        <span>📍 Mato Grosso • Fibra Óptica</span>
        <span>Atendimento indicado por {VENDEDOR_REF}</span>
    </div>
    <div class="white-header">
        <div class="brand-wrap">
            <span class="brand-inexa">inexa</span>
            <span class="brand-telecom">TELECOM</span>
        </div>
        <div class="header-links">
            <span>Planos</span>
            <span>Regras</span>
            <span>Pré-Cadastro</span>
        </div>
        <div class="header-ref-badge">Indicação: {VENDEDOR_REF}</div>
    </div>
    """,
    unsafe_allow_html=True,
)

# --- HERO VERMELHO ---
st.markdown(
    f"""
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
            ✅ <b>Análise de CPF:</b> sendo aprovado, a <b>instalação é gratuita</b> &nbsp;|&nbsp;
            🔓 <b>Negativados:</b> plano inicial de <b>100 Mbps</b> (pode aumentar) com <b>taxa de adesão maior</b> &nbsp;|&nbsp;
            📅 Vencimento padrão <b>dia 10</b> • <b>03 a 05 dias úteis</b> após assinatura do link do contrato.
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# --- SEÇÃO DE PLANOS ---
st.markdown(
    """
    <div class="plans-heading">
        <div class="plans-mini-tag">📡 Planos</div>
        <h2>Nós temos o <span>plano perfeito</span> para você!</h2>
        <p>Oferecemos soluções de fibra óptica e entretenimento para atender às suas necessidades.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

c1, c2, c3 = st.columns(3)
with c1:
    render_card(PLANOS_LINHA_1[0])
with c2:
    render_card(PLANOS_LINHA_1[1])
with c3:
    render_card(PLANOS_LINHA_1[2])

_, p_col1, p_col2, _ = st.columns([0.15, 1.35, 1.35, 0.15])
with p_col1:
    render_card(PLANOS_LINHA_2[0])
with p_col2:
    render_card(PLANOS_LINHA_2[1])

if BANNER_EXCLUSIVOS.exists() or BANNER_PREMIUM.exists():
    with st.expander("🖼️ Ver artes promocionais"):
        if BANNER_EXCLUSIVOS.exists():
            st.image(str(BANNER_EXCLUSIVOS), use_container_width=True)
        if BANNER_PREMIUM.exists():
            st.image(str(BANNER_PREMIUM), use_container_width=True)

# --- CONDIÇÕES E CADASTRO ---
st.markdown(
    f"""
    <div class="info-panel">
        <h3>📋 Condições para contratação (Indicação: {VENDEDOR_REF})</h3>
        <ul style="margin-bottom:0; padding-left:18px;">
            <li><b>Análise de CPF:</b> Realizamos análise no CPF; sendo aprovado, a <b>instalação é gratuita</b>.</li>
            <li><b>Negativados:</b> Plano inicial de <b>100 Mbps</b> (pode aumentar) com <b>taxa de adesão maior</b> (consulte detalhes no atendimento).</li>
            <li><b>Equipamentos e fidelidade:</b> Equipamentos em regime de <b>comodato</b> e <b>fidelização de 12 meses</b> no contrato.</li>
            <li><b>Vencimento e prazo:</b> Vencimento padrão <b>dia 10</b>; prazo de <b>03 a 05 dias úteis</b> para instalação após assinatura do link do contrato.</li>
            <li><b>Cadastro:</b> Preencha abaixo e, no WhatsApp com o Eduardo, envie a foto do documento (<b>RG/CPF ou CNH</b>).</li>
        </ul>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(f"### 📝 Pré-Cadastro — Indicação: {VENDEDOR_REF}")
st.caption("Ao enviar, seu cadastro fica salvo e você abre o WhatsApp do Eduardo já identificado com a indicação do Ricardo.")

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
        placeholder="Ex.: CEP 78700-000, Rua das Flores, casa/nº 120, ponto de referência: próximo ao mercado...",
        height=88,
    )

    submitted = st.form_submit_button("Registrar e ir para o WhatsApp (Indicação Ricardo)")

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
        try:
            salvar_lead(registro)
        except Exception as e:
            st.warning(f"Aviso ao gravar na planilha: {e}")

        link_wa = montar_link_whatsapp(registro)
        st.success(f"Pré-cadastro salvo com indicação de {VENDEDOR_REF}! Clique no botão abaixo para falar com o Eduardo e enviar a foto do documento (RG/CPF ou CNH).")
        st.link_button("👉 Finalizar no WhatsApp do Eduardo agora", link_wa, use_container_width=True)
