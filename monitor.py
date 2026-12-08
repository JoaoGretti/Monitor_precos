import re
import sqlite3
import requests
from bs4 import BeautifulSoup

# 1. Cria um arquivo de banco de dados simples na mesma pasta
banco = sqlite3.connect("precos.db")
banco.execute("CREATE TABLE IF NOT EXISTS historico (produto TEXT, preco REAL)")

# 2. Baixa o HTML da página e lê o preço
url = "https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html"
resposta = requests.get(url)
pagina = BeautifulSoup(resposta.text, "html.parser")

texto_preco = pagina.find("p", class_="price_color").text  # Vem como "£51.77"
preco_atual = float(re.sub(r"[^\d.]", "", texto_preco))   # Limpa para virar 51.77

# 3. Consulta o menor preço salvo anteriormente
menor_anterior = banco.execute(
    "SELECT MIN(preco) FROM historico WHERE produto = ?", ("Livro Teste",)
).fetchone()[0]

# 4. Compara e decide se avisa
if menor_anterior is not None and preco_atual < menor_anterior:
    print(f"BAIXOU! Caiu de {menor_anterior} para {preco_atual}")
else:
    print(f"Preço atual: {preco_atual} (ainda não baixou)")

# 5. Guarda o preço de hoje no histórico
banco.execute("INSERT INTO historico VALUES (?, ?)", ("Livro Teste", preco_atual))
banco.commit()
banco.close()
