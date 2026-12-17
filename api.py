from flask import Flask, send_file, request
from werkzeug.security import generate_password_hash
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
            usuario TEXT NOT NULL UNIQUE,
            senha_hash TEXT NOT NULL,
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
    



@app.route("/cadastro", methods=["POST"])
def cadastro():
    #request é o objeto do flask q representa o pedido q acabou de chegar
    dados = request.get_json(silent= True) #esse parametro silent = True faz com q o flask retorne None caso o pedido n tenha JSON em vez de erro 415 direto
    if not dados or not dados.get("usuario") or not dados.get("senha"): #o .get devolve None se a chave n exisitr , em vez de dar erro caso fizesse com dados["usuario"]
        return {"cadastrou": False, "motivo": "usuário e senha são obrigatórios"}, 400

    usuario = dados["usuario"]
    senha_hash = generate_password_hash(dados["senha"])

    conexao = sqlite3.connect(NOME_BANCO)
    cursor = conexao.cursor()
    try:
        cursor.execute(
            "INSERT INTO jogador (usuario, senha_hash, ouro, ultima_att) VALUES (?, ?, 10, ?)",
            (usuario, senha_hash, time.time())
        )
    except sqlite3.IntegrityError:
        conexao.close()
        return {"cadastrou": False, "motivo": "usuario já existe"}, 409

    jogador_id = cursor.lastrowid
    for item in itens:
        cursor.execute(
            "INSERT INTO inventario (jogador_id, item_id, quantidade) VALUES (?, ?, 0)",
            (jogador_id, item)
        )
    conexao.commit()
    conexao.close()
    return {"cadastrou": True}, 201


@app.route("/")
def pagina():
    return send_file("index.html")


if __name__ == "__main__":
    criar_banco()
    app.run(port=5001)  #inicia o servidor

