from langchain_groq import ChatGroq
import os
from dotenv import load_dotenv
from tools import TOOLS, TOOLS_BY_NAME
from langchain_core.messages import BaseMessage, AIMessage, ToolMessage
from pydantic import ValidationError
from prompts.prompts import SYSTEM_PROMPT

load_dotenv()

def load_llm():
    llm = ChatGroq(api_key= os.environ.get('GROQ_API_KEY'), model="openai/gpt-oss-120b")
    llm_with_tools = llm.bind_tools(TOOLS)
    return llm_with_tools


def perguntar(historico : list) -> BaseMessage:
    # 1 - Incia llm e historico + pergunta
    llm = load_llm()

    # 2 - Manda pergunta e guarda resposta
    resposta = llm.invoke(historico)

    # 3 - Guard a resposta da llm no historico
    historico.append(resposta)

    print(f' > resposta inicial: {resposta.content}')
    # 4 - Verifica se a resposta tem tool_call
    # 4.1 - Tem tool_call
    if isinstance(resposta, AIMessage) and getattr(resposta, 'tool_calls', None):
        while resposta.tool_calls:
            for call in resposta.tool_calls:
                nome, args, id_ = call['name'], call['args'], call['id']

                try:
                    content = TOOLS_BY_NAME[nome].invoke(args)
                except (KeyError, IndexError, TypeError, ValidationError, ValueError) as error:
                    content = f"Please, fix your mistakes: {error}"
                
                historico.append(ToolMessage(content=str(content), tool_call_id= id_, name=nome))
            
            resposta = llm.invoke(historico)
            historico.append(resposta)
        '''for m in historico:
            print(m.type)'''
        return resposta.content
    # 4.2 -  Não tem tool_call
    else:
        return resposta.content