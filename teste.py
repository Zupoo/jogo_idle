import sqlite3

conexao = sqlite3.connect("jogo.db")
cursor = conexao.cursor()
cursor.execute("UPDATE jogador SET ouro = 1000")
conexao.commit()

cursor.execute("UPDATE inventario SET quantidade = 0")

# cursor.execute("UPDATE inventario SET quantidade = 2 WHERE item_id = 'peixe_palhaco'")


# cursor.execute("SELECT item_id, quantidade FROM inventario")
# cursor.execute("SELECT ouro, ultima_att FROM jogador WHERE id =1")
# a = cursor.fetchall()
# a = cursor.fetchone()
# print(a)
# dicionario = {}
# for iten_id, quantidade in a:
#     dicionario[iten_id] = quantidade

# print(dicionario)
# print("rodou")


# for item in dicionario:
#     print(item, dicionario[item])

conexao.commit()

conexao.close()