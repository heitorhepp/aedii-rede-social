# Relatório — Atividade Final de AED II: Rede Social

**Aluno:** Heitor Barbosa Hepp
**Linguagem:** Python 3 (pasta `py/`)

Como rodar:

```
python py/main.py            # abre o menu numerado
python py/main.py ajuda      # mostra os comandos da API
```

---

## 1. O que foi feito

Todas as funcionalidades pedidas estão implementadas e funcionando com os dados fornecidos:

| Item | Comando | Estrutura usada | Situação |
|---|---|---|---|
| 3.1 | BUSCAR @usuario | Tabela hash própria (encadeamento) | Completo |
| 3.2 | SUGERIR @usuario quantidade | Grafo (lista de adjacência) + heap própria | Completo |
| 3.3 | COMUNIDADES | Grafo não dirigido + BFS própria + heap | Completo |
| 3.4 | POSTS_ENTRE data1 data2 | Árvore AVL própria, com as 4 rotações | Completo |
| 3.5 | TOP_SEGUIDOS quantidade / TOP_CURTIDOS quantidade | Heap de máximo própria | Completo |
| 3.6 | RANKING [@usuario] | Merge Sort próprio | Completo |
| 3.7 | API pela linha de comando (bônus) | Usa as mesmas estruturas | Completo |

Não ficou nada incompleto. Também não usei nenhuma estrutura proibida (`dict`, `set`, `heapq`, `sorted()`, `list.sort()`, `bisect`, `collections`) nem biblioteca externa. Usei só listas, classes e strings. Os arquivos CSV não foram alterados.

O programa tem dois jeitos de usar:
- **Menu numerado (0 a 7):** o README dizia que podia ser menu, e achei mais fácil de usar do que digitar o comando inteiro.
- **API:** quando o programa é chamado com argumentos, roda um comando só e termina (mais detalhes na seção 6).

---

## 2. Como foi feito (organização do código)

Separei cada estrutura no seu próprio arquivo, para não ficar tudo misturado no `main.py`:

| Arquivo | O que faz |
|---|---|
| `aedlib.py` | Biblioteca base que já veio no repositório. Lê os três CSVs. Não mexi nele. |
| `main.py` | Ponto de entrada. Carrega os dados, monta as estruturas e abre o menu, ou roda a API se vier algum comando. |
| `modelos.py` | Classes `Usuario` e `Post`, que guardam os dados de cada linha dos CSVs. |
| `tabela_hash.py` | `TabelaDispersaSocial`: a tabela hash usada no BUSCAR. |
| `grafo.py` | `GrafoSocial`: o grafo com lista de adjacência e a BFS. |
| `heap.py` | `MonteSocial`: a heap de máximo. |
| `avl.py` | `NoArvoreSocial` e `ArvoreAVLSocial`: a árvore AVL com rotações e busca por intervalo. |
| `ordenar.py` | `OrdenadorSocial`: o Merge Sort do ranking. |
| `dados.py` | Pega as linhas dos CSVs e monta tudo de uma vez: hash, os dois grafos, a AVL e as listas por id. |
| `comandos.py` | Uma função para cada comando (buscar, sugerir, etc.). Aqui fica a lógica de cada comando. |
| `saida_json.py` | Monta a saída em JSON, usada só pela API com `--json`. |
| `api.py` | Lê os argumentos da linha de comando e chama o comando certo. |

Os nomes seguem as convenções obrigatórias do cabeçalho do `aedlib.py` (padrão aedlib 2.6): classes com os nomes reservados, funções com `social_` e docstrings com `[SOCIAL-26]`.

As estruturas são montadas **uma vez só**, quando o programa abre (`dados.py`). Nesse momento também já é calculado quantos seguidores, quantos seguindo, quantos posts e quantas curtidas cada usuário tem. Assim os comandos não precisam recontar nada a cada chamada.

---

## 3. Escolhas tomadas e por quê

