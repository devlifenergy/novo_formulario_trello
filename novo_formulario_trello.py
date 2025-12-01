# app_novo_formulario_final.py
import streamlit as st
import pandas as pd
from datetime import datetime, time
import gspread
import urllib.parse
import hmac
import hashlib

# --- PALETA DE CORES E CONFIGURAÇÃO DA PÁGINA ---
COLOR_PRIMARY = "#70D1C6"
COLOR_TEXT_DARK = "#333333"
COLOR_BACKGROUND = "#FFFFFF"

st.set_page_config(
    page_title="Novo Formulário de Registro",
    layout="wide"
)

# --- CSS CUSTOMIZADO ---
st.markdown(f"""
    <style>        
        #autoclick-div {{
            display: none !important; 
        }}
        
        footer {{ visibility: hidden; height: 0%; }}
        .stApp {{ background-color: {COLOR_BACKGROUND}; color: {COLOR_TEXT_DARK}; }}
        h1, h2, h3 {{ color: {COLOR_TEXT_DARK}; }}
        .stApp > header {{
            background-color: {COLOR_PRIMARY}; padding: 1rem;
            border-bottom: 5px solid {COLOR_TEXT_DARK};
        }}
        div.st-emotion-cache-1r4qj8v {{
             background-color: #f0f2f6; border-left: 5px solid {COLOR_PRIMARY};
             border-radius: 5px; padding: 1.5rem; margin-top: 1rem;
             margin-bottom: 1.5rem; box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        }}
        div[data-testid="textInputRootElement"] > label,
        div[data-testid="stTextArea"] > label,
        div[data-testid="stRadioGroup"] > label,
        div[data-testid="stSelectbox"] > label,
        div[data-testid="stDateInput"] > label,
        div[data-testid="stTimeInput"] > label {{
            color: {COLOR_TEXT_DARK}; font-weight: 600;
        }}
        div[data-testid="stTextInput"] input,
        div[data-testid="stNumberInput"] input,
        div[data-testid="stSelectbox"] > div,
        div[data-testid="stDateInput"] input,
        div[data-testid="stTimeInput"] input,
        div[data-testid="stTextArea"] textarea {{
            border: 1px solid #cccccc;
            border-radius: 5px;
            background-color: #FFFFFF;
        }}
        .streamlit-expanderHeader {{
            background-color: {COLOR_PRIMARY}; color: white; font-size: 1.2rem;
            font-weight: bold; border-radius: 8px; margin-top: 1rem;
            padding: 0.75rem 1rem; border: none; box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
        }}
        .streamlit-expanderHeader:hover {{ background-color: {COLOR_TEXT_DARK}; }}
        .streamlit-expanderContent {{
            background-color: #f9f9f9; border-left: 3px solid {COLOR_PRIMARY}; padding: 1rem;
            border-bottom-left-radius: 8px; border-bottom-right-radius: 8px; margin-bottom: 1rem;
        }}
        .stButton button {{
            background-color: {COLOR_PRIMARY}; color: white; font-weight: bold;
            padding: 0.75rem 1.5rem; border-radius: 8px; border: none;
        }}
        .stButton button:hover {{
            background-color: {COLOR_TEXT_DARK}; color: white;
        }}
    </style>
""", unsafe_allow_html=True)

# --- CONEXÃO COM GOOGLE SHEETS ---
@st.cache_resource
def connect_to_gsheet():
    try:
        creds_dict = dict(st.secrets["google_credentials"])
        creds_dict['private_key'] = creds_dict['private_key'].replace('\\n', '\n')
        
        gc = gspread.service_account_from_dict(creds_dict)
        
        # ##### ATUALIZADO: Nome da planilha e aba #####
        spreadsheet = gc.open("novo_formulario_planilha") 
        return spreadsheet.worksheet("novo_formulario") 
    except Exception as e:
        st.error(f"Erro ao conectar com o Google Sheets: {e}")
        return None

ws_respostas = connect_to_gsheet()

if ws_respostas is None:
    st.error("Não foi possível conectar à aba 'novo_formulario' da planilha 'novo_formulario_planilha'.")
    st.stop()

