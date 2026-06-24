import sqlite3

conn = sqlite3.connect('estoque.db')
cursor = conn.cursor()

cursor.execute('''
CREATE TABLE IF NOT EXISTS estoque (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    produto TEXT,
    endereco TEXT,
    quantidade INTEGER
)
''')

conn.commit()
conn.close()

print("Banco criado com sucesso!")