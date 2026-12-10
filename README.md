# Semana de treino: o painel do ia-local

Oi, Guido. Esta semana você vai fazer um projeto pequeno e de verdade, do jeito que a gente trabalha na guilda: branch, PR, revisão e teste.

## O contexto

O Ian roda modelos de IA no próprio PC (o "ia-local") e mede cada um com um benchmark: quantos tokens por segundo o modelo gera, quantas tarefas de código ele acerta e quanto tempo leva. Cada rodada do benchmark vira um relatório em Markdown, escrito para gente ler.

Esses relatórios estão na pasta [`dados/`](dados/):

- `RESULTADOS-2026-12-06.md`: o primeiro, com o Qwen 3.5 4B.
- `RESULTADOS-2026-12-09.md`: o mais novo, que repete o anterior e acrescenta o Qwen 3.6 35B.

O problema: para comparar os modelos, hoje alguém tem que ler tudo e montar a comparação de cabeça. Você vai escrever o programa que faz isso.

## O que entregar

Um script que lê os arquivos de `dados/` e gera **uma página HTML** com a comparação dos modelos. No mínimo, para cada modelo:

- a velocidade de geração (tok/s);
- quantas tarefas de código passaram, de quantas (ex.: 5/6);
- o tempo médio das tarefas.

Você escolhe a linguagem: **Python ou TypeScript**. Escolha uma e fique nela a semana toda.

Os relatórios não foram feitos para máquina ler. As tabelas mudam de formato de uma seção para outra, os números usam vírgula decimal e às vezes vêm com `~`, `**` ou uma faixa ("68 a 73"). Lidar com isso é metade do trabalho, e é de propósito: parece muito com ler log de ticket.

## Como entregar

**A entrega é um Pull Request neste repositório.** Você não tem permissão para escrever aqui, então o caminho é o mesmo de quem contribui com projeto open source:

1. Faça um **fork** deste repositório para a sua conta do GitHub (botão "Fork", no alto da página).
2. Clone o **seu fork**, crie um branch e trabalhe nele.
3. Envie o branch para o seu fork e abra o Pull Request do seu branch para a `main` deste repositório.

Ao longo da semana, cada etapa vira um PR (veja os dias abaixo). O que vale como entrega final é o PR do dia 5.

## A regra da semana

Você pode usar o Claude Code à vontade. Mas **nada entra na `main` sem que você saiba explicar cada linha**. Antes de aceitar um trecho que o Claude escreveu, leia e entenda. Se não entender, pergunte a ele por que é assim, ou peça um jeito mais simples. Na revisão, o Ian vai apontar uma linha qualquer e perguntar "por que isso?".

## Os cinco dias

### Dia 1: Git de verdade

O objetivo é praticar o fluxo que você vai usar todo dia na guilda.

1. Faça o fork e clone o seu fork (veja "Como entregar").
2. Crie um branch (`git switch -c guido/primeiro-pr`).
3. Crie um arquivo `NOTAS.md` com o que você espera aprender na semana.
4. Faça o commit, envie o branch para o seu fork e abra um Pull Request para este repositório.
5. O Ian revisa e comenta. Responda aos comentários com novos commits no mesmo branch, até o PR ser aprovado e mergeado.

**Pronto quando:** seu primeiro PR está mergeado e você sabe explicar a diferença entre commit, push, branch e PR.

### Dias 2 e 3: o script

1. Abra um branch novo para o script.
2. Comece pequeno: leia um arquivo e imprima no terminal a tabela de tarefas de código. Depois a de velocidade. Só depois junte tudo.
3. Gere a página HTML. Ela pode ser simples: uma tabela bem feita vale mais que um gráfico bonito com número errado.
4. Faça commits pequenos, cada um com uma mensagem que diz o que mudou.
5. Escreva no `README` do projeto (uma seção nova, abaixo desta) como rodar o script.

**Pronto quando:** um comando só gera a página a partir de `dados/`, e os números da página batem com os do relatório. Confira na mão pelo menos três.

### Dia 4: testes

"Rodou" não é o mesmo que "está certo". Hoje você prova que os números estão certos.

1. Escreva um teste para cada número que o script extrai (use `pytest` no Python ou `node --test`/`vitest` no TypeScript).
2. Inclua os casos chatos: `~3.700`, `**40 tok/s**`, `68 a 73`, `5/6`.
3. Quebre o script de propósito (mude uma linha) e veja um teste falhar. Depois desfaça.

**Pronto quando:** todos os testes passam, e você consegue mostrar um teste pegando um erro de verdade.

### Dia 5: entregar

1. Abra o PR final com uma descrição escrita para gente: o que o script faz, como rodar, o que ficou de fora e o que você faria a seguir.
2. O Ian revisa como revisaria um colega da guilda. Responda a cada comentário, com um commit ou com uma explicação.

**Pronto quando:** o PR está mergeado.

## Nas horas vagas

Os cursos de **MCP** e de **AI Fluency** que o Ian já te passou.

## Se travar

Antes de pedir ajuda, escreva em duas linhas: o que você tentou e o que aconteceu. Muitas vezes a resposta aparece enquanto você escreve. Se não aparecer, manda para o Ian com essas duas linhas.


<!-- ============================================================
     COMO RODAR O SCRIPT 
     ============================================================ -->

## Como rodar o script

Precisa de Python 3 (não usa nenhuma biblioteca extra).

1. Na pasta do projeto, rode:
   `python Treino.py`
2. O script lê `lê todos os dados/RESULTADOS-*.md` e cria o `resultado.html`.
3. Abra o `resultado.html` no navegador.

### Decisões sobre os dados

- **Dois formatos de tabela:** 06/12 usa `Execuções | Passou` e 09/12 usa `5/6`. O script reconhece os dois.
- **Arquivos repetidos:** o 09/12 copia o 06/12. Cada linha de tabela é guardada uma vez só, então nada aparece duplicado.
- **Rodadas separadas:** o `qwen3.5-4b-64k-code` fez 9/9 em 06/12 (na VM, 9 execuções) e 4/6 em 09/12 (no PC host, 6 execuções, 1 travada por timeout). As condições mudaram, então as duas aparecem separadas.

### O que ficou de fora
- A velocidade de 06/12 é por configuração do 4B, e não por modelo, então aparece como "—".
- As colunas de velocidade de 09/12 estão fixas por posição no código.
- Em 09/12, o tempo médio conta só as tarefas que terminaram, e em 06/12 conta todas.
