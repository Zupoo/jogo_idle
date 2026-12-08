from flask import Flask, send_file
import time
import sqlite3

NOME_BANCO = "jogo.db"

app = Flask(__name__)
itens = {           #itens disponiveis no jogo e seus status, por exemplo o custo e a produção de ouro
    "peixe_palhaco": {"custo": 10, "ouro_por_segundo": 1},
    "anemonas": {"custo": 100, "ouro_por_segundo": 10},
    "corais": {"custo": 500, "ouro_por_segundo": 50}
}

def criar_banco():

    conexao = sqlite3.connect(NOME_BANCO)   # abre (ou cria) o arquivo
    cursor = conexao.cursor()              # o "ponteiro" que executa comandos

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS jogador (
            id INTEGER PRIMARY KEY,
            ouro REAL NOT NULL,
            ultima_att REAL NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS inventario (
            jogador_id INTEGER NOT NULL,
            item_id TEXT NOT NULL,
            quantidade INTEGER NOT NULL DEFAULT 0,
            PRIMARY KEY (jogador_id, item_id)
        )
    """)

    cursor.execute(
        "INSERT OR IGNORE INTO jogador (id, ouro, ultima_att) VALUES (1, 10, ?)",
        (time.time(),)
    )

    for item in ["peixe_palhaco", "anemonas", "corais"]:
        cursor.execute(
            "INSERT OR IGNORE INTO inventario (jogador_id, item_id, quantidade) VALUES (1, ?, 0)",
            (item,)
        )

    conexao.commit()
    conexao.close()




def atualizar_ouro():
    conexao = sqlite3.connect(NOME_BANCO)
    cursor = conexao.cursor()

    cursor.execute("SELECT ouro, ultima_att FROM jogador WHERE id =1")
    ouro, ultima_att = cursor.fetchone()

    cursor.execute("SELECT item_id, quantidade FROM inventario WHERE jogador_id = 1")
    inventario = {}
    ouro_por_segundo = 0
    for item_id, quantidade in cursor.fetchall():
        inventario[item_id] = quantidade
        ouro_por_segundo += quantidade * itens[item_id]["ouro_por_segundo"]

    agora = time.time()
    segundos = agora - ultima_att
    ouro = ouro + segundos * ouro_por_segundo

    cursor.execute(
        "UPDATE jogador SET ouro = ?, ultima_att = ? WHERE id = 1",
        (ouro, agora)
    )
    conexao.commit()
    conexao.close()

    return {"ouro": ouro, "ouro_por_segundo": ouro_por_segundo, "itens": inventario}


@app.route("/status") #registra uma rota
def status():
    dados = atualizar_ouro()
    return {
        "ouro": round(dados["ouro"]),
        "ouro_por_segundo": dados["ouro_por_segundo"],
        "itens": dados["itens"],
    }

@app.route("/loja")  
def loja():
    return itens



@app.route("/comprar/<item_id>", methods=["POST"])
def comprar(item_id):
    dados = atualizar_ouro()

    if item_id not in itens:
        return{"comprou": False, "motivo" : "item não existe"}, 404

    custo = itens[item_id]["custo"]
    if dados["ouro"] >= custo:
        dados["ouro"] -= custo

        #alterando a quantidade de itens e descontando ouro gasto no banco
        conexao = sqlite3.connect(NOME_BANCO)
        cursor = conexao.cursor()

        cursor.execute(
            "UPDATE jogador SET ouro = ? WHERE id = 1",
            (dados["ouro"],)
        )

        cursor.execute(
            "UPDATE inventario SET quantidade = quantidade + 1 WHERE item_id = ? AND jogador_id = 1",
            (item_id,)
        )

        conexao.commit()
        conexao.close()
        return {"comprou": True, "item": item_id}

    return {"comprou": False, "motivo": "ouro insuficiente"}
    



@app.route("/")
def pagina():
    return send_file("index.html")


if __name__ == "__main__":
    criar_banco()
    app.run(port=5001)  #inicia o servidor