### Tabela hash (BUSCAR)
- **Função de hash:** polinomial. Para cada letra do `@usuario`, faço `valor = (valor * 31 + código da letra) % tamanho`. Multiplicar por 31 faz a posição da letra importar. Se eu só somasse os códigos, `@ab` e `@ba` cairiam no mesmo lugar.
- **Colisões:** encadeamento separado. Cada posição da tabela é uma lista de pares `[chave, valor]`. Se duas chaves caem na mesma posição, elas ficam juntas na mesma lista. Achei mais simples que endereçamento aberto, e a remoção não é necessária aqui.
- **Tamanho:** 4001. É um número primo (primo espalha melhor os valores do `%`) e fica perto do dobro de 2000 usuários. Com isso o fator de carga fica em torno de 0,5 e as listas ficam bem curtas.

### Grafo (SUGERIR e COMUNIDADES)
- **Representação:** lista de adjacência, como foi recomendado. É uma lista em que a posição `i` guarda a lista de ids que o usuário `i` segue. Uma matriz de adjacência teria 2000 × 2000 = 4 milhões de posições, quase todas vazias, já que são só 15.000 conexões.
- **Dois grafos:** o SUGERIR precisa da direção (quem segue quem), então uso um grafo dirigido. O COMUNIDADES trata "seguir" como ligação dos dois lados, então montei um segundo grafo em que cada conexão entra nos dois sentidos.
- **BFS:** a da aula usava `deque` e `set`, que são proibidos. Adaptei e agora a fila é uma lista comum com um índice `frente` que anda para a frente (em vez de tirar o primeiro elemento, que seria O(n)), e os visitados ficam numa lista de `True`/`False` indexada pelo id.
- **Usuários isolados:** um componente com 1 usuário só conta como isolado. Na lista de comunidades mostro só os grupos com 2 ou mais pessoas.

### SUGERIR
Para cada pessoa que o usuário segue, o algoritmo olha quem *ela* segue e soma 1 no contador desse candidato. O contador é uma lista indexada pelo id. No fim, o algoritmo zera o próprio usuário e quem ele já segue, coloca os candidatos na heap e tira só a quantidade pedida.

### Árvore AVL (POSTS_ENTRE)
- **Por que AVL e não uma lista ordenada?** Para manter uma lista ordenada, cada inserção precisa empurrar elementos para abrir espaço, o que custa O(n). Com 20.000 posts isso vira O(n²) só para montar. Na AVL cada inserção é O(log n), e a árvore nunca fica torta, porque se balanceia sozinha com as rotações.
- **Chave:** a data, como texto `AAAA-MM-DD`. Nesse formato, comparar os textos dá a mesma ordem que comparar as datas.
- **Datas repetidas:** muitos posts têm a mesma data. Por isso cada nó guarda uma data e a lista de posts daquele dia, em vez de um nó por post. A árvore fica menor.
- **Rotações:** os 4 casos vistos em aula (LL, RR, LR e RL). Testei com inserções em ordem crescente, decrescente e aleatória e conferi que a altura e o balanceamento ficam certos.
- **Busca por intervalo:** ela não percorre a árvore toda. Se a data do nó é menor que o início do intervalo, não desce para a esquerda, porque lá só tem datas menores. Se é maior que o fim, não desce para a direita. Como o percurso é em ordem (esquerda, nó, direita), os posts já saem em ordem cronológica.
- **Datas invertidas:** se a primeira data vier depois da segunda, as duas são trocadas e o programa avisa.

### Heap (TOP_SEGUIDOS, TOP_CURTIDOS, SUGERIR, COMUNIDADES)
- **Heap de máximo.** O que se quer são os maiores (mais seguidores, mais curtidas, mais conexões em comum), e na heap de máximo o maior fica sempre na raiz. Coloco todos os itens e removo só a quantidade pedida, e eles já saem do maior para o menor, sem precisar inverter nada no final.
- Uma heap de mínimo guardando só a quantidade pedida também funcionaria e gastaria um pouco menos, mas no final eu teria que inverter a ordem. Preferi a de máximo por ser mais direta de entender.
- **Empate:** cada item é `[valor, id]`. Se dois itens têm o mesmo valor, vem antes o de menor id. Assim o resultado é sempre o mesmo, não depende da ordem de inserção.
- **Quantidade maior que o total:** o laço para quando a heap esvazia, então devolve todos os que existem, sem dar erro.

