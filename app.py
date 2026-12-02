import urllib.parse
from datetime import datetime
from pathlib import Path
import gspread
import streamlit as st
from google.oauth2.service_account import Credentials

st.set_page_config(
    page_title="Inexa Telecom — Fibra Óptica",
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
        "nome": "UP — 500 Mega",
        "preco": "R$ 99,00",
        "destaque": "Universal + 24 canais ao vivo",
        "extra": "+20 mil títulos no App da Watch",
        "selecao": "UP — 500 Mega (Universal + 24 canais ao vivo + Watch) — R$ 99,00/mês",
    },
    {
        "nome": "PRO — 600 Mega",
        "preco": "R$ 129,00",
        "destaque": "Telecine + 26 canais ao vivo",
        "extra": "+20 mil títulos no App da Watch",
        "selecao": "PRO — 600 Mega (Telecine + 26 canais ao vivo + Watch) — R$ 129,00/mês",
    },
    {
        "nome": "ULTRA — 700 Mega",
        "preco": "R$ 159,00",
        "destaque": "HBO Max + Telecine + 26 canais",
        "extra": "+20 mil títulos no App da Watch",
        "selecao": "ULTRA — 700 Mega (HBO Max + Telecine + 26 canais ao vivo + Watch) — R$ 159,00/mês",
    },
]