# --- CABEÇALHO DA APLICAÇÃO ---
col1, col2 = st.columns([1, 4])
with col1:
    try:
        st.image("logo_wedja.jpg", width=120)
    except FileNotFoundError:
        st.warning("Logo 'logo_wedja.jpg' não encontrada.")
with col2:
    st.markdown(f"""
    <div style="display: flex; align-items: center; height: 100%;">
        <h1 style='color: {COLOR_TEXT_DARK}; margin: 0; padding: 0;'>NOVO FORMULÁRIO DE REGISTRO</h1>
    </div>
    """, unsafe_allow_html=True)


# --- SEÇÃO DE IDENTIFICAÇÃO ---
with st.container(border=True):
    st.markdown("<h3 style='text-align: center;'>Identificação da Organização</h3>", unsafe_allow_html=True)
    
    # Lógica de Validação do Link
    org_coletora_valida = "Instituto Wedja de Socionomia"
    link_valido = False

    try:
        query_params = st.query_params
        org_encoded_from_url = query_params.get("org")
        exp_from_url = query_params.get("exp")
        sig_from_url = query_params.get("sig")
        
        if org_encoded_from_url and exp_from_url and sig_from_url:
            org_decoded = urllib.parse.unquote(org_encoded_from_url)
            secret_key = st.secrets["LINK_SECRET_KEY"].encode('utf-8')
            message = f"{org_decoded}|{exp_from_url}".encode('utf-8')
            calculated_sig = hmac.new(secret_key, message, hashlib.sha256).hexdigest()
            
            if hmac.compare_digest(calculated_sig, sig_from_url):
                timestamp_validade = int(exp_from_url)
                timestamp_atual = int(datetime.now().timestamp())
                if timestamp_atual <= timestamp_validade:
                    link_valido = True
                    org_coletora_valida = org_decoded
                else:
                    st.error("Link Expirado.")
            else:
                st.error("Link inválido ou adulterado.")
        else:
             if not (org_encoded_from_url or exp_from_url or sig_from_url):
                 link_valido = True
             else:
                 st.error("Link inválido.")
    except Exception as e:
        st.error(f"Erro no link: {e}")
        link_valido = False

    st.text_input("Organização Coletora:", value=org_coletora_valida, disabled=True)

if not link_valido:
    st.error("Acesso bloqueado.")
    st.stop()


# --- BLOCO 1: IDENTIFICAÇÃO DO PARTICIPANTE ---
with st.expander("Bloco 1 - Identificação", expanded=True):
    col1_b1, col2_b1 = st.columns(2)
    with col1_b1:
        nome = st.text_input("Nome:")
        email = st.text_input("E-Mail:")
    with col2_b1:
        naturalidade = st.text_input("Naturalidade:")
    
    objetivo = st.text_area("Qual é o seu objetivo em participar deste programa?", height=100)

# --- BLOCO 2: REGISTRO DE APLICAÇÃO ---
with st.expander("Bloco 2 - Registro de Aplicação", expanded=True):
    col1_b2, col2_b2 = st.columns(2)
    with col1_b2:
        nome_aplicador = st.text_input("Nome do Aplicador:")
        escolha_atividade = st.selectbox("Escolha da Atividade:", ["Selecione...", "A própria pessoa", "O Aplicador"])
    with col2_b2:
        data_aplicacao = st.date_input("Data da Aplicação:", datetime.now())
        tempo_respostas = st.time_input("Tempo das Respostas:", datetime.now().time())

# --- BLOCO 3: REGISTRO DA ATIVIDADE ---
with st.expander("Bloco 3 - Registro da Atividade", expanded=True):
    frase_comportamento = st.text_area("Frase de Comportamento (Atividade):", height=100)

