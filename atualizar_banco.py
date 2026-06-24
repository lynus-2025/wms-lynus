import sqlite3

conn = sqlite3.connect("wms.db")
cursor = conn.cursor()

try:
    cursor.execute("ALTER TABLE enderecos ADD COLUMN modulo TEXT")
except:
    pass

try:
    cursor.execute("ALTER TABLE enderecos ADD COLUMN nivel TEXT")
except:
    pass

try:
    cursor.execute("ALTER TABLE enderecos ADD COLUMN posicao TEXT")
except:
    pass

try:
    cursor.execute("ALTER TABLE enderecos ADD COLUMN codigo_barras TEXT")
except:
    pass

conn.commit()
conn.close()

print("Banco atualizado com sucesso!")