PLANOS_PREMIUM = [
    {
        "nome": "PREMIUM CINEMA — 800 Mega",
        "preco": "R$ 199,00",
        "destaque": "HBO Max + Telecine + SporTV + ESPN",
        "extra": "71 canais ao vivo + App da Watch",
        "selecao": "PREMIUM CINEMA — 800 Mega (HBO Max + Telecine + SporTV + ESPN + 71 canais) — R$ 199,00/mês",
    },
    {
        "nome": "PREMIUM SPORTS — 900 Mega",
        "preco": "R$ 249,00",
        "destaque": "Telecine + SporTV + ESPN + Premiere",
        "extra": "79 canais ao vivo + App da Watch",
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

# --- ESTILO VISUAL (CSS) ---
st.markdown(
    """
    <style>
        #MainMenu, footer, header {visibility: hidden;}
        .stApp {
            background: radial-gradient(circle at top, #2b0606 0%, #111113 55%, #0b0b0c 100%);
            color: #f5f5f5;
        }
        .block-container {
            max-width: 980px;
            padding-top: 1.8rem;
            padding-bottom: 3rem;
        }
        .hero-box {
            background: linear-gradient(135deg, #9e1111 0%, #5c0606 65%, #240404 100%);
            border: 1px solid rgba(255, 255, 255, 0.14);
            border-radius: 18px;
            padding: 28px 26px;
            margin-bottom: 22px;
            box-shadow: 0 14px 34px rgba(0, 0, 0, 0.45);
        }
        .hero-badge {
            display: inline-block;
            background: rgba(255, 255, 255, 0.14);
            color: #ffffff;
            font-size: 0.78rem;
            font-weight: 700;
            letter-spacing: 0.06em;
            text-transform: uppercase;
            padding: 5px 12px;
            border-radius: 999px;
            margin-bottom: 10px;
        }
        .hero-title {
            font-size: 2.1rem;
            font-weight: 800;
            line-height: 1.15;
            color: #ffffff;
            margin: 0 0 8px 0;
        }
        .hero-sub {
            font-size: 1rem;
            color: #f3e6e6;
            margin: 0;
        }
        .plan-card {
            background: #18181c;
            border: 1px solid #2c2c34;
            border-top: 4px solid #e11d2a;
            border-radius: 14px;
            padding: 18px 16px;
            margin-bottom: 12px;
            transition: transform 0.15s ease, border-color 0.15s ease;
        }
        .plan-card:hover {
            transform: translateY(-2px);
            border-color: #ef4444;
        }
        .plan-name {
            font-size: 0.92rem;
            font-weight: 700;
            color: #fca5a5;
            text-transform: uppercase;
            letter-spacing: 0.03em;
        }
        .plan-price {
            font-size: 1.75rem;
            font-weight: 800;
            color: #ffffff;
            margin: 6px 0;
        }
        .plan-price span {
            font-size: 0.85rem;
            font-weight: 500;
            color: #b8b8c2;
        }
        .plan-desc {
            font-size: 0.88rem;
            color: #e4e4e7;
            margin-bottom: 4px;
        }
        .plan-extra {
            font-size: 0.78rem;
            color: #a1a1aa;
        }
        .rules-card {
            background: #16161a;
            border: 1px solid #2a2a32;
            border-left: 4px solid #ef4444;
            border-radius: 12px;
            padding: 18px 20px;
            margin: 18px 0 24px 0;
        }
        .rules-title {
            font-size: 1.05rem;
            font-weight: 700;
            color: #ffffff;
            margin-bottom: 10px;
        }
        .form-card {
            background: #16161a;
            border: 1px solid #2b2b33;
            border-radius: 16px;
            padding: 24px;
        }
        div[data-testid="stFormSubmitButton"] > button {
            width: 100%;
            background: linear-gradient(90deg, #dc2626 0%, #991b1b 100%);
            color: #ffffff;
            font-weight: 700;
            border: none;
            border-radius: 10px;
            padding: 0.65rem 1rem;
        }
        div[data-testid="stFormSubmitButton"] > button:hover {
            background: linear-gradient(90deg, #ef4444 0%, #b91c1c 100%);
            color: #ffffff;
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


# --- CABEÇALHO ---
st.markdown(
    """
    <div class="hero-box">
        <div class="hero-badge">Inexa Telecom • Fibra Óptica</div>
        <h1 class="hero-title">Mais entretenimento pelo mesmo preço</h1>
        <p class="hero-sub">
            Instalação gratuita mediante análise de CPF • Também atendemos negativados (100 Mbps+, taxa de adesão maior)
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# --- PLANOS ---
tab1, tab2 = st.tabs(["🔥 Planos Exclusivos (500 a 700 Mega)", "👑 Planos Premium (800 e 900 Mega)"])

with tab1:
    cols = st.columns(3)
    for idx, plano in enumerate(PLANOS_EXCLUSIVOS):
        with cols[idx]:
            st.markdown(
                f"""
                <div class="plan-card">
                    <div class="plan-name">{plano['nome']}</div>
                    <div class="plan-price">{plano['preco']} <span>/mês</span></div>
                    <div class="plan-desc">{plano['destaque']}</div>
                    <div class="plan-extra">{plano['extra']}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
    if BANNER_EXCLUSIVOS.exists():
        with st.expander("Ver panfleto ilustrativo — Planos Exclusivos"):
            st.image(str(BANNER_EXCLUSIVOS), use_container_width=True)

with tab2:
    cols_p = st.columns(2)
    for idx, plano in enumerate(PLANOS_PREMIUM):
        with cols_p[idx]:
            st.markdown(
                f"""
                <div class="plan-card">
                    <div class="plan-name">{plano['nome']}</div>
                    <div class="plan-price">{plano['preco']} <span>/mês</span></div>
                    <div class="plan-desc">{plano['destaque']}</div>
                    <div class="plan-extra">{plano['extra']}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
    if BANNER_PREMIUM.exists():
        with st.expander("Ver panfleto ilustrativo — Planos Premium"):
            st.image(str(BANNER_PREMIUM), use_container_width=True)

# --- REGRAS ---
st.markdown(
    """
    <div class="rules-card">
        <div class="rules-title">📋 Como funciona a contratação</div>
        <ul style="margin-bottom:0; padding-left:18px; line-height:1.65;">
            <li><b>Análise de CPF:</b> Realizamos análise no CPF; sendo aprovado, a <b>instalação é gratuita</b>.</li>
            <li><b>Negativado:</b> Plano inicial de <b>100 Mbps</b> (podendo aumentar), com <b>taxa de adesão maior</b> (consulte detalhes no atendimento).</li>
            <li><b>Equipamentos e fidelidade:</b> Equipamentos em regime de <b>comodato</b> e <b>fidelização de 12 meses</b> no contrato.</li>
            <li><b>Vencimento e instalação:</b> Vencimento padrão <b>dia 10</b>; prazo de <b>03 a 05 dias úteis</b> para instalação após assinatura do link do contrato.</li>
            <li><b>Documentos para cadastro:</b> Foto do documento (<b>RG/CPF ou CNH</b>) enviada no WhatsApp, e-mail, telefones para contato, CEP, nome e número da casa, ponto de referência e plano desejado.</li>
        </ul>
    </div>
    """,
    unsafe_allow_html=True,
)

# --- FORMULÁRIO ---
st.markdown('<div class="form-card">', unsafe_allow_html=True)
st.markdown("### 📝 Pré-cadastro rápido")
st.caption("Seus dados ficam registrados e você abre o WhatsApp do atendimento para enviar a foto do documento (RG/CPF ou CNH).")

with st.form("form_pre_cadastro", clear_on_submit=False):
    c_esq, c_dir = st.columns(2)
    with c_esq:
        nome = st.text_input("Nome completo *", placeholder="Ex.: João da Silva")
        telefones = st.text_input("Telefones para contato *", placeholder="Ex.: (66) 99999-9999 / (66) 98888-8888")
        cpf = st.text_input("CPF *", placeholder="000.000.000-00")
    with c_dir:
        email = st.text_input("E-mail *", placeholder="cliente@exemplo.com")
        plano_escolhido = st.selectbox("Plano que deseja contratar *", OPCOES_PLANO_FORM)
        modalidade_escolhida = st.selectbox("Condição de contratação *", MODALIDADES)

    endereco = st.text_area(
        "CEP, nome e número da casa e ponto de referência *",
        placeholder="Ex.: CEP 78700-000, Rua das Flores, casa/nº 120, ponto de referência: próximo ao mercado...",
        height=85,
    )

    submitted = st.form_submit_button("Registrar pré-cadastro e abrir WhatsApp")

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
        st.success("Pré-cadastro salvo! Agora clique no botão abaixo para falar com o Eduardo e enviar a foto do documento (RG/CPF ou CNH).")
        st.link_button("👉 Finalizar no WhatsApp agora", link_wa, use_container_width=True)

st.markdown("</div>", unsafe_allow_html=True)