# --- BLOCO 4: QUADRO DE REGISTRO DE DADOS ---
with st.expander("Bloco 4 - Quadro de Registro de Dados", expanded=True):
    st.info("Preencha as 3 linhas. Em 'Hierarquia', classifique cada resposta por importância (não repita a classificação).")
    
    registros_bloco4 = []
    opcoes_hierarquia = ["Selecione...", "3° (Maior importância)", "2° (Média importância)", "1° (Menor importância)"]
    
    for i in range(1, 4):
        st.markdown(f"**Item {i}**")
        c1, c2, c3 = st.columns([3, 2, 3])
        
        with c1:
            resp = st.text_input(f"Resposta {i}:", key=f"resp_{i}")
        with c2:
            hier = st.selectbox(f"Hierarquia {i}:", opcoes_hierarquia, key=f"hier_{i}")
        with c3:
            just = st.text_input(f"Justificativa {i}:", key=f"just_{i}")
        
        registros_bloco4.append({"N": i, "Resposta": resp, "Hierarquia": hier, "Justificativa": just})
        st.markdown("---")

# --- BOTÃO DE FINALIZAR ---
if st.button("Finalizar e Enviar Respostas", type="primary"):
    # Validação do Bloco 4 (Hierarquia Única)
    hierarquias_selecionadas = [r["Hierarquia"] for r in registros_bloco4 if r["Hierarquia"] != "Selecione..."]
    
    erro_validacao = False
    if len(hierarquias_selecionadas) < 3:
        st.warning("Por favor, selecione a Hierarquia para todos os 3 itens do Bloco 4.")
        erro_validacao = True
    elif len(set(hierarquias_selecionadas)) != 3:
        st.error("Erro na Hierarquia: Você deve selecionar uma importância diferente (1º, 2º, 3º) para cada item. Não repita.")
        erro_validacao = True
    
    if not erro_validacao:
        st.subheader("Enviando Respostas...")
        
        with st.spinner("Enviando dados para a planilha..."):
            try:
                timestamp_str = datetime.now().isoformat(timespec="seconds")
                
                # Cria ID da Organização
                nome_limpo = org_coletora_valida.strip().upper()
                id_organizacao = hashlib.md5(nome_limpo.encode('utf-8')).hexdigest()[:8].upper()
                
                # ##### ALTERAÇÃO: Mapeamento exato para as colunas solicitadas #####
                dados_envio = [
                    timestamp_str,                          # Timestamp
                    id_organizacao,                         # ID_FORMULARIO
                    nome,                                   # NOME_COMPLETO
                    email,                                  # EMAIL
                    naturalidade,                           # NATURALIDADE
                    objetivo,                               # OBJETIVO
                    nome_aplicador,                         # APLICADOR_NOME
                    data_aplicacao.strftime('%d/%m/%Y'),    # DATA_APLICACAO
                    escolha_atividade,                      # ESCOLHA_ATIVIDADE
                    str(tempo_respostas),                   # TEMPO_RESPOSTAS
                    frase_comportamento,                    # FRASE_COMPORTAMENTO
                    
                    # Item 1
                    registros_bloco4[0]["Resposta"],        # NUMERO_RESPOSTA_1
                    registros_bloco4[0]["Hierarquia"],      # HIERARQUIA_1
                    registros_bloco4[0]["Justificativa"],   # JUSTIFICATIVA_1
                    
                    # Item 2
                    registros_bloco4[1]["Resposta"],        # NUMERO_RESPOSTA_2
                    registros_bloco4[1]["Hierarquia"],      # HIERARQUIA_2
                    registros_bloco4[1]["Justificativa"],   # JUSTIFICATIVA_2
                    
                    # Item 3
                    registros_bloco4[2]["Resposta"],        # NUMERO_RESPOSTA_3
                    registros_bloco4[2]["Hierarquia"],      # HIERARQUIA_3
                    registros_bloco4[2]["Justificativa"]    # JUSTIFICATIVA_3
                ]
                
                ws_respostas.append_row(dados_envio, value_input_option='USER_ENTERED')
                
                st.success("Formulário enviado com sucesso!")
                st.balloons()
                
            except Exception as e:
                st.error(f"Erro ao enviar dados: {e}")

# --- BOTÃO INVISÍVEL PARA PINGER ---
with st.empty():
    st.markdown('<div id="autoclick-div">', unsafe_allow_html=True)
    if st.button("Ping Button", key="autoclick_button"):
        print("Ping button clicked by automation.")
    st.markdown('</div>', unsafe_allow_html=True)