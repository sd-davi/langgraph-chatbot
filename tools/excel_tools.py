'''import sys
from pathlib import Path
raiz_do_projeto = Path(__file__).parent
sys.path.append(str(raiz_do_projeto)) '''
import pandas as pd
from utils.funcoes import normalizar, CARACTERES_ESPECIAIS, REPLACES, replace_query, REPLACES_DISCIPLINAS, REPLACES_NATUREZA, REPLACE_DEPARTAMENTOS, load_disciplinas
from langchain.tools import tool


df = load_disciplinas()

#  1 - Buscar disciplina por nome
@tool
def disciplinas_por_nome(query: str) -> dict:
    
    '''
     Consulta um banco de dados de disciplinas armazenado em um arquivo Excel.

    Use esta ferramenta sempre que o usuário perguntar usando o nome de uma disciplina.

    EX: 'qual carga hóraria de cálculo I ? '

    Args:
        query: Pergunta do usuário ou nome da disciplina.

    Returns:
        Um dict contendo as informações encontradas na planilha.
    '''
    query = replace_query(query,REPLACES_DISCIPLINAS)
    query = query.split()
    for _, d in df.iterrows():
        disciplina = d['Disciplina']
        disciplina = normalizar(disciplina)
        disciplina = disciplina.split()
        if all(palavra in query for palavra in disciplina):
            return d.to_dict()
    return {'status': 'não encontrado', 'mensagem': 'Disciplina não localizada na base de dados'}


# 2 - Buscar disciplina por departamento
@tool
def disciplinas_periodo(query: str) -> list[dict]:
    '''
    Consulta um banco de dados de disciplinas armazenado em um arquivo Excel.
    Use essa ferramenta quando o usuario solicitar a lista de disciplinas de um periodo.
    exemplo: 'Quais disciplinas do 4 periodo ?' ou 
             'Quantos creditos tem nas disciplinas do segundo periodo?'
    Args:
        query: Pergunta do usuário.
    Returns:
        Uma lista de dicts contendo as informações encontradas na planilha.
    '''
    disciplinas = []
    query = replace_query(query,REPLACES)
    
    for _,d in df.iterrows():
        periodo = d['Periodo']
        if str(periodo)+' periodo' in query:
            disciplinas.append(d.to_dict())

    if not disciplinas:
        return [{'status': 'não encontrado'}]
    return disciplinas

# 3- Buscar disciplina por natureza
@tool
def disciplinas_natureza(query: str) -> list[str]:
    '''
    Consulta um banco de dados de disciplinas armazenado em um arquivo Excel.
    Use essa ferramenta quando o usuario solicitar a lista de disciplinas obrigatorias ou optativas.
    exemplo: 'quais as disciplinas obrigatorias?' ou 
             'quais as disciplinas optativas ?' ou 
             'quais as disciplinas optativas do grupo 2 ?'
    Args:
        query: Pergunta do usuário.
    Returns:
        Uma lista contendo as informações encontradas na planilha.
    '''
    disciplinas = []
    query = replace_query(query, REPLACES_NATUREZA)
    for _,d in df.iterrows():
        natureza = d['Natureza']
        if str(natureza) in query:
            disciplinas.append(d['Disciplina'])
    if not disciplinas:
        return ['não encontrado']
    return disciplinas


# 4 - Buscar disciplina por departamento
@tool
def disciplinas_departamento(query : str) -> list[str]:
    '''
    Consulta um banco de dados de disciplinas armazenado em um arquivo Excel.
    Use essa ferramenta quando o usuario solicitar a lista de disciplinas de um departamento.
    exemplo: 'Quais as disciplinas do departamento de informatica?' ou 
             'departamento de matematica'
    Args:
        query: Pergunta do usuário.
    Returns:
        Uma lista contendo as informações encontradas na planilha.
    '''
    disciplinas = []
    query = replace_query(query,REPLACE_DEPARTAMENTOS)
    for _,d in df.iterrows():
        natureza = d['Departamento']
        if str(natureza) in query:
            disciplinas.append(d['Disciplina'])
    if not disciplinas:
        return ['não encontrado']
    return disciplinas