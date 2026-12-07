# Projeto-de-bloco---AT

# Operação Sentinela: O Sistema de Vigilância Digital - Relátorio Técnico (Questão 1)

## Estratégia adotada
- A Estratégia adotada consiste na implementação de um Bloom filter como verifição preliminar, junto com o SQLite como verifição definitiva.

- O Bloom filter, estrutura de dados probalística, é um array de bits, todos começando com 0.Ele responde se um registro "talvez exista" ou se "com certeza não existe", usando pouquissíma memória. Seu tamanho (m) e o número de funções hash (k) são calculados a partir da quantidade esperada de registros e da taxa máxima de alarmes falsos que o usuário determina.

- Na inserção, para cada registro do histórico, é aplicada as k funções hash. Cada uma devolve uma posição do array, e essas posições são marcadas com 1. O registro também é salvo no SQLite.

- Na consulta, é aplicada as mesmas k funções hash ao registro consultado:
    - Se alguma das posições estiver em 0, o registro `com certeza não existe`. A consulta é dispensada e o banco não é acessado
    - Se todas estiverem em 1, o registro `possivelmente existe`. A consulta vai para o SQLite para confirmar. Se não achar, foi um `alarme falso`

- Assim, o banco só é consultado quando o filtro não consegue descartar o registro, o que deixa as consultas bem mais rápidas.

## Dimensionamento

- Os dois parametros do usuário, a quantidade esperada de registros (n) e a taxa máxima de alarmes falsos (p), definem o tamanho do array de bits (m) e o número de funções hash (k):
    - `m = −n · ln(p) / (ln 2)²`
    - `k = (m / n) · ln 2`
    - fonte: BLOOM, Burton H. Space/time trade-offs in hash coding with allowable errors. Communications of the ACM, v. 13, n. 7, p. 422–426, jul. 1970. https://dl.acm.org/doi/10.1145/362686.362692

- Taxa de alarmes falsos(p): quanto menor o p, mais bits cada registor precisa, então o array cresce e a memória aumenta. O k também sobe, o que deixa a inserção um pouco mais lenta, já que cada registro passa por mais funções hash. Em troca, há menos alarmes falsos e menos consultas desnecessárias ao banco. A memória cresce devagar, enquanto os alarmes falsos caem bastante.

- Quantidade de registros(n): o tamanho do array cresce na mesma proporção do n. Dobrar o n dobra a memória.


## Análise de complexidade

- Inserção no Bloom filter: para cada registro são calculadas k funções hash e marcadas k posições do array. Cada acesso a um bit é O(1), então a inserção custa O(k) por registro. O k depende da taxa de alarmes falsos, e não da quantidade de registros, então é uma constante e a inserção é O(1). Para os N registros do histórico, o total é O(N * k) = O(N)

- Inserção no banco: O SQLite mantém um índice em árvore B na coluna record, então cada inserção custa O(log N), e o histórico todo custa O(N log N)

- Consulta: O filtro responde em O(1), aplicando as mesmas k funções hash e olhando as posições, gerando dois casos:
    - Desconhecidos: se algum bit é 0, a consulta termina ali, em O(1), sem tocar no banco
    - Possivelmente conhecido: se todos os bits são 1, ainda é preciso confirmar no banco, que com o índice custa O(log N). Sem índice seria uma varredura de tabela inteira, O(N), que deixaria as consultas lentas.
- O custo esperado por consulta é O(1 + f*log N), onde f é a fração de consultas que chega ao banco. O custo médio fica bem perto de O(1). No pior caso, em que todas as consultas passam pelo filtro, é O(log N)

- Complexidade espacial: o filtro usa m bits, com `m = −n·ln(p)/(ln 2)²`, ou seja, O(n·log(1/p)) bits. Para um p fixo, isso é O(n), mas com uma constante pequena (poucos bits por registro, em vez de guardar o texto de cada um). O banco ocupa O(N) em disco, e esse é o custo da verificação definitiva. Na memória principal, só o filtro precisa ficar carregado.

## Resultados experimentais

- Nas três configurações foram inseridos 2.000.000 de registros e executadas 500.000 consultas, sendo cerca de metade delas de registros que não existem no histórico.

| Config. | p desejado | Bits (m) | Funções hash (k) | Memória | Dispensadas | Alarmes falsos | Taxa observada |
|---|---|---|---|---|---|---|---|
| A | 5% | 12.470.449 | 4 | 1,49 MB | 237.117 | 12.883 | 5,15% |
| B | 1% | 19.170.117 | 7 | 2,29 MB | 247.478 | 2.522 | 1,01% |
| C | 0,1% | 28.755.176 | 10 | 3,43 MB | 249.748 | 252 | 0,10% |


