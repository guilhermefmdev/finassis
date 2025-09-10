import sqlite3
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)


db_path = "./fin_assistant.db"
con = sqlite3.connect(db_path, check_same_thread=False)
con.row_factory = sqlite3.Row
cursor = con.cursor()

# TODO: Study better ways to store and query transactions
# TODO: Call function to show transactions in formatted table

# Format '<action>_in_db' to diff of future alternatives to database storing 
def get_all_transactions_in_db():
    """Busca todas as transações no banco de dados"""
    try:
        cursor.execute("SELECT * FROM transacoes")
        
        transactions_dict = [dict(row) for row in cursor.fetchall()]
        con.commit()
        
        return transactions_dict
    except Exception as e:
        logging.error(f'Error: {e}')
        return None


def register_transaction_in_db(transaction_type: str, description: str, value: float, category: str):
    """Registra uma transação no banco de dados"""
    try:
        cursor.execute('''
            INSERT INTO transacoes (tipo, descricao, valor, categoria)
            VALUES (?, ?, ?, ?)
        ''', (transaction_type, description, value, category))
        con.commit()

        transaction_id = cursor.lastrowid
        return f"✅ Transação registrada (ID {transaction_id}): {transaction_type} de R$ {value:.2f} -> {description} (Categoria: {category})"
    except Exception as e:
        return f"❌ Erro ao registrar a transação: {e}"


def delete_transaction_in_db(id: int):
    """Exclui uma transação no banco de dados"""
    try:
        cursor.execute("SELECT * FROM transacoes WHERE id = ?", (id,))
        transaction = cursor.fetchall()
        if transaction:
            cursor.execute("DELETE FROM transacoes WHERE id = ?", (id,))
            con.commit()

            return f"✅ Transação excluída (ID {id})"
        else:
            return "❌ Erro ao excluir a transação (registro não existe)"
    except Exception as e:
        return f"❌ Erro ao excluir a transação: {e}"

