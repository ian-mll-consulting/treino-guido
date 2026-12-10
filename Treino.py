# ============================================================
# 1. FUNÇÕES DE LIMPEZA
# Pequenas ferramentas reutilizáveis para tirar a sujeira
# dos números do relatório.
# ============================================================

def limpar(texto):
    # Apaga o negrito (**) e o "aproximadamente" (~)
    # e tira os espaços das pontas.
    return texto.replace("**", "").replace("~", "").strip()


def faixa(texto):
    # Transforma uma velocidade em dois números: mínimo e máximo.
    texto = limpar(texto).replace("tok/s", "").replace(",", ".").strip()
    if " a " in texto:
        # É uma faixa: corta no " a " e guarda os dois lados
        minimo, maximo = texto.split(" a ")
    else:
        # É um número só: mínimo e máximo são iguais
        minimo = maximo = texto
    return float(minimo), float(maximo)


# ============================================================
# 2. LER O RELATÓRIO
# Abre o arquivo e guarda cada linha como um item de uma lista.
# ============================================================

with open("dados/RESULTADOS-2026-12-09.md", encoding="utf-8") as arquivo:
    linhas = arquivo.read().splitlines()


# ============================================================
# 3. TABELA DE TAREFAS DE CÓDIGO
# Pega, para cada modelo: quantas passaram, de quantas,
# e o tempo médio.
# ============================================================

dentro_da_secao = False  # "chave": liga quando estamos na seção certa

for linha in linhas:
    if linha.startswith("## Tarefas de código no OpenCode (09/12/2026)"):
        # Achou o título da seção: liga a chave
        dentro_da_secao = True
    elif linha.startswith("#"):
        # Chegou em outro título: desliga a chave
        dentro_da_secao = False
    elif dentro_da_secao and linha.startswith("|"):
        # Linha de tabela dentro da seção certa

        # Corta nos "|", joga fora as pontas vazias e tira espaços
        celulas = linha.split("|")[1:-1]
        celulas = [c.strip() for c in celulas]

        # Pula o cabeçalho e a linha de traços
        if celulas[0] == "Modelo" or celulas[0].startswith("---"):
            continue

        # Coluna 0: nome do modelo, sem as crases
        modelo = celulas[0].strip("`")
        # Coluna 1: "5/6" vira passou=5 e total=6
        passou, total = limpar(celulas[1]).split("/")
        # Coluna 3: "84 s" vira 84
        tempo = limpar(celulas[3]).replace("s", "").strip()

        print(modelo, int(passou), int(total), int(tempo))


# ============================================================
# 4. VELOCIDADE DE GERAÇÃO (tok/s)
# Na tabela de comparação, a linha "Geração" tem um modelo
# por coluna. Guardamos mínimo, máximo e o meio da faixa.
# ============================================================

for linha in linhas:
    if linha.startswith("| Geração |"):
        celulas = [c.strip() for c in linha.split("|")[1:-1]]

        # Nomes na mesma ordem das colunas da tabela.
        # celulas[1:] pula a primeira coluna ("Geração").
        nomes = ["4B", "35B Ollama", "35B llama-server"]

        # zip anda nas duas listas juntas, par a par
        for nome, celula in zip(nomes, celulas[1:]):
            minimo, maximo = faixa(celula)
            # O "meio" é o centro da faixa, não a média real
            # das medições (o relatório não traz as amostras)
            meio = (minimo + maximo) / 2
            print(nome, "mín", minimo, "máx", maximo, "meio", meio)