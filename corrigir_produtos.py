import sqlite3

conn = sqlite3.connect("wms.db")
cursor = conn.cursor()

# adicionar descricao
try:
    cursor.execute("ALTER TABLE produtos ADD COLUMN descricao TEXT")
except:
    pass

# adicionar codigo de barras
try:
    cursor.execute("ALTER TABLE produtos ADD COLUMN codigo_barras TEXT")
except:
    pass

conn.commit()
conn.close()

print("Banco atualizado com sucesso!")