### Ordenação (RANKING)
- **Merge Sort.** É sempre O(n log n), até no pior caso. O Quick Sort pode cair para O(n²) dependendo do pivô. O Heap Sort também seria O(n log n), mas como já usei heap no resto do trabalho, quis usar um algoritmo diferente aqui.
- **Engajamento:** `seguidores × 2 + soma das curtidas dos posts`, como é pedido no enunciado.
- **Desempate:** cada item é `[engajamento, @usuario, id]`. A comparação olha primeiro o engajamento (maior vem antes) e, se empatar, a ordem alfabética do `@usuario`.
- O `@usuario` no RANKING é opcional. Se for informado, a posição dele é procurada na lista já ordenada.

---

## 4. Complexidade de cada comando

Contando só o comando em si. As estruturas são montadas uma vez quando o programa abre.

| Comando | Complexidade | Justificativa |
|---|---|---|
| BUSCAR | O(1) em média | Calcula o hash (tamanho do @, que é pequeno) e olha uma lista que tem em média menos de 1 item. No pior caso, com todas as chaves na mesma posição, seria O(n). |
| SUGERIR | O(n log n) | Contar os candidatos passa pelos seguidos e pelos seguidos deles: O(n), com n = usuários + conexões. Depois a heap com os candidatos: O(n log n). |
| COMUNIDADES | O(n log n) | A BFS visita cada usuário e cada conexão uma vez: O(n), com n = usuários + conexões. Ordenar os tamanhos dos grupos pela heap: O(n log n). |
| POSTS_ENTRE | O(log n) + 1 passo por post encontrado | Desce só pelos ramos que podem ter datas do intervalo. Como a árvore é balanceada, a altura é O(log n). Depois, cada post encontrado é listado uma vez. |
| TOP_SEGUIDOS / TOP_CURTIDOS | O(n log n) | Inserir os n itens na heap custa O(log n) cada, e remover os primeiros também. |
| RANKING | O(n log n) | Merge Sort em cima dos 2000 usuários. Achar a posição do usuário informado é uma passada a mais, O(n). |

Na prática tudo responde na hora. Mesmo o POSTS_ENTRE de um mês inteiro sai instantâneo.

---

## 5. Testes feitos manualmente

Rodei os comandos pelo menu e pela API. Abaixo estão as saídas que obtive, pela API, que é mais fácil de copiar. O número entre colchetes é o código de saída.

### BUSCAR
```
> python py/main.py buscar @henrique_nascimento

Nome: Henrique Nascimento
Usuário: @henrique_nascimento
Data de cadastro: 2022-10-26
Seguindo: 10
Seguidores: 12
Posts: 8
[0]
```
**Usuário inexistente:**
```
> python py/main.py buscar @naoexiste

Usuário não encontrado: @naoexiste
[1]
```

### SUGERIR
```
> python py/main.py sugerir @henrique_nascimento 3

Sugestões para @henrique_nascimento
1. Mateus Pereira (@mateus_pereira2) - 2 em comum
2. Sofia Freitas (@sofia_freitas) - 2 em comum
3. Vinícius Silva (@vinicius_silva2) - 2 em comum
```
**Quantidade maior que o número de candidatos:** pedi 999 e vieram os 65 que existem, sem erro:
```
> python py/main.py sugerir @henrique_nascimento 999

...
64. Isabela Cardoso (@isabela_cardoso2) - 1 em comum
65. Henrique Ramos (@henrique_ramos3) - 1 em comum
```
**Usuário isolado** (não segue ninguém):
```
> python py/main.py sugerir @mariana_gomes 5

Nenhuma sugestão para @mariana_gomes
```
Também conferi que o próprio usuário e quem ele já segue nunca aparecem na lista.

