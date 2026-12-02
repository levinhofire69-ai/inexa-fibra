import urllib.parse
from datetime import datetime
from pathlib import Path
import gspread
import streamlit as st
from google.oauth2.service_account import Credentials

st.set_page_config(
    page_title="Inexa Telecom — Pré-Cadastro",
    page_icon="📡",
    layout="centered",
)

# --- CONFIGURAÇÕES ---
WHATSAPP_EDUARDO = "5566992247094"
VENDEDOR_REF = "Ricardo"
NOME_PLANILHA_GOOGLE = "Leads_Inexa_Ricardo"
BANNER_EXCLUSIVOS = Path("image_950398.jpg")
BANNER_PREMIUM = Path("image_950e7d.jpg")

PLANOS = {
    "UP — 500 Mega (Universal + 24 canais ao vivo + Watch)": "R$ 99,00/mês",
    "PRO — 600 Mega (Telecine + 26 canais ao vivo + Watch)": "R$ 129,00/mês",
    "ULTRA — 700 Mega (HBO Max + Telecine + 26 canais ao vivo + Watch)": "R$ 159,00/mês",
    "PREMIUM CINEMA — 800 Mega (HBO Max + Telecine + SporTV + ESPN + 71 canais)": "R$ 199,00/mês",
    "PREMIUM SPORTS — 900 Mega (Telecine + SporTV + ESPN + Premiere + 79 canais)": "R$ 249,00/mês",
}

MODALIDADES = [
    "Com análise de CPF (Aprovado = Instalação Gratuita)",
    "Negativado / Sem consulta de CPF (Taxa de adesão de R$ 100,00)",
]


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
        f"- *Telefone:* {dados['telefone']}\n"
        f"- *CPF:* {dados['cpf']}\n"
        f"- *E-mail:* {dados['email']}\n"
        f"- *CEP / Endereço / Ref.:* {dados['endereco']}\n"
        f"- *Plano:* {dados['plano']} ({dados['valor']})\n"
        f"- *Modalidade:* {dados['modalidade']}\n"
        f"- *Vencimento:* Dia 10 (padrão)\n\n"
        f"Vou te enviar a foto do documento (RG/CPF ou CNH) por aqui para seguir com o cadastro e o link do contrato."
    )
    return f"https://wa.me/{WHATSAPP_EDUARDO}?text={urllib.parse.quote(mensagem)}"


st.title("📡 Inexa Telecom — Fibra Óptica")
st.caption("Instalação gratuita (mediante análise) ou contratação para negativados (taxa de adesão R$ 100)")

tab1, tab2 = st.tabs(["🔥 Planos Exclusivos (500 a 700 Mega)", "👑 Planos Premium (800 e 900 Mega)"])

with tab1:
    if BANNER_EXCLUSIVOS.exists():
        st.image(str(BANNER_EXCLUSIVOS), use_container_width=True)
    c1, c2, c3 = st.columns(3)
    c1.metric("UP — 500 Mega", "R$ 99,00/mês", "Universal + 24 canais")
    c2.metric("PRO — 600 Mega", "R$ 129,00/mês", "Telecine + 26 canais")
    c3.metric("ULTRA — 700 Mega", "R$ 159,00/mês", "HBO Max + Telecine")

with tab2:
    if BANNER_PREMIUM.exists():
        st.image(str(BANNER_PREMIUM), use_container_width=True)
    p1, p2 = st.columns(2)
    p1.metric("PREMIUM CINEMA — 800 Mega", "R$ 199,00/mês", "HBO Max + Telecine + SporTV + ESPN")
    p2.metric("PREMIUM SPORTS — 900 Mega", "R$ 249,00/mês", "Telecine + SporTV + ESPN + Premiere")

with st.expander("📋 Regras e condições da contratação", expanded=True):
    st.markdown(
        """
        * **Com análise de CPF:** Sendo aprovado na análise, a **instalação é gratuita**.
        * **Para negativados:** Também contratamos para clientes com restrição no CPF mediante **taxa de adesão de R$ 100,00**.
        * **Equipamentos e fidelidade:** Equipamentos em regime de **comodato** e **fidelização de 12 meses** no contrato.
        * **Vencimento e prazo:** Vencimento padrão **dia 10**; prazo de **03 a 05 dias úteis** para instalação após assinatura do link do contrato.
        * **Documentação:** Para concluir no WhatsApp, envie a foto do documento (**RG/CPF ou CNH**).
        """
    )

st.divider()
st.subheader("Pré-cadastro rápido (direto para o atendimento)")

with st.form("form_pre_cadastro", clear_on_submit=False):
    nome = st.text_input("Nome completo *", placeholder="Ex.: João da Silva")
    telefone = st.text_input("Telefone / WhatsApp *", placeholder="Ex.: (66) 99999-9999")
    cpf = st.text_input("CPF *", placeholder="000.000.000-00")
    email = st.text_input("E-mail *", placeholder="cliente@exemplo.com")
    endereco = st.text_area(
        "CEP, nome/número da casa e ponto de referência *",
        placeholder="Ex.: CEP 78700-000, Rua das Flores, nº 120, próx. ao mercado...",
        height=85,
    )
    plano_escolhido = st.selectbox("Plano que deseja contratar *", list(PLANOS.keys()))
    modalidade_escolhida = st.radio("Condição de contratação *", MODALIDADES)

    submitted = st.form_submit_button("Registrar e ir para o WhatsApp", type="primary")

if submitted:
    if not all([nome.strip(), telefone.strip(), cpf.strip(), email.strip(), endereco.strip()]):
        st.error("Preencha todos os campos obrigatórios (*) antes de continuar.")
    else:
        registro = {
            "data_hora": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "indicacao": VENDEDOR_REF,
            "nome": nome.strip(),
            "telefone": telefone.strip(),
            "cpf": cpf.strip(),
            "email": email.strip(),
            "endereco": endereco.strip().replace("\n", " | "),
            "plano": plano_escolhido,
            "valor": PLANOS[plano_escolhido],
            "modalidade": modalidade_escolhida,
        }
        try:
            salvar_lead(registro)
        except Exception as e:
            st.warning(f"Aviso ao gravar na planilha: {e}")

        link_wa = montar_link_whatsapp(registro)
        st.success("Pré-cadastro registrado! Clique no botão abaixo para abrir o WhatsApp e enviar a foto do documento.")
        st.link_button("👉 Finalizar no WhatsApp do Eduardo agora", link_wa, use_container_width=True)