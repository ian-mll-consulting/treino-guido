# Benchmark do Qwen3.5 4B no OpenCode (06/12/2026)

PC host: RTX 4060 8 GB, Ryzen 7 5700X, 64 GB de RAM, Ollama 0.40.21. OpenCode v2.4.4 na VM `agentic-dev`.

**Ressalva:** o Ian estava usando o PC durante o benchmark. A velocidade (só GPU) quase não muda com isso, mas os tempos das tarefas no OpenCode têm ruído. As amostras são pequenas (6 a 9 execuções por config).

## Resultado e config aplicada

- **Modelo padrão do OpenCode:** `qwen3.5-4b-64k-code:latest` (contexto de 64k e parâmetros de amostragem de código recomendados pela Qwen: temperature 0.6, top_p 0.95, top_k 20, min_p 0, presence_penalty 0).
- **Servidor:** perfil `fundo` do comando `ollama-perfil` (em `D:\Desenvolvimento\utils`): cache KV q8_0, flash attention, até 2 modelos (o do OpenCode na GPU e a recepcionista na CPU), 1 conversa por modelo, 1,5 GB de VRAM reservados para o Windows e descarga depois de 10 min parado. `ollama-perfil maximo` mantém o modelo carregado por 2 h e não reserva VRAM.

## Velocidade (`speed_bench.py`, no host)

Prompt de ~9,5k tokens (o tamanho do prompt de sistema do OpenCode) e 400 tokens de resposta, sem thinking.

| Config | VRAM do modelo | Onde roda | Leitura (tok/s) | Geração (tok/s) |
|---|---|---|---|---|
| 16k, cache f16 (antes) | 4,1 GB | 100% GPU | ~3.700 | 69 |
| 32k, f16 | 4,6 GB | 100% GPU | ~3.700 | 69 |
| 64k, f16 | 5,6 GB | 100% GPU | ~3.700 | 69 |
| 96k, f16 | 6,2 GB | 20% CPU | 2.700 | **34** |
| 128k, f16 | 6,1 GB | 35% CPU | 2.100 | **18** |
| 64k, q8_0 | 4,9 GB | 100% GPU | ~3.700 | 70 |
| 96k, q8_0 | 5,6 GB | 100% GPU | 3.500 | 70 |
| 128k, q8_0 | 6,2 GB | 12% CPU | 3.300 | 63 |
| **64k, q8_0, perfil fundo (aplicado)** | 4,9 GB | 100% GPU | ~3.700 | 73 |

Leitura: enquanto o modelo cabe inteiro na GPU, o contexto não custa velocidade. O Qwen3.5 é híbrido (a maioria das camadas não guarda cache KV), então o contexto é barato. O cache q8_0 deixa caber até 96k na GPU. A flash attention já ligava sozinha (`auto`).

O OpenCode manda ~9,3k tokens só de prompt de sistema e ferramentas. Com 16k sobravam ~7k para o trabalho; com 64k sobram ~55k.

## Tarefas no OpenCode (`quality_bench.sh`, na VM)

Três tarefas, cada uma num diretório limpo, verificadas por um script: criar `fizzbuzz.py`, corrigir dois bugs em `stats.py` sem mudar o teste e editar `config.json` + acrescentar uma função em `app.py`.

| Modelo | Execuções | Passou | Tempo médio |
|---|---|---|---|
| `qwen3.5-4b-16k` (antes: 16k, temperature 1, presence_penalty 1.5) | 6 | 6 | 131 s |
| `qwen3.5-4b-64k` (64k, mesmos parâmetros do anterior) | 6 | 4 | 109 s |
| `qwen3.5-4b-64k-code` (64k, parâmetros de código) | 9 | 9 | 127 s |

As duas falhas do `qwen3.5-4b-64k`: uma correção errada da mediana (o modelo não rodou o teste) e uma edição que falhou três vezes enquanto o modelo dizia que tinha feito. Com uma amostra deste tamanho, a diferença entre o 16k e o 64k-code não é significativa. O ganho do 64k-code é a folga de contexto para sessões longas, sem perder acerto nem velocidade.

## Problema encontrado: troca de modelo trava o Ollama

Na troca entre duas variantes do mesmo modelo, o Ollama 0.40.21 deixou a anterior em "Stopping..." e não carregou a nova. As requisições do OpenCode ficaram 4m50s sem resposta e deram erro 500, até o Ollama ser reiniciado. Por isso o perfil usa `OLLAMA_MAX_LOADED_MODELS=1` e `OLLAMA_LOAD_TIMEOUT=2m`, e a variante `qwen3.5-4b-64k` foi apagada. Se acontecer de novo: `ollama-perfil fundo` reinicia o Ollama.

## Como repetir

```bash
# na VM (as tarefas): reps e modelos
~/opencode-setup/bench/quality_bench.sh 2 qwen3.5-4b-64k-code:latest
```

```powershell
# no PC (a velocidade): copie speed_bench.py para o Windows e rode
python speed_bench.py qwen3.5-4b-64k-code 65536 "rotulo" 2
```

Os resultados brutos estão em `results_speed.jsonl` e `results_quality.jsonl`, e os Modelfiles em `Modelfile.*`.


