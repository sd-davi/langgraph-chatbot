from tools.rag_search_tool import rag_search
from tools.excel_tools import *
from tools.web_search_tool import web_search_tool
from langchain.tools import BaseTool


TOOLS : list[BaseTool] = [rag_search, web_search_tool,disciplinas_departamento,disciplinas_natureza,disciplinas_periodo,disciplinas_por_nome]
TOOLS_BY_NAME = {t.name : t for t in TOOLS}