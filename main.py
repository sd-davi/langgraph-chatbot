from langchain_groq import ChatGroq
import os
from dotenv import load_dotenv
from tools import TOOLS, TOOLS_BY_NAME
from langchain_core.messages import HumanMessage, SystemMessage, BaseMessage,AIMessage, ToolMessage
from pydantic import ValidationError
load_dotenv()
from pprint import pprint
from prompts.prompts import SYSTEM_PROMPT


llm = ChatGroq(api_key= os.environ.get('GROQ_API_KEY'), model="openai/gpt-oss-120b")
llm_with_tools = llm.bind_tools(TOOLS)
pergunta = HumanMessage("Qual o maximo e minimo de créditos em um semestre?")
'''
resultado = rag_search.invoke(pergunta)
print(resultado)
'''

mensagens : list[BaseMessage] = [SYSTEM_PROMPT,pergunta]
resposta = llm_with_tools.invoke(mensagens)
mensagens.append(resposta)
print(resposta.tool_calls)
if isinstance(resposta, AIMessage) and getattr(resposta, 'tool_calls', None):
    call = resposta.tool_calls[-1]

    nome, args, id_ = call['name'], call['args'], call['id']

    try:
        content = TOOLS_BY_NAME[nome].invoke(args)
    except(KeyError, IndexError, TypeError, ValidationError, ValueError) as error:
        # se der erro guarda tambem
        content = f'> erro: {error}'
    

    tool_message = ToolMessage(content=str(content), tool_call_id = id_)

    mensagens.append(tool_message)

    resposta = llm_with_tools.invoke(mensagens)

    mensagens.append(resposta)

for m in mensagens:
    print(f'>{m.type}:  {m.content} \n')
