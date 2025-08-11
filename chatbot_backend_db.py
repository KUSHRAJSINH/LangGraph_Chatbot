
from langgraph.graph import StateGraph,START,END
from typing import TypedDict, Annotated
from langchain_core.messages import BaseMessage,HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.checkpoint.sqlite import SqliteSaver
import sqlite3


from langgraph.graph.message import add_messages
class ChatState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]


# ---------------- Gemini LLM ----------------
llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash",
                             google_api_key="AIzaSyB_vJBnrZZfaR31SJZZtSoUozph7JQ1gwU",
                              temperature=0)


def chat_node(state: ChatState):
    #take user query from state
    messages=state['messages']     

    #send to llm
    response=llm.invoke(messages)

    #response store
    return {'messages':[response]}

def retrieve_all_threads():
    all_threads=set()
    for checkpoint in checkpointer.list(None):
        all_threads.add(checkpoint.config['configurable']['thread_id'])
    return list(all_threads)

conn=sqlite3.connect(database='chatbot.db',check_same_thread=False)
checkpointer=SqliteSaver(conn) #its save memory in db for use
graph=StateGraph(ChatState)
graph.add_node('chat_node',chat_node)
graph.add_edge(START,'chat_node')
graph.add_edge('chat_node',END)
chatbot=graph.compile(checkpointer=checkpointer)
if __name__ == "__main__":
    thread_id = '1'
    while True:
        user_message = input("ask me anything.....     :")
        print('user: ', user_message)
        if user_message.strip().lower() in ['exit', 'quit', 'bye', 'tata', 'nikal']:
            break
        config = {'configurable': {'thread_id': thread_id}}
        response = chatbot.invoke({'messages': [HumanMessage(content=user_message)]}, config=config)
        print('AI: ', response['messages'][-1].content)

