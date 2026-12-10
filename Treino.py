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
    import glob

    resultados = []
    vistas = set()
    velocidades = {}   # chave: (data, modelo)

    for caminho in sorted(glob.glob("dados/RESULTADOS-*.md")):
        data = caminho[-13:-3]
        with open(caminho, encoding="utf-8") as arquivo:
            linhas = arquivo.read().splitlines()

        # ---------- TAREFAS (os dois formatos) ----------
        secao = None
        for linha in linhas:
            if linha.startswith("## Tarefas no OpenCode"):
                secao = "antiga"
            elif linha.startswith("## Tarefas de código no OpenCode"):
                secao = "nova"
            elif linha.startswith("#"):
                secao = None
            elif secao and linha.startswith("|"):
                celulas = [c.strip() for c in linha.split("|")[1:-1]]
                if celulas[0] == "Modelo" or celulas[0].startswith("---"):
                    continue
                if linha in vistas:
                    continue
                vistas.add(linha)
                modelo = celulas[0].split("`")[1]
                if secao == "antiga":
                    total = int(celulas[1])
                    passou = int(celulas[2])
                else:
                    passou, total = [int(n) for n in limpar(celulas[1]).split("/")]
                tempo = int(limpar(celulas[3]).replace("s", "").strip())
                resultados.append({"data": data, "modelo": modelo,
                                   "passou": passou, "total": total, "tempo": tempo})

        # ---------- VELOCIDADE (só existe por modelo no 09/12) ----------
        for linha in linhas:
            if linha.startswith("| Geração |"):
                celulas = [c.strip() for c in linha.split("|")[1:-1]]
                velocidades[(data, "qwen3.5-4b-64k-code")] = faixa(celulas[1])
                velocidades[(data, "qwen3.6-35b-64k-code")] = faixa(celulas[2])

    # ---------- LINHAS DA TABELA ----------
    linhas_html = ""
    for r in resultados:
        chave = (r["data"], r["modelo"])
        if chave in velocidades:
            minimo, maximo = velocidades[chave]
            if minimo == maximo:
                vel = f"{minimo:g}"
            else:
                vel = f"{minimo:g} a {maximo:g} (meio {(minimo + maximo) / 2:g})"
        else:
            vel = "—"
        linhas_html += (f"<tr><td>{r['data']}</td><td>{r['modelo']}</td><td>{vel}</td>"
                        f"<td>{r['passou']}/{r['total']}</td><td>{r['tempo']} s</td></tr>\n")

    # ---------- PÁGINA ----------
    pagina = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head><meta charset="utf-8"><title>Comparação de modelos</title></head>
<body>
<h1>Comparação de modelos</h1>
<table border="1" cellpadding="6">
<tr><th>Data</th><th>Modelo</th><th>Geração (tok/s)</th><th>Tarefas que passaram</th><th>Tempo médio</th></tr>
{linhas_html}</table>
<p>"—": o relatório não traz a velocidade por modelo nessa data. O "meio" é o centro da faixa, não a média.</p>
<p>06/12 rodou na VM e 09/12 no PC host. Em 09/12, o tempo médio conta só as tarefas que terminaram.</p>
</body>
</html>"""

    with open("resultado.html", "w", encoding="utf-8") as arquivo:
        arquivo.write(pagina)

    print("Página gerada:", len(resultados), "linhas")