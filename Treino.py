with open("dados/RESULTADOS-2026-12-09.md", encoding="utf-8") as arquivo:
    linhas = arquivo.read().splitlines()

dentro_da_secao = False
for linha in linhas:
    if linha.startswith("## Tarefas de código no OpenCode (09/12/2026)"):
        dentro_da_secao = True
    elif linha.startswith("#"):
        dentro_da_secao = False
    elif dentro_da_secao and linha.startswith("|"):
        celulas = linha.split("|")[1:-1]
        celulas = [c.strip() for c in celulas]
        if celulas[0] == "Modelo" or celulas[0].startswith("---"):
            continue
        modelo = celulas[0].strip("`")
        passou = celulas[1]
        tempo = celulas[3]
        print(modelo, "|", passou, "|", tempo)