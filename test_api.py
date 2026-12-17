import pytest
import api  #import do arquivo api.py
import sqlite3
import time

@pytest.fixture #por conta do decorator marca a função como "preparação". o pytest é quem chama ela e entrega os parâmetros pelo nome (procura primeiro nas fixtures criadas por mim, depois nas do pytest)
def client(tmp_path, monkeypatch):   #tmp_path -> caminho/pasta temporario      #monkeypatch objeto com metodos para trocar valores temporariamente
    monkeypatch.setattr(api, "NOME_BANCO", str(tmp_path / "teste.db"))   # muda o q tem em NOME_BANCO pela str criada -> str(tmp_path / "teste.db") no arquivo api      formato setattr(onde, "nome", valor_novo)
    api.criar_banco()
    client = api.app.test_client()
    client.post("/cadastro", json={"usuario": "teste", "senha": "123"})
    return client        #app é aonde estao todas as rotas, retorna um objeto do tipo test_client()

def test_comprar_item_inexistente(client):
    resposta = client.post("/comprar/anemonass")
    assert resposta.status_code == 404
    assert resposta.get_json()["comprou"] is False

def test_comprar_peixe_com_ouro_suficiente(client):
    resposta = client.post("/comprar/peixe_palhaco")
    assert resposta.get_json() == {"comprou": True, "item": "peixe_palhaco"}
    status = client.get("/status").get_json()
    assert status["itens"]["peixe_palhaco"] == 1
    assert status["ouro"] <= 1

def test_comprar_anemona_ouro_insuficiente(client):
    resposta = client.post("/comprar/anemonas")
    assert resposta.get_json() == {"comprou" : False, "motivo": "ouro insuficiente"}
    status = client.get("/status").get_json()
    assert status["itens"]["anemonas"] <= 1
    assert status["ouro"] == 10

def test_duas_compras_seguidas_de_peixe_palhaco(client):
    resposta = client.post("/comprar/peixe_palhaco")
    assert resposta.get_json() == {"comprou": True, "item": "peixe_palhaco"}
    status = client.get("/status").get_json()
    assert status["itens"]["peixe_palhaco"] == 1
    assert status["ouro"] <= 1
    #compra do segundo peixe palhaço
    resposta = client.post("/comprar/peixe_palhaco")
    assert resposta.get_json() == {"comprou": False, "motivo": "ouro insuficiente"}
    status = client.get("/status").get_json()
    assert status["itens"]["peixe_palhaco"] == 1
    assert status["ouro"] <= 1


def test_loja(client):
    resposta = client.get("/loja")
    assert resposta.get_json() == api.itens


def test_status_jogador_novo(client):
    resposta = client.get("/status")
    assert resposta.get_json() == {'itens': {'anemonas': 0, 'corais': 0, 'peixe_palhaco': 0}, 'ouro': 10, 'ouro_por_segundo': 0}

def test_producao_ouro_por_segundo_peixe_palhaco(client):
    resposta = client.post("/comprar/peixe_palhaco")
    assert resposta.get_json() == {"comprou": True, "item": "peixe_palhaco"}
    status = client.get("/status").get_json()
    assert status["itens"]["peixe_palhaco"] == 1
    assert status["ouro"] <= 1
    assert status["ouro_por_segundo"] == 1
    conexao = sqlite3.connect(api.NOME_BANCO)
    cursor = conexao.cursor()
    cursor.execute("UPDATE jogador SET ultima_att = ? WHERE id = 1", (time.time() - 10,))
    conexao.commit()
    conexao.close()
    status = client.get("/status").get_json()
    assert status["itens"]["peixe_palhaco"] == 1
    assert status["ouro"] <= 11 and status["ouro"] >= 9
    assert status["ouro_por_segundo"] == 1

def test_cadastro_usuario_repetido(client):
    resposta = client.post("/cadastro", json = {"usuario": "teste", "senha": "123"})
    assert resposta.get_json() == {"cadastrou": False, "motivo": "usuario já existe"}
    assert resposta.status_code == 409

def test_campo_vazio(client):
    resposta = client.post("/cadastro", json = {"usuario": "", "senha": "123"})
    assert resposta.get_json() == {"cadastrou": False, "motivo": "usuário e senha são obrigatórios"}
    assert resposta.status_code == 400
    resposta = client.post("/cadastro", json = {"usuario": "usuario", "senha": ""})
    assert resposta.get_json() == {"cadastrou": False, "motivo": "usuário e senha são obrigatórios"}
    assert resposta.status_code == 400
    resposta = client.post("/cadastro", json = {"usuario": "", "senha": ""})
    assert resposta.get_json() == {"cadastrou": False, "motivo": "usuário e senha são obrigatórios"}
    assert resposta.status_code == 400
    resposta = client.post("/cadastro", json = {})
    assert resposta.get_json() == {"cadastrou": False, "motivo": "usuário e senha são obrigatórios"}
    assert resposta.status_code == 400

def test_cadastro(client):
    usuario = "usuario"
    senha = "123"
    resposta = client.post("/cadastro", json = {"usuario": usuario, "senha": senha})
    assert resposta.get_json() == {"cadastrou": True}
    assert resposta.status_code == 201
    conexao = sqlite3.connect(api.NOME_BANCO)
    cursor = conexao.cursor()
    cursor.execute(
        "SELECT id, senha_hash, ouro, ultima_att FROM jogador WHERE usuario = ?",
        (usuario,)
    )
    id, senha_hash, ouro, ultima_att = cursor.fetchone()
    assert senha_hash != senha
    assert ouro == 10
    assert ultima_att != None
    cursor.execute(
        "SELECT item_id, quantidade FROM inventario WHERE jogador_id = ?",
        (id,)
    )
    inventario = cursor.fetchall()
    for iten in inventario:
        item_id, quantidade = iten
        assert quantidade == 0

def test_cadastrando_10_usuarios(client):
    for i in range (0,10):
        nome_usuario = f"nome_usuario{i}"
        resposta = client.post("/cadastro", json = {"usuario": nome_usuario, "senha": "123"})
        assert resposta.get_json() == {"cadastrou": True}
        assert resposta.status_code == 201
