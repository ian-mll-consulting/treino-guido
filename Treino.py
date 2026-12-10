# ============================================================
# 1. FUNÇÕES DE LIMPEZA
# ============================================================

def limpar(texto):
    # Apaga ** e ~ e tira espaços das pontas
    return texto.replace("**", "").replace("~", "").strip()


def faixa(texto):
    # "68 a 73 tok/s" -> (68.0, 73.0) | "35,6 tok/s" -> (35.6, 35.6)
    # Apaga o ponto de milhar antes de trocar a vírgula:
    # "3.700" no Brasil é três mil e setecentos, não 3,7.
    texto = limpar(texto).replace("tok/s", "").replace(".", "").replace(",", ".").strip()
    if " a " in texto:
        minimo, maximo = texto.split(" a ")
    else:
        minimo = maximo = texto
    return float(minimo), float(maximo)


if __name__ == "__main__":
    # ============================================================
    # 2. LER O RELATÓRIO
    # ============================================================

    with open("dados/RESULTADOS-2026-12-09.md", encoding="utf-8") as arquivo:
        linhas = arquivo.read().splitlines()

    # ============================================================
    # 3. TAREFAS DE CÓDIGO -> guarda num dicionário por modelo
    # ============================================================

    tarefas = {}
    dentro_da_secao = False
    for linha in linhas:
        if linha.startswith("## Tarefas de código no OpenCode (09/12/2026)"):
            dentro_da_secao = True
        elif linha.startswith("#"):
            dentro_da_secao = False
        elif dentro_da_secao and linha.startswith("|"):
            celulas = [c.strip() for c in linha.split("|")[1:-1]]
            if celulas[0] == "Modelo" or celulas[0].startswith("---"):
                continue
            modelo = celulas[0].strip("`")
            passou, total = limpar(celulas[1]).split("/")
            tempo = limpar(celulas[3]).replace("s", "").strip()
            tarefas[modelo] = {"passou": int(passou), "total": int(total), "tempo": int(tempo)}

    # ============================================================
    # 4. VELOCIDADE DE GERAÇÃO -> guarda mínimo e máximo
    # ============================================================

    velocidades = {}
    for linha in linhas:
        if linha.startswith("| Geração |"):
            celulas = [c.strip() for c in linha.split("|")[1:-1]]
            # Coluna 1 = 4B, coluna 2 = 35B no Ollama (o mesmo das tarefas)
            velocidades["qwen3.5-4b-64k-code"] = faixa(celulas[1])
            velocidades["qwen3.6-35b-64k-code"] = faixa(celulas[2])

    # ============================================================
    # 5. MONTAR AS LINHAS DA TABELA HTML
    # ============================================================

    linhas_html = ""
    for modelo, t in tarefas.items():
        minimo, maximo = velocidades[modelo]
        if minimo == maximo:
            vel = f"{minimo:g}"
        else:
            vel = f"{minimo:g} a {maximo:g} (meio {(minimo + maximo) / 2:g})"
        linhas_html += f"<tr><td>{modelo}</td><td>{vel}</td><td>{t['passou']}/{t['total']}</td><td>{t['tempo']} s</td></tr>\n"

    # ============================================================
    # 6. ESCREVER A PÁGINA
    # ============================================================

    pagina = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head><meta charset="utf-8"><title>Comparação de modelos</title></head>
<body>
<h1>Comparação de modelos (09/12/2026)</h1>
<table border="1" cellpadding="6">
<tr><th>Modelo</th><th>Geração (tok/s)</th><th>Tarefas que passaram</th><th>Tempo médio</th></tr>
{linhas_html}</table>
<p>A velocidade do 4B é uma faixa no relatório; o "meio" é o centro da faixa, não a média das medições.</p>
</body>
</html>"""

    with open("resultado.html", "w", encoding="utf-8") as arquivo:
        arquivo.write(pagina)

    print("Página gerada: resultado.html")