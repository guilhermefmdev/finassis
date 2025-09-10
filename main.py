import time
import random
import asyncio
import logging
#from PIL import Image
import streamlit as st
from llama_index.core.memory import ChatMemoryBuffer

from db import cursor, con
from agent_setup import agent


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)

cursor.execute("""
CREATE TABLE IF NOT EXISTS transacoes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tipo TEXT CHECK(tipo IN ('entrada', 'saída')) NOT NULL,
    descricao TEXT NOT NULL,
    valor REAL NOT NULL,
    categoria TEXT,
    criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")
con.commit()

st.set_page_config(
    page_title="Fynn",
    page_icon="💸",
    initial_sidebar_state="expanded"  # "collapsed"
)

st.header("*Fynn*")
st.sidebar.header("*Fynn*")
st.sidebar.title("*Veja o seu dinheiro, antes que ele voe. 💸*")

if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant",
         "content": "Olá! Como posso te ajudar com suas finanças hoje?"
         }
    ]

if "event_loop" not in st.session_state:
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    st.session_state.event_loop = loop

if "agent" not in st.session_state:
    st.session_state.agent = agent

if "memory" not in st.session_state:
    st.session_state.memory = ChatMemoryBuffer.from_defaults(token_limit=5000)

if "transactions_df" not in st.session_state:
    st.session_state.transaction_df = ''

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])


async def run_agent(prompt):
    response = asyncio.run(st.session_state.agent.run(
        prompt, memory=st.session_state.memory))
    return response

if prompt := st.chat_input():

    with st.chat_message("user"):
        st.markdown(prompt)
        st.session_state.messages.append({"role": "user", "content": prompt})

    # TODO: Abstract assistant response handling to an independent function
    with st.chat_message("assistant"):
        response_placeholder = st.empty()
        with st.spinner("💡 Processando sua transação…"):

            #if prompt.lower() in ["exit", "quit", "bye", "sair", "encerrar"]:
            #    con.close()
            #    response_stream = "Saindo..."

            #else:
            try:
                loop = st.session_state.event_loop

                response_stream = loop.run_until_complete(
                    run_agent(prompt))  # Run the agent inside the response handling?
                
            except Exception as e:
                logging.error(f"Error: {e}")
                response_stream = "❌ Não foi possível concluir a transação. Por favor, tente novamente mais tarde."

        response_placeholder.markdown(response_stream)
        
        # TODO: Fix this shit
        if st.session_state.transaction_df:
           print("OI")
           st.dataframe(st.session_state.transaction_df, use_container_width=True)
            
        st.session_state.messages.append({
            "role": "assistant",
            "content": response_stream
        })
