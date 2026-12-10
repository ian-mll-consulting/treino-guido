from Treino import limpar, faixa

# Cada assert confere uma coisa. Se der errado, o Python para e avisa.
assert limpar("**5/6**") == "5/6"
assert faixa("**40 tok/s**") == (40.0, 40.0)
assert faixa("68 a 73 tok/s") == (68.0, 73.0)
assert faixa("35,6 tok/s") == (35.6, 35.6)
assert faixa("~3.700 tok/s") == (3700.0, 3700.0)

print("Todos os testes passaram!")