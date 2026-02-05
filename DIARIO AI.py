import streamlit as st
import json
import os
from datetime import datetime
from openai import OpenAI

# --- CONFIGURAÇÃO ---
# Para rodar, você precisará de uma API Key da OpenAI.
# Se for rodar localmente, pode colar ela aqui (não compartilhe o arquivo) 
# ou configurar nos "secrets" do Streamlit Cloud depois.
api_key = st.sidebar.text_input("Insira sua OpenAI API Key", type="password")

client = None
if api_key:
    client = OpenAI(api_key=api_key)

# Arquivo para salvar os dados (simples banco de dados local)
DB_FILE = "meu_diario.json"

# --- FUNÇÕES ---
def carregar_dados():
    if not os.path.exists(DB_FILE):
        return []
    with open(DB_FILE, "r") as f:
        return json.load(f)

def salvar_dado(novo_registro):
    dados = carregar_dados()
    dados.append(novo_registro)
    with open(DB_FILE, "w") as f:
        json.dump(dados, f, indent=4)

def gerar_feedback_ia(texto_usuario, periodo, humor):
    if not client:
        return "Por favor, insira a API Key para receber o feedback da IA."
    
    prompt_sistema = f"""
    Você é um mentor psicológico e coach de alta performance (estilo Rosebud).
    O usuário está escrevendo seu diário do turno da {periodo}.
    O humor dele é {humor}/5.
    
    Sua missão:
    1. Acolha o sentimento de forma breve.
    2. Identifique padrões de comportamento (autossabotagem, disciplina, vitórias).
    3. Faça UMA pergunta poderosa para ele refletir ou sugira uma micro-ação.
    seja direto e empático.
    """
    
    response = client.chat.completions.create(
        model="gpt-4o-mini", # Modelo rápido e barato
        messages=[
            {"role": "system", "content": prompt_sistema},
            {"role": "user", "content": texto_usuario}
        ]
    )
    return response.choices[0].message.content

# --- INTERFACE (O APP) ---
st.set_page_config(page_title="Meu Diário AI", page_icon="📓", layout="centered")

st.title("📓 Diário de Performance & Mente")

# Seleção do Turno
turno = st.radio("Qual momento é agora?", ["Manhã", "Tarde", "Noite"], horizontal=True)

st.divider()

with st.form("diario_form"):
    st.subheader(f"Registro da {turno}")
    
    # Perguntas Dinâmicas baseadas no turno
    if turno == "Manhã":
        humor = st.slider("Como acordou?", 1, 5, 3)
        check_sono = st.checkbox("Dormi bem?")
        check_meta = st.checkbox("Sei a meta principal de hoje?")
        pergunta_foco = "Qual a ÚNICA coisa que fará hoje valer a pena?"
    
    elif turno == "Tarde":
        humor = st.slider("Nível de Foco atual", 1, 5, 3)
        check_plano = st.checkbox("Estou seguindo o planejado?")
        check_ansiedade = st.checkbox("Estou ansioso/imediadista?")
        pergunta_foco = "O que está te travando ou o que está fluindo bem?"
        
    else: # Noite
        humor = st.slider("Nota para o dia", 1, 5, 3)
        check_disciplina = st.checkbox("Fui disciplinado?")
        check_orgulho = st.checkbox("Fiz o que precisava ser feito?")
        pergunta_foco = "O que aprendi hoje? O que farei melhor amanhã?"

    # Área de Escrita
    texto_livre = st.text_area(pergunta_foco, height=150)
    
    enviado = st.form_submit_button("Salvar e Analisar")

# --- PROCESSAMENTO ---
if enviado and texto_livre:
    # 1. Mostrar feedback da IA na hora
    with st.spinner("A IA está analisando seu dia..."):
        resposta_ia = gerar_feedback_ia(texto_livre, turno, humor)
    
    st.success("Registro Salvo!")
    
    # Exibir a resposta da IA como um chat
    st.markdown("### 🧠 Feedback do Mentor:")
    st.info(resposta_ia)
    
    # 2. Salvar no banco de dados
    registro = {
        "data": str(datetime.now()),
        "turno": turno,
        "humor": humor,
        "texto": texto_livre,
        "resposta_ia": resposta_ia
    }
    salvar_dado(registro)

# --- VISUALIZAR HISTÓRICO ---
st.divider()
if st.checkbox("Ver Histórico"):
    historico = carregar_dados()
    for item in reversed(historico): # Mostra o mais recente primeiro
        with st.expander(f"{item['data']} - {item['turno']} (Humor: {item['humor']})"):
            st.write(f"**Você:** {item['texto']}")
            st.write(f"**Mentor AI:** {item['resposta_ia']}")