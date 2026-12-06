# Projeto-de-bloco---AT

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
