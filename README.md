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

## 1. Modelagem do Problema

O problema da Operação Conecta Brasil consiste em interligar todos os municípios de uma região com o menor investimento total possível em fibra óptica, sem construir enlaces redundantes e identificando quando a conectividade completa não é alcançável. Computacionalmente, esse cenário corresponde a um grafo não direcionado e ponderado $G=(V,E)$ no qual o conjunto de vértices $V$ representa os $N$ municípios (numerados de $1$ até $N$) e o conjunto de arestas $E$ representa as $M$ ligações físicas possíveis, cada uma associada a um custo inteiro positivo $C$.

Na leitura do arquivo `rede.txt` (função `carregar_rede` em `kruskal.py`), o programa aplica o tratamento dos casos de borda antes de montar a estrutura de seleção. Ligações de um município para ele próprio (`a == b`) são ignoradas na montagem do grafo, mantendo-se o seu valor apenas na soma global dos custos listados no arquivo. Como as conexões são bidirecionais, os pares $(u, v)$ e $(v, u)$ representam a mesma ligação física. Por isso, cada par lido é normalizado para `(min(a, b), max(a, b))` em um dicionário auxiliar `melhores`, preservando sempre a opção de menor custo quando existem arestas duplicadas ou alternativas entre as mesmas duas cidades.

## 2. Estratégia de Seleção das Conexões

Para selecionar o subconjunto de ligações de menor custo que conecta todos os municípios sem formar ciclos, o sistema utiliza o **Algoritmo de Kruskal** operando sobre uma **Min-Heap** (módulo padrão `heapq`). As conexões válidas são convertidas em tuplas no formato `(custo, u, v)`, colocando o peso na primeira posição para que as comparações da heap sejam feitas diretamente pelo custo sem a necessidade de funções auxiliares ou objetos pesados.

Na função `executar_kruskal`, a lista de conexões é transformada em uma Min-Heap *in-place* por meio de `heapq.heapify`. A cada passo, o algoritmo remove a ligação mais barata disponível no topo com `heapq.heappop` e consulta a estrutura de grupos para verificar se os dois municípios já estão conectados. Se estiverem em grupos distintos, a conexão é incorporada à rede, os grupos são consolidados e o passo é registrado para geração do arquivo `historico.txt`. Caso contrário, a conexão é descartada para evitar circuitos fechados.

A escolha gulosa do Kruskal produz sempre uma **Árvore Geradora Mínima (MST)** em razão da propriedade do corte: dada qualquer divisão dos vértices em dois conjuntos separados, a aresta mais barata que cruza essa divisão pertence necessariamente a alguma árvore geradora de custo mínimo. Como o algoritmo analisa as ligações em ordem crescente de custo e rejeita qualquer aresta interna a um mesmo componente, o custo total final é ótimo. O laço também utiliza parada antecipada: assim que o número de grupos restantes chega a $1$, a busca é encerrada imediatamente sem extrair o restante das arestas da heap.

## 3. Gerenciamento da Conectividade (Union-Find)

O controle de quais municípios já possuem comunicação entre si foi implementado do zero na classe `UnionFind` (`union_find.py`). Os grupos são representados como uma floresta de árvores disjuntas armazenada em dois vetores de tamanho $N+1$ (permitindo indexar cada município diretamente pelo seu identificador de $1$ até $N$): o vetor `pai`, que indica o nó superior de cada município na árvore, e o vetor `ranque`, que estima a altura de cada subárvore. Um contador inteiro `grupos` inicia em $N$ e diminui em $1$ a cada consolidação bem-sucedida.

A classe oferece operações independentes para cada responsabilidade exigida pelo sistema. O método `find(x)` localiza a raiz (líder) do grupo ao qual o município `x` pertence. O método `union(a, b)` compara as raízes de `a` e `b`; se forem iguais, retorna `False` e impede a formação de ciclo; se forem diferentes, une os dois grupos e retorna `True`. Ao término do Kruskal, o estado final da estrutura reflete exatamente as conexões escolhidas, permitindo que `conectados(a, b)` responda consultas de conectividade sem percorrer o grafo novamente, e que `obter_grupos()` agrupe os municípios por raiz para listar as regiões isoladas quando o projeto for inviável.

## 4. Otimizações Implementadas

Sem balanceamento, sucessivas operações de união podem gerar árvores degeneradas com altura linear $O(N)$, o que tornaria as consultas lentas em redes grandes. Para manter o desempenho estável mesmo com dezenas de milhares de municípios ou milhões de iterações, foram adotadas três medidas principais:

- **Path halving iterativo no `find`:** durante a subida até a raiz, cada nó visitado passa a apontar diretamente para o seu avô (`pai[x] = pai[pai[x]]`). Como a implementação usa um laço `while` simples em vez de recursão, evita-se o risco de estouro do limite de recursão do Python (`RecursionError`) e reduz-se o número de saltos em consultas futuras.
- **União por ranque no `union`:** ao consolidar dois grupos, a raiz de menor ranque é sempre conectada sob a raiz de maior ranque, incrementando o ranque apenas quando ambas possuem a mesma altura. Isso impede o crescimento descontrolado da profundidade das árvores.
- **Min-Heap com parada antecipada:** o uso de `heapq.heapify` constrói a estrutura em tempo linear $O(M)$. Em grafos densos onde a conectividade completa é alcançada cedo, o algoritmo deixa de processar e ordenar as conexões mais caras que permaneceram na heap.