- A taxa observada é calculada sobre as consultas que não existem no histórico (dispensadas + alarmes falsos).

- As taxas observadas ficaram praticamente iguais às desejadas, o que mostra que o dimensionamento funciona. A pequena diferença no A vem do arredondamento de k e da aleatoriedade dos dados.

- Ao baixar o p de 5% para 0,1%, a memória passou de 1,49 MB para 3,43 MB, menos que o dobro, e os alarmes falsos caíram cerca de 50 vezes. Quase todas as consultas desconhecidas passaram a ser descartadas pelo filtro.

- A inserção da configuração C foi a mais lenta (68,6 s, contra 49,4 s e 51,1 s), por causa das 10 funções hash por registro. O tempo das consultas ficou parecido nas três (cerca de 11 s), porque as consultas de registros que existem sempre precisam ir ao banco, e esse custo domina o total.


## Discussão técnica

**Vantagens**

- **Memória baixíssima:** o filtro guarda só alguns bits por registro, em vez do texto de cada um. Com 2 milhões de registros, ficou em poucos MB, o que cabe na memória principal sem problema.
- **Resposta rápida:** a consulta custa O(1) e não depende do tamanho do histórico.
- **Sem falsos negativos:** se o filtro diz que o registro não existe, ele realmente não existe. Para segurança isso é importante, porque nenhum registro conhecido passa despercebido.
- **Alivia o banco:** a maioria das consultas desconhecidas é descartada antes de chegar ao SQLite.

**Limitações**

- Alarmes falsos: o filtro pode dizer "possivelmente conhecido" para um registro que não existe. Por isso a verificação definitiva continua necessária.
- Não apaga registros: não dá para remover um item sem bagunçar os outros. Para isso seria preciso uma variante, como o counting Bloom filter.
- Tamanho fixo: o filtro é dimensionado para um n esperado. Se entrarem muito mais registros que o previsto, a taxa de alarmes falsos passa do limite e ele precisa ser reconstruído.
- Não devolve o registro: só responde se existe ou não. Qualquer informação sobre ele vem do banco.
- Só ajuda quando muitas consultas são de desconhecidos: se quase tudo que se consulta já existe, o banco será acessado de qualquer jeito.

Quando é adequado

A solução funciona bem em sistemas de segurança em que o histórico é grande, quase só cresce e a maioria das consultas é de itens desconhecidos. Alguns exemplos:

- Checar se um endereço, e-mail ou arquivo está em uma lista de bloqueio ou de ameaças conhecidas.
- Detectar senhas vazadas ou já usadas.
- Barrar logo de início requisições de IPs ou tokens que nunca apareceram.

Já em casos em que os registros mudam ou são removidos com frequência, ou em que um alarme falso tem custo alto e não pode ser confirmado em outra base, seria melhor outra estrutura ou uma variante do filtro. 

## Arquitetura e decisões de implementação

### A solução tem três partes: o Bloom filter, que fica na memória e faz a verificação preliminar, o SQLite, que fica em disco e faz a verificação definitiva, e o script principal, que lê os arquivos e controla o fluxo. Primeiro o histórico é carregado no filtro e no banco. Depois cada consulta passa pelo filtro e só vai ao banco se ele não conseguir descartá-la.

### Double hashing e velocidade

- O Bloom filter precisa de k posições por registro. Calcular k funções hash independentes deixaria tudo mais lento, porque o custo de hash cresceria junto com o k. Com o double hashing, calculo só duas funções base, h1 e h2, e gero as outras pela fórmula (h1 + i · h2) mod m, com i de 0 a k−1.

- O hash é a parte mais cara de cada operação, e com essa técnica o custo dele fica fixo (duas chamadas), não importa se o k é 4, 7 ou 10. Só entram contas simples de soma e módulo. Isso pesa porque são 2 milhões de inserções e 500 mil consultas, cada uma repetindo o cálculo. A qualidade não piora: as taxas de alarmes falsos observadas ficaram praticamente iguais às desejadas.

### Inserção no banco em blocos

- O histórico é lido linha a linha e os registros são acumulados em um lote, que é gravado no SQLite quando enche, com um único executemany e um commit por bloco. Isso traz duas vantagens:

