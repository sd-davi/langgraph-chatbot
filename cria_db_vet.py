from pathlib import Path
from typing import List
from langchain_community.document_loaders import PyPDFLoader, Docx2txtLoader
from langchain_community.document_loaders.directory import DirectoryLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings
from utils.funcoes import format_doc
# CONFIGS
SOURCE_DIR = Path('documentos')
INDEX_DIR = Path('banco_vetorial')
EMBEDDING_MODEL = 'intfloat/multilingual-e5-large' #'all-MiniLM-L6-v2'
COLLECTION = 'documentos_cp'

# 1 - Carregar DOCS
docs = []
for f in SOURCE_DIR.glob('*.*'): # glob("*.*") = Pegue todos os arquivos da pasta
    if f.suffix.lower() == '.pdf':
        docs += PyPDFLoader(str(f)).load()
    elif f.suffix.lower() == '.docx':
        docs += Docx2txtLoader(str(f)).load()

print(f"{len(docs)} documentos carregados.")

# 2 - Criar CHUNkS
# 2.1 - Config do text spliter
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size= 1000,
    chunk_overlap= 200,
    length_function= len
)
# 2.2 - Chunks
chunks = text_splitter.split_documents(docs)
chunks = [format_doc(c) for c in chunks]
print(f"{len(chunks)} chunks criados.")

# 3 - Embedding 
embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)

# 4 - Criação do BD vetorial
vectorbd = Chroma.from_documents(
    documents= chunks,
    embedding= embeddings,
    collection_name= COLLECTION,
    persist_directory= str(INDEX_DIR),
)

vectorbd.persist()
print("Banco vetorial criado com sucesso.")