from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain.tools import tool, BaseTool
from utils.funcoes import format_query

# Var
EMBEDDING_MODEL = 'intfloat/multilingual-e5-large' #'all-MiniLM-L6-v2'
COLLECTION = 'documentos_cp'

# 1 - Embedding 
embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)

# 2 - Apontar para pasta do bd
persist_dir = './banco_vetorial'

# 3 - Criação do BD vetorial
vectorbd = Chroma(
    embedding_function= embeddings,
    persist_directory= persist_dir,
    collection_name= COLLECTION,
)

# 4 - Cria o retriever (Função de pesquisar)
retriever = vectorbd.as_retriever(
    search_type="mmr",
    search_kwargs={
        "k":5,
        "fetch_k":20,
        "lambda_mult":0.7
    }
)

@tool
def rag_search(query: str) -> str:
    '''Search the indexed university knowledge base using semantic search.

    Use this tool whenever the user's question depends on information contained
    in the indexed documents, such as academic regulations, course rules,
    institutional policies, calendars, manuals, notices or any other uploaded
    documentation.

    Do not use this tool for questions that can be answered by other specialized
    tools (e.g., discipline lookup in the Excel database) or by general knowledge.

    Args:
        query: The user's question.

    Returns:
        The most relevant document excerpts as plain text.
    '''
    result = retriever.invoke(format_query(query))
    return '\n\n'.join(d.page_content for d in result)
