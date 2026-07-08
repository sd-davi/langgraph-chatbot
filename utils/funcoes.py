'''
import sys
from pathlib import Path
raiz_do_projeto = Path(__file__).parent.parent
sys.path.append(str(raiz_do_projeto)) '''
import unicodedata
import json
import os #os é uma lib do Python = permite interagir com o SO: criar pastas, verificar se arquivos existem, pegar caminhos, etc.
import pandas as pd
from dotenv import load_dotenv


load_dotenv()

ARQUIVO = 'config.json'

CARACTERES_ESPECIAIS = "!@#$%¨&*()_=+[]{}|\\:;\"'<>?,.`~^°ºª"

REPLACES = {
    'primeiro': '1','segundo': '2','terceiro':'3','quarto': '4',
    'quinto': '5','sexto' : '6','setimo' :'7','oitavo':'8'  
}

REPLACES_DISCIPLINAS = {'1': 'I', '2':'II', '3':'III'}

REPLACES_NATUREZA = {'optativas do grupo 2': 'OPT2', 'optativa do grupo 2': 'OPT2',
                    'optativas' : 'OPT', 'optativa' : 'OPT', 
                     'obrigatorias' : 'OBG', 'obrigatoria' : 'OBG'}

REPLACE_DEPARTAMENTOS = {
    'departamento de informatica': 'DEINCOCC',
    'departamento de fisica' : 'DEFI',
    'departamento de matematica' : 'DEMADEMAT',
    'departamento de engenharia' : 'DEEE',
    'bict' : 'CCCT',
    'departamento de direito' : 'DDIR',
    'departamento de economia' : 'DCON',
    'departamento de contabilidade' : 'DECC',
    'departamento de filosofia' : 'DFIL',
    'departamento de letras' :'DLER', 
    'departamento de psicologia' :'DPSI', 
    'departamento de sociologia' :'DSOC'
}

def normalizar(texto: str) -> str:
    '''
    Essa função retira:
        Acentos
        caracteres especiais 
        Esapcos
    da mensagem enviada pelo usuário.
    -> Ela é usada principalmente nas consultas no excel de disciplinas
    '''
    texto = texto.translate(str.maketrans("", "", CARACTERES_ESPECIAIS))
    texto = texto.lower().strip()
    texto = unicodedata.normalize("NFD", texto)
    texto = "".join(c for c in texto if unicodedata.category(c) != "Mn")
    return texto

def replace_query(query : str, replace: dict) -> str:
    '''
    Essa função troca caracteres da query para facilitar a consulta
    ex: 'primeiro': '1' -> primeiro periodo -> 1 periodo
    ex2: '1': 'I' -> cálculo 1 -> cálculo I
    '''
    query = normalizar(query)
    for chave, valor in replace.items():
        query = query.replace(chave, valor)
    return query

def load_disciplinas():
    ''' Essa função carrega o excel de de disciplinas filtrando dados vazios'''
    df = pd.read_excel(f'excel/disciplinas.xlsx')
    df = df.fillna('-')
    return df

def carregar_json():
    ''' Essa função carrega alguns dados do curso direto no system_prompt '''
    if os.path.exists(ARQUIVO): # verifica se arquivo existe
        with open(ARQUIVO,'r', encoding='utf-8') as f: # abre arquivo para leitura
            return json.load(f) # carrega o em formato de dict o arquivo
    return [{'status' : 'Não encontrado'}]

def ler_pdf():
    pass
# Funções do RAG

def format_doc(doc):
    ''' Essa função é usada na criação do bd vetorial.
        O modelo de embeddings usado no projeto foi treinado assim:
            passage: + texto
        -> Ela é usada para formatar todos os chunks no arquivo criar_db_vet.py
    '''
    doc.page_content = f"passage: {doc.page_content}"
    return doc

def format_query(query):
    ''' Essa função é usada na consulta RAG.
        O modelo de embeddings usado no projeto foi treinado assim:
            query: + texto
        -> Ela é usada para formatar as query em rag_search_tool.py
    '''
    query = f'query : {query}'
    return query