### COMUNIDADES
```
> python py/main.py comunidades

Componentes conexos: 76
Comunidades (2 ou mais usuários): 18
1. 930 usuários
2. 620 usuários
3. 310 usuários
4. 8 usuários
...
Usuários isolados: 58
```
Conferindo: 18 comunidades + 58 isolados = 76 componentes. Somando o tamanho de todos os grupos com os isolados, dá exatamente 2000 usuários.

### POSTS_ENTRE
```
> python py/main.py posts-entre 2025-03-01 2025-03-31

(lista os posts, um por linha: data | autor | curtidas | texto)
Posts encontrados entre 2025-03-01 e 2025-03-31: 922
```
**Datas invertidas:** troca a ordem, avisa e dá o mesmo resultado:
```
> python py/main.py posts-entre 2025-03-31 2025-03-01
As datas estavam invertidas, então troquei a ordem.
Posts encontrados entre 2025-03-01 e 2025-03-31: 922
```
**Intervalo sem posts:**
```
> python py/main.py posts-entre 2010-01-01 2010-12-31

Posts encontrados entre 2010-01-01 e 2010-12-31: 0
```
**Data que não existe** (30 de fevereiro). Data sem os traços (`20250301`) dá o mesmo erro:
```
> python py/main.py posts-entre 2025-02-30 2025-03-01

Data inválida. Use o formato AAAA-MM-DD, por exemplo 2025-03-01
[1]
```

### TOP_SEGUIDOS e TOP_CURTIDOS
```
> python py/main.py top-seguidos 3

1. Nicolas Mendes (@nicolas_mendes) - 110 seguidores
2. Renata Pinto (@renata_pinto) - 109 seguidores
3. Mariana Costa (@mariana_costa) - 109 seguidores
```
```
> python py/main.py top-curtidos 3

1. 2988 curtidas | 2025-06-16 | @zeca_pinto | De jogo de fim viagem livro café bom árvore cansado estruturas
2. 1274 curtidas | 2025-01-17 | @ursula_martins | Sol café finalmente ontem sabe algoritmo ruim
3. 789 curtidas | 2026-06-03 | @renata_souza2 | Dados viagem algoritmo academia
```
**Quantidade maior que o total:** `top-curtidos 999999` devolve os 20.000 posts, sem erro.
**Quantidade inválida** (zero ou negativo dá "A quantidade precisa ser maior que zero"):
```
> python py/main.py top-curtidos abc

A quantidade precisa ser um número inteiro: abc
[1]
```

### RANKING
```
> python py/main.py ranking @henrique_nascimento --limite 3

Ranking de engajamento (3 primeiros):
1. Zeca Pinto (@zeca_pinto) - engajamento 3012 (7 seguidores, 2998 curtidas)
2. Úrsula Martins (@ursula_martins) - engajamento 1301 (5 seguidores, 1291 curtidas)
3. Renata Souza (@renata_souza2) - engajamento 939 (7 seguidores, 925 curtidas)
@henrique_nascimento está na posição 927 de 2000, com engajamento 30
```
Conferindo a fórmula no primeiro lugar: 7 × 2 + 2998 = 3012. Sem `--limite`, mostra os 20 primeiros.

### Menu
Pelo menu testei as 7 opções, uma opção inválida ("Opção inválida. Digite um número de 0 a 7.") e o fim da entrada (Ctrl+Z), que fecha o programa sem erro.

---

## 6. Bônus: API pela linha de comando

### Como usar
```
python py/main.py <comando> [parâmetros] [--json]
```