- Memória: o arquivo nunca é carregado inteiro. Só o lote atual fica na memória, e depois ele é esvaziado, então o consumo não cresce com o tamanho do histórico.
Velocidade: um commit força uma escrita em disco. Fazer um por registro seriam 2 milhões de escritas. Com blocos de 1% da quantidade esperada, são cerca de 100.

### Outras decisões

- Cálculo automático de m e k: o usuário informa só a quantidade esperada de registros e a taxa máxima de alarmes falsos, e o resto sai das fórmulas. Nenhum valor fica fixo no código, e cada configuração é testada só mudando a entrada.
bitarray para o array de bits: cada posição ocupa 1 bit de verdade. Uma lista ou bytearray gastaria no mínimo 8 vezes mais memória.
- Índice na coluna do registro: a tabela usa o registro como chave primária, então a verificação definitiva custa O(log N) em vez de varrer a tabela inteira. A falta desse índice era o que deixava as consultas lentas.
- Banco recriado a cada execução: o sentinela.db antigo é apagado antes da inserção. Assim, dados de execuções anteriores não se misturam com os da atual e as configurações ficam comparáveis.
- Consultas em dois arquivos: o que o filtro descartou vai para definitivamente_desconhecido.txt, e o que precisou de confirmação vai para possivelmente_conhecido.txt, com o resultado do banco. Isso deixa o comportamento fácil de auditar.
- Resultados por configuração: cada execução grava seu resumo em uma pasta própria, com memória, tempos, contadores e taxa de alarmes falsos. Os tempos são medidos com time.perf_counter(), separando inserção e consultas.
- Taxa de alarmes falsos: calculada só sobre as consultas que realmente não existem no histórico (dispensadas + alarmes falsos). 

# Operação Conecta Brasil (Questão 2)

Implementação em Python 3 para planejar a interligação de municípios por fibra óptica com o menor custo total possível, usando **Algoritmo de Kruskal**, **Min-Heap (`heapq`)** e **Union-Find** próprio.

## Arquivos do projeto

- `union_find.py`: estrutura Union-Find com *path halving* iterativo e *união por ranque*.
- `kruskal.py`: leitura do `rede.txt`, tratamento de laços/duplicatas, Kruskal com Min-Heap, geração do `historico.txt` e relatório no terminal.
- `main.py`: interface de linha de comando para executar arquivos de rede e fazer consultas de conectividade.
- `gerador.py`: geração automática dos cenários experimentais (A, B, C e rede desconectada).
- `benchmark.py`: execução dos cenários com medição de tempo e pico de memória.
- `test_conecta_brasil.py`: testes automatizados (`unittest`).
- `rede.txt`: exemplo do enunciado (7 municípios e 11 conexões).

## Requisitos

Python 3.10 ou superior. Não utiliza bibliotecas externas.

## Como executar

Entre na pasta `conecta_brasil`:

```bash
cd conecta_brasil
```

### Rodar uma rede

```bash
python main.py rede.txt
```

Opções disponíveis:

- `--historico arquivo.txt`: define o caminho do arquivo de histórico (padrão: `historico.txt`).
- `--resumo`: não imprime a lista completa de conexões selecionadas (útil em redes grandes).
- `--metricas`: mostra o tempo de execução e o pico de memória RAM.
- `--consultar A B`: verifica se os municípios `A` e `B` estão conectados na rede escolhida.
- `--interativo`: abre um loop no terminal para consultar vários pares de municípios.

Exemplo:

```bash
python main.py rede.txt --metricas --consultar 1 7
```

### Rodar os testes automatizados

```bash
python -m unittest test_conecta_brasil.py -v
```

### Rodar os experimentos (cenários A, B, C e desconectado)

```bash
python benchmark.py
```

## Resultados do benchmark

| Cenário | N | M | Tempo (s) | Memória (MB) | Selecionadas | Descartadas | Custo Final | Situação |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| A — Pequena rede | 100 | 500 | 0,0122 | 0,20 | 99 | 401 | 13.436 | Conectada |
| B — Rede regional | 5.000 | 25.000 | 0,2655 | 6,53 | 4.999 | 20.001 | 614.868 | Conectada |
| C — Rede nacional | 50.000 | 250.000 | 3,0697 | 63,35 | 49.999 | 200.001 | 6.058.623 | Conectada |
| D — Desconectada | 300 | 600 | 0,0116 | 0,21 | 295 | 305 | 82.591 | Inviável (5 grupos) |
