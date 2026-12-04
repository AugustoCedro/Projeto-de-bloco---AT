import heapq
from union_find import UnionFind


def carregar_rede(caminho_arquivo: str) -> tuple[int, int, list[tuple[int, int, int]], int]:
    """
    Lê o arquivo rede.txt linha por linha.
    - Ignora laços (a == b).
    - Normaliza conexões bidirecionais (u - v e v - u) mantendo sempre o menor custo.
    - Retorna a lista de tuplas (custo, u, v) pronta para virar uma Min-Heap.
    """
    melhores_conexoes: dict[tuple[int, int], int] = {}
    custo_todas_conexoes = 0

    with open(caminho_arquivo, "r", encoding="utf-8") as arquivo:
        primeira_linha = arquivo.readline().strip()
        if not primeira_linha:
            raise ValueError("Arquivo de rede vazio.")

        num_municipios, num_conexoes_disponiveis = map(int, primeira_linha.split())

        for linha in arquivo:
            linha = linha.strip()
            if not linha:
                continue

            a, b, custo = map(int, linha.split())
            custo_todas_conexoes += custo

            # Ignora laços (município conectado a ele mesmo)
            if a == b:
                continue

            # Normaliza o par (u, v) para tratar "1 2" e "2 1" como a mesma ligação
            par = (a, b) if a < b else (b, a)

            # Mantém apenas a opção de menor custo para o mesmo par de municípios
            if par not in melhores_conexoes or custo < melhores_conexoes[par]:
                melhores_conexoes[par] = custo

    # Converte para lista de tuplas (custo, u, v) para a Min-Heap
    conexoes_validas = [(custo, u, v) for (u, v), custo in melhores_conexoes.items()]

    return num_municipios, num_conexoes_disponiveis, conexoes_validas, custo_todas_conexoes


def executar_kruskal(
    num_municipios: int,
    num_conexoes_disponiveis: int,
    conexoes: list[tuple[int, int, int]],
    custo_todas_conexoes: int,
) -> dict:
    """
    Executa o algoritmo de Kruskal usando Min-Heap (heapq) e Union-Find otimizado.
    """
    # Transforma a lista em uma Min-Heap in-place em tempo linear O(M)
    heapq.heapify(conexoes)

    uf = UnionFind(num_municipios)
    conexoes_selecionadas: list[tuple[int, int, int]] = []
    historico: list[tuple[int, int, int, int]] = []  # (u, v, custo, grupos_restantes)
    custo_total = 0

    # Retira sempre a conexão mais barata do topo da Min-Heap até conectar tudo
    while conexoes and uf.grupos_restantes > 1:
        custo, u, v = heapq.heappop(conexoes)

        if uf.union(u, v):
            conexoes_selecionadas.append((u, v, custo))
            custo_total += custo
            historico.append((u, v, custo, uf.grupos_restantes))

    viavel = uf.grupos_restantes <= 1
    conexoes_descartadas = num_conexoes_disponiveis - len(conexoes_selecionadas)

    economia = custo_todas_conexoes - custo_total if viavel else 0
    economia_percentual = (
        (economia / custo_todas_conexoes) * 100
        if viavel and custo_todas_conexoes > 0
        else 0.0
    )

    return {
        "num_municipios": num_municipios,
        "num_conexoes_disponiveis": num_conexoes_disponiveis,
        "conexoes_selecionadas": conexoes_selecionadas,
        "conexoes_descartadas": conexoes_descartadas,
        "historico": historico,
        "custo_total": custo_total,
        "custo_todas_conexoes": custo_todas_conexoes,
        "economia": economia,
        "economia_percentual": economia_percentual,
        "viavel": viavel,
        "uf": uf,
    }