| Comando | Parâmetros | O que faz | Exemplo |
|---|---|---|---|
| `buscar` | @usuario | Dados do usuário | `python py/main.py buscar @henrique_nascimento` |
| `sugerir` | @usuario quantidade | Sugestões de quem seguir | `python py/main.py sugerir @henrique_nascimento 5` |
| `comunidades` | — | Comunidades e isolados | `python py/main.py comunidades` |
| `posts-entre` | data1 data2 | Posts entre as datas (incluídas) | `python py/main.py posts-entre 2025-03-01 2025-03-31` |
| `top-seguidos` | quantidade | Usuários com mais seguidores | `python py/main.py top-seguidos 10` |
| `top-curtidos` | quantidade | Posts com mais curtidas | `python py/main.py top-curtidos 10` |
| `ranking` | [@usuario] [--limite N] | Ranking de engajamento (20 se não passar `--limite`) | `python py/main.py ranking @henrique_nascimento --limite 10` |
| `ajuda` | — | Lista os comandos com exemplos | `python py/main.py ajuda` |

- **`--json`** pode ir em qualquer comando e troca o texto por JSON válido.
- **Maiúsculas:** o nome do comando pode ser digitado em maiúsculas ou minúsculas.
- **PowerShell:** um `@` sem aspas some, porque o PowerShell entende o `@` como outra coisa. Por isso o @usuario pode ir entre aspas (`'@ana'`) ou sem o @ (`ana`), e a API coloca o @ que faltou.

### Exemplos com JSON
```
> python py/main.py top-seguidos 3 --json

[{"posicao": 1, "nome": "Nicolas Mendes", "usuario": "@nicolas_mendes", "seguidores": 110}, {"posicao": 2, "nome": "Renata Pinto", "usuario": "@renata_pinto", "seguidores": 109}, {"posicao": 3, "nome": "Mariana Costa", "usuario": "@mariana_costa", "seguidores": 109}]
```
```
> python py/main.py sugerir @henrique_nascimento 2 --json

{"usuario": "@henrique_nascimento", "sugestoes": [{"posicao": 1, "nome": "Mateus Pereira", "usuario": "@mateus_pereira2", "em_comum": 2}, {"posicao": 2, "nome": "Sofia Freitas", "usuario": "@sofia_freitas", "em_comum": 2}]}
```
```
> python py/main.py comunidades --json

{"componentes": 76, "comunidades": [930, 620, 310, 8, 8, 8, 7, 6, 6, 6, 5, 5, 4, 4, 4, 4, 4, 3], "isolados": 58}
```
Como `dict` é proibido, não dava para usar `json.dumps` num dicionário. Montei o JSON como texto em `saida_json.py`, juntando os pedaços. O `json.dumps` só é usado em strings soltas, para colocar as aspas e tratar acentos e caracteres especiais dos textos dos posts. Conferi que a saída é JSON válido lendo de volta com `json.loads` em todos os comandos.

### Erros
- As mensagens de erro vão para a saída de erro (stderr). Assim, se alguém salvar o resultado em arquivo (`> saida.json`), o JSON não sai misturado com mensagem de erro.
- O código de saída é **0 quando dá certo** e **1 quando dá erro**.

Exemplo de comando inválido, que mostra a ajuda:
```
> python py/main.py xpto

Comando inválido: xpto
Uso: python py/main.py <comando> [parâmetros] [--json]
...(mostra a ajuda inteira)
[1]
```

### Como separei as estruturas da interface
O código ficou em três camadas:

1. **Estruturas** (`tabela_hash.py`, `grafo.py`, `heap.py`, `avl.py`, `ordenar.py`): não sabem nada de menu nem de terminal, só guardam e buscam dados.
2. **Comandos** (`comandos.py`): uma função por comando, que usa as estruturas e mostra o resultado em texto. Se pedirem JSON, passa o resultado para o `saida_json.py`.
3. **Interfaces** (`main.py` com o menu, e `api.py` com a linha de comando): só leem o que o usuário digitou e chamam a função do comando.

O menu e a API chamam **as mesmas funções** de `comandos.py`, passando os parâmetros no mesmo formato (uma lista como `["sugerir", "@ana", "5"]`). Então a API não tem nenhuma estrutura ou lógica nova: ela só é outra porta de entrada para o mesmo código.