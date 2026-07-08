import streamlit as st
import pandas as pd
from utils.llm import perguntar
from prompts.prompts import SYSTEM_PROMPT
from langchain_core.messages import HumanMessage, AIMessage

# 0 - Titulo
st.title("ChatBot - UFMA CP")

# 1 - CAIXA DE TEXTO 
chat = st.chat_input(
    "Como posso ajudar você hoje?",
    accept_file=True,
    file_type=["pdf", "docx", "txt"] 
)

# 2 - VERIFICA SE HISTORICO JA EXISTE
if 'historico' not in st.session_state:
    st.session_state.historico = [SYSTEM_PROMPT]


# 3 - RECEBE MENSAGENS

if chat:
    # RECEBE E CONVERTE TEXTO 
    texto = chat.text
    human = HumanMessage(texto)
    st.session_state.historico.append(human)

    # CHAMA A FUNÇÃO PASSANDO HISTORICO DE MSG
    resposta = perguntar(st.session_state.historico)


# EXIBIR HISTORICO DE MENSAGENS

for mensagem in st.session_state.historico:

    if isinstance(mensagem, HumanMessage):
        with st.chat_message("user"):
            st.write(mensagem.content)

    elif isinstance(mensagem, AIMessage):
        if mensagem.content.strip():
            with st.chat_message("assistant"):
                st.write(mensagem.content)