# Recepcionista: tool calling em paralelo com o OpenCode (06/12/2026)

Objetivo: um agente que conversa com o Ian e delega tarefas (coordenador, arquiteto, dev), rodando ao mesmo tempo que o OpenCode, sem deixar o PC inutilizável.

Teste (`tool_bench.py`, no host): 16 casos com 4 ferramentas (`delegar_tarefa`, `status_tarefas`, `agendar_lembrete`, `buscar_conceito`). O teste confere se o modelo escolhe a ferramenta certa, se os argumentos são válidos (obrigatórios e enums), se o agente/prioridade/data estão certos e, em 6 casos de conversa simples, se ele **não** chama ferramenta. Contexto de 8k para os pequenos, temperatura 0,2.

## Acerto (sem carga)

| Modelo | Tamanho | Thinking | Acerto | Latência mediana |
|---|---|---|---|---|
| `qwen3.5-4b-*-code` (o do OpenCode) | 3,3 GB | não | **16/16** | 0,6 s |
| `qwen3:1.7b` | 1,4 GB | sim | 28/32 a 15/16 (88 a 94%) | 1,3 s |
| `qwen3.5:0.8b` | 1,3 GB | sim | 12/16 (75%) | 0,7 s |
| `qwen3:1.7b` | 1,4 GB | não | 22/32 (69%) | 0,25 s |
| `granite4:350m` | 0,7 GB | não | 18/32 (56%) | 0,2 s |
| `qwen3.5:0.8b` | 1,3 GB | não | 16/32 (50%) | 0,35 s |
| `functiongemma:270m` | 0,3 GB | não | 12/32 (38%) | 0,1 s |
| `qwen3:0.6b` | 0,5 GB | não | 12/32 (38%) | 0,1 s |
| `llama3.2:1b` | 1,3 GB | não | 7/32 (22%) | 1,0 s |

Erros típicos dos pequenos: não chamar ferramenta nenhuma, mandar para o agente errado (bug urgente para o arquiteto), errar a data do lembrete ("amanhã" virando hoje), devolver o próprio schema como argumento e chamar ferramenta em "Bom dia!".

## Em paralelo, com o OpenCode gerando (carga de ~9,5k tokens de prompt + 800 de resposta em loop)

| Cenário | VRAM | Acerto | Latência da recepcionista | Velocidade do OpenCode |
|---|---|---|---|---|
| A. 4B 64k + `qwen3:1.7b` (thinking) | 7,5 de 8,2 GB | 14/16 | 3,3 s | cai para ~33 tok/s enquanto os dois geram |
| B. 4B 64k, 2 conversas | 6,6 GB, **11% na CPU** | 15/16 | 0,8 s | ~65 tok/s |
| C. 4B 32k, 2 conversas (descartado: corta o contexto do OpenCode) | **4,5 GB, 100% GPU** | **16/16** | **0,9 s** | ~73 tok/s (cai para ~58 só enquanto os dois geram) |
| **D. 4B 64k na GPU + `qwen3:1.7b` na CPU, sem thinking (aplicado)** | 4,5 GB, nada a mais | 41/48 (85%) | 1,4 s | 68 a 73 tok/s |

**C foi descartado** pelo Ian, porque corta o contexto do OpenCode pela metade. Ficou valendo o cenário D, abaixo.

Ressalva: o PC estava em uso durante os testes, e as amostras são de 16 a 32 casos por modelo.

## D. Recepcionista na CPU (aplicado)

`qwen3-1.7b-recepcao`: o `qwen3:1.7b` com `num_gpu 0` (só CPU), `num_thread 6`, contexto de 8k e temperatura 0,2 (`Modelfile.recepcao`). Use **sem thinking** (`"think": false` na chamada): na CPU, com thinking, o acerto é o mesmo e a latência sobe para 9,5 s.

| Medida | Resultado |
|---|---|
| Acerto, com o OpenCode gerando | 41/48 (85%); sem carga, 14/16 |
| Latência | mediana 1,4 s, p90 3,0 s |
| OpenCode enquanto a recepcionista responde | 68 a 73 tok/s (antes, 73) e continua com 64k, 100% na GPU |
| VRAM | nenhuma a mais (5,8 GB usados no total) |
| CPU | ~30% do PC (≈5 dos 16 threads) só enquanto responde; parada, zero. Teto de 6 threads |
| RAM | 2 GB |

Os erros que sobram são de conteúdo, não de formato: lembrete de "segunda" marcado para a segunda errada, bug "urgente" sem `prioridade: alta` e um pedido ao dev respondido sem chamar ferramenta. **O validador de schema não pegou nenhum** (0 de 7), então quem cobre esses ~15% é a confirmação do Ian antes de executar. Duas mudanças na ferramenta reduzem esses erros sem trocar de modelo:

- `quando` em linguagem natural ("segunda 14:30") e o código converte para a data; o modelo erra a conta da data, não a intenção.
- `prioridade` obrigatória no `delegar_tarefa`, para o modelo ter que decidir.

Na confirmação, mostrar o agente, a prioridade e a data já convertida, para o Ian bater o olho.