## 5. Análise de Complexidade

Considerando $N$ municípios e $M$ conexões disponíveis no arquivo de entrada, o comportamento assintótico das principais etapas está resumido na Tabela 1.

| Etapa | Tempo | Espaço | Observação |
| :--- | :--- | :--- | :--- |
| Leitura e normalização | $O(M)$ | $O(M)$ | Leitura sequencial das $M$ linhas e deduplicação em dicionário. |
| Inicialização do Union-Find | $O(N)$ | $O(N)$ | Criação dos vetores `pai` e `ranque` de tamanho $N+1$. |
| Montagem da Min-Heap | $O(M)$ | $O(1)$ aux. | `heapq.heapify` reorganiza a lista *in-place* em tempo linear. |
| Seleção no Kruskal | $O(M \log M)$ | $O(N)$ | Até $M$ chamadas a `heappop` em $O(\log M)$; `find` e `union` em $O(\alpha(N))$. |
| Consulta de conectividade | $O(\alpha(N))$ | $O(1)$ | Duas chamadas a `find` sobre a estrutura já comprimida. |
| **Total** | **$O(M \log M)$** | **$O(N+M)$** | **Dominado pelas extrações na heap e pelo armazenamento do grafo.** |

*Tabela 1: Complexidades temporal e espacial por etapa. $\alpha(N)$ é a função inversa de Ackermann, que permanece $\le 4$ para qualquer entrada prática.*

## 6. Resultados Experimentais e Escalabilidade

Os conjuntos de teste foram gerados automaticamente por `gerador.py` com sementes fixas para garantir reprodutibilidade. Nos cenários conectados (A, B e C), o script constrói primeiro uma árvore aleatória com $N-1$ arestas para assegurar conectividade e preenche o restante das $M$ ligações aleatoriamente. No cenário desconectado (D), os municípios foram particionados em 3 blocos isolados com conexões apenas internas. A medição foi feita pelo script `benchmark.py` usando `time.perf_counter()` e `tracemalloc` (após `gc.collect()` entre execuções). Antes dos benchmarks, a suíte `test_conecta_brasil.py` validou 5 casos (exemplo oficial de 7 municípios com custo 33 e economia de 62,50%, rede desconectada, arestas de mesmo custo, duplicadas/invertidas/laços e município único), todos aprovados em 0,035 s.

| Cenário | $N$ | $M$ | Tempo (s) | Memória (MB) | Selecionadas | Descartadas | Custo Final | Situação |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| A - Pequena Rede | 100 | 500 | 0,0122 | 0,2 | 99 | 401 | 13.436 | Conectada |
| B - Rede Regional | 5.000 | 25.000 | 0,2655 | 6,53 | 4.999 | 20.001 | 614.868 | Conectada |
| C - Rede Nacional | 50.000 | 250.000 | 3,0697 | 63,35 | 49.999 | 200.001 | 6.058.623 | Conectada |
| D - Desconectada | 300 | 600 | 0,0116 | 0,21 | 295 | 305 | 82.591 | Inviável (5 grupos) |

*Tabela 2: Desempenho medido nos cenários experimentais com `benchmark.py`.*

Os dados obtidos acompanham a análise teórica. Entre os cenários B e C, o número de municípios e conexões aumentou exatamente 10x; o consumo de memória subiu 9,7x (de 6,53 MB para 63,35 MB), refletindo o espaço linear $O(N+M)$, enquanto o tempo aumentou 11,5x (de 0,2655 s para 3,0697 s), compatível com o fator logarítmico da Min-Heap. Vale notar que o rastreamento de memória via `tracemalloc` acrescenta sobrecarga ao tempo medido, de modo que a execução normal pelo `main.py` sem instrumentação tende a ser ainda mais rápida. No cenário D, além dos 3 blocos principais gerados, 2 municípios não receberam arestas sorteadas e permaneceram isolados, totalizando os 5 grupos reportados corretamente pelo programa.

## 7. Limitações em Redes Reais de Telecomunicações

Apesar de encontrar o menor custo inicial de implantação, a Árvore Geradora Mínima apresenta restrições relevantes quando aplicada isoladamente a projetos reais de telecomunicações. A principal limitação é a ausência total de redundância: como uma árvore não possui ciclos, o rompimento de um único cabo de fibra óptica (por obra viária, tempestade ou falha de equipamento) divide a rede em duas partes incomunicáveis. Em infraestrutura real, operadoras constroem anéis redundantes para garantir rotas alternativas em caso de queda.

Além da tolerância a falhas, o critério exclusivo de menor custo pode produzir caminhos com muitos saltos entre municípios geograficamente próximos, aumentando a latência e a atenuação do sinal. O modelo também não considera a capacidade de tráfego (largura de banda) de cada ligação: cidades maiores podem concentrar demanda suficiente para saturar um enlace único, exigindo enlaces paralelos ou roteamento com capacidade. Por fim, trechos mais baratos para instalar podem atravessar áreas de difícil acesso, elevando o custo operacional de manutenção ao longo do tempo.