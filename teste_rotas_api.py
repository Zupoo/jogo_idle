import requests

url = "http://127.0.0.1:5001/comprar/anemonass"

resposta = requests.post(url)

print("dsadsadsadsa",resposta.status_code)
print(resposta.json())
