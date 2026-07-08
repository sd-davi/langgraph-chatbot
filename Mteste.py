import pandas as pd
import unicodedata
from utils.funcoes import *

from langchain_groq import ChatGroq
import os
from dotenv import load_dotenv
from tools import TOOLS, TOOLS_BY_NAME
from langchain_core.messages import BaseMessage, AIMessage, HumanMessage, ToolMessage
from pydantic import ValidationError
from prompts.prompts import SYSTEM_PROMPT
from utils.llm import load_llm
#CARACTERES_ESPECIAIS = "!@#$%¨&*()_=+[]{}|\\:;\"'<>?,.`~^°ºª"
from pprint import pprint

def normalizar(texto: str) -> str:
    texto = texto.translate(str.maketrans("", "", CARACTERES_ESPECIAIS))
    texto = texto.lower().strip()
    texto = unicodedata.normalize("NFD", texto)
    texto = "".join(c for c in texto if unicodedata.category(c) != "Mn")
    return texto

df = pd.read_excel('excel/disciplinas.xlsx')

replaces = {
    'primeiro': '1','segundo': '2','terceiro':'3','quarto': '4',
    'quinto': '5','sexto' : '6','setimo' :'7','oitavo':'8'  
}

def replace_query(query : str, repalce: dict) -> str:
    query = normalizar(query)
    for chave, valor in repalce.items():
        query = query.replace(chave, valor)
    return query

def disciplinas_periodo(query: str) -> list[dict]:

    disciplinas = []
    query = replace_query(query,REPLACES)
    print(query)
    for _,d in df.iterrows():
        periodo = d['Periodo']
        if str(periodo)+' periodo' in query:
            disciplinas.append(d.to_dict())
    if not disciplinas:
        return [{'status': 'não encontrado'}]
    return disciplinas


def disciplinas_opt(query: str) -> list[str]:
    disciplinas = []
    query = replace_query(query, REPLACES_NATUREZA)
    for _,d in df.iterrows():
        natureza = d['Natureza']
        if str(natureza) in query:
            disciplinas.append(d['Disciplina'])
    if not disciplinas:
        return ['não encontrado']
    return disciplinas
#print(disciplinas_periodo('quais as cadeiras do 1° ou primeiro periodo'))

#texto = 'cadeiras do 4° periodo?'
#print(disciplinas_periodo('cadeiras do 4° periodo?'))
#print(disciplinas_opt('quais as disciplinas obrigatorias?'))

def disciplinas_departamento(query : str) -> list[str]:
    disciplinas = []
    query = replace_query(query,REPLACE_DEPARTAMENTOS)
    for _,d in df.iterrows():
        natureza = d['Departamento']
        if str(natureza) in query:
            disciplinas.append(d['Disciplina'])
    if not disciplinas:
        return ['não encontrado']
    return disciplinas




#print(replace_query('quais as disciplinas do departamento de informatica?', REPLACE_DEPARTAMENTOS))
#print(disciplinas_departamento('departamento de matematica'))
#print(replace_query('quais as disciplinas do departamento de matematica?', REPLACE_DEPARTAMENTOS))


def perguta(query : str) -> BaseMessage:
    human_mensagem = HumanMessage(query)
    historico = [SYSTEM_PROMPT, human_mensagem]
    llm = load_llm()
    resposta = llm.invoke(historico)
    print(resposta)
    historico.append(resposta)
    if not isinstance(resposta, AIMessage) or not getattr (resposta, 'tool_calls', None):
        return resposta.content
    else:
        for call in resposta.tool_calls:
            nome, args, id_ = call['name'], call['args'], call['id']

            try:
                content = TOOLS_BY_NAME[nome].invoke(args)
            except (KeyError, IndexError, TypeError, ValidationError, ValueError) as error:
                content = f"Please, fix your mistakes: {error}"
            
            historico.append(ToolMessage(content=str(content), tool_call_id= id_, name=nome))
        resposta = llm.invoke(historico)
        historico.append(resposta)
        return resposta.content

texto =  'Qual é o pré-requisito de Banco de Dados II? quais as disciplinas do 3 periodo?'

print(perguta(texto))