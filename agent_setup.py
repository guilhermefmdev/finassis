import os
import logging
import nest_asyncio
import pandas as pd
import streamlit as st
from dotenv import load_dotenv

from llama_index.llms.openai import OpenAI
from llama_index.core.tools import FunctionTool
from llama_index.core.agent.workflow import AgentWorkflow

from db import register_transaction_in_db, delete_transaction_in_db, get_all_transactions_in_db

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)

# TODO: Use streamlit secrets
os.environ["OPENAI_API_KEY"] = os.getenv("OPENAI_KEY")

# Nest Asyncio event loop patch (study more later)
nest_asyncio.apply()

def get_transactions_dataframe():
    try: 
        transactions_list = get_all_transactions_in_db()
        df = pd.DataFrame(transactions_list)

        st.session_state.transactions_df = df
        
    except Exception as e:
        return f"Erro: {e}"
    
    return "Sucesso"

register_transaction_tool = FunctionTool.from_defaults(
    register_transaction_in_db)
delete_transaction_tool = FunctionTool.from_defaults(delete_transaction_in_db)
get_all_transactions_tool = FunctionTool.from_defaults(
    get_transactions_dataframe)

# Open and read agent system prompt file
with open("system_prompt.txt", "r", encoding="utf-8") as f:
    system_prompt = f.read()

# Declares main agent
agent = AgentWorkflow.from_tools_or_functions([
    register_transaction_tool,
    delete_transaction_tool,
    get_all_transactions_tool],
    llm=OpenAI(model="gpt-4o-mini"),
    system_prompt=system_prompt,
)
