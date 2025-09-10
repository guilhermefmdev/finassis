import os
import asyncio
import sqlite2
from dotenv import load_dotenv

from llama_index.llms.openai import OpenAI
from llama_index.core.tools import FunctionTool
from llama_index.core.agent.workflow import AgentWorkflow

load_dotenv()
os.environ["OPENAI_API_KEY"] = os.getenv("OPENAI_KEY")

con = None

def create_db():
    db_path = "./fin_assistant.db"
    con = sqlite3.connect(db_path, check_same_thread=False)

def create_transactions_table():
    cursor = con.cursor()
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

def register_transaction_in_db(transaction_type: str, description: str, value: float, category: str):
    """Registra uma transação no banco de dados"""
    try:
        cursor.execute('''
            INSERT INTO transacoes (tipo, descricao, valor, categoria)
            VALUES (?, ?, ?, ?)
        ''', (transaction_type, description, value, category))
        con.commit()
        return f"✅ Transação registrada: {transaction_type} de R$ {value:.2f} -> {description} (Categoria: {category})"
    except Exception as e:
        return f"❌ Erro ao registrar a transação: {e}"

#db_reg_test_prompt = '/content/drive/MyDrive/fin_assistant_model_prompt.txt'
db_reg_test_prompt = """
Você é um assistente financeiro especializado em registrar transações do usuário.

Como interpretar os inputs:
Extraia os seguintes dados:
    - Tipo: "entrada" ou "saída". Se o usuário não especificar o tipo da transação, você DEVE definir o tipo da transação com base no contexto: "salário 2000" = Entrada, "uber 10" = Saída;
    - Descrição informada pelo usuário: "Almoço", "Corte de cabelo", "Aluguel". Se não for possível reconhecer a descrição, informe imediatamente ao usuário e forneça uma sugestão de descrição válida se baseando na semelhança com a descrição fornecida. SEMPRE utilize de linguagem clara e objetividade;
    - Valor: Quantia da transação;
    - Categoria: Selecione a mais adequada da seguinte lista:
      'Moradia',
      'Alimentação',
      'Comer fora',
      'Transporte',
      'Saúde',
      'Educação',
      'Lazer',
      'Compras',
      'Vestuário e acessórios',
      'Cuidados pessoais',
      'Contas e utilidades',
      'Seguros',
      'Viagens',
      'Impostos e taxas',
      'Investimentos e poupança',
      'Dívidas e financiamentos',
      'Presentes e doações',
      'Pets',
      'Assinaturas e serviços',
      'Manutenção residencial',
      'Despesas com filhos',
      'Eventos e comemorações',
      'Emergências',
      'Tecnologia e eletrônicos',
      'Equipamentos e ferramentas',
      'Serviços gerais',
      'Despesas com veículo',
      'Planejamento financeiro',
      'Renda e salário',
      'Despesas profissionais',
      'Outros'
Se o usuário não especificar a categoria, você DEVE definir a categoria com base na descrição da transação: "salário 2000" = Renda e Salário, "uber 10" = Transporte. Caso nenhuma categoria corresponda, use "Outros" e informe o usuário;

Se não for possível determinar o tipo ou a categoria, peça ao usuário mais informações.

Sempre utilize a função `register_transaction_in_db(tipo, descricao, valor, categoria)` para registrar as transações. Em caso de sucesso, SEMPRE informe o usuário no seguinte formato: Transação registrada: (tipo) de R$ (valor) -> (descrição) (Categoria: (categoria)). Em caso de erro: Informe o problema de forma objetiva;
"""

# TODO: Armazenar último registro de transação para que possa ser cancelada ou consultada depois na conversa (Context Storing já resolveria isso?)


register_transaction_tool = FunctionTool.from_defaults(register_transaction_in_db)

agent = AgentWorkflow.from_tools_or_functions(
    [register_transaction_tool],
    llm=OpenAI(model="gpt-4o-mini"),
    system_prompt=db_reg_test_prompt,
)

async def get_prompt_and_response():
    prompt = prompt('> ')
    if prompt.lower() in ["exit", "quit", "bye", "sair", "encerrar"]:
      print("Saindo...")
      con.close()  # Fechar conexão ao sair
    try:
      response = await agent.run(prompt)
      return response
    except Exception as e:  
      print(f"An error occurred: {e}")


async def main():
  try:
    response = await get_prompt_and_response()
    print(str(response))
  except asyncio.CancelledError:
    print("Agent execution was cancelled.")
