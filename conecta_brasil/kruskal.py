import heapq
from union_find import UnionFind


def carregar_rede(caminho):
    melhores = {}
    custo_todas = 0

    with open(caminho, "r", encoding="utf-8") as f:
        cabecalho = f.readline().strip()
        if not cabecalho:
            raise ValueError("Arquivo vazio.")

        n, m = map(int, cabecalho.split())

        for linha in f:
            linha = linha.strip()
            if not linha:
                continue

            a, b, custo = map(int, linha.split())
            custo_todas += custo

            if a == b:
                continue

            # normaliza para tratar (u, v) e (v, u) como a mesma aresta
            par = (a, b) if a < b else (b, a)
            if par not in melhores or custo < melhores[par]:
                melhores[par] = custo

    conexoes = [(custo, u, v) for (u, v), custo in melhores.items()]
    return n, m, conexoes, custo_todas


def executar_kruskal(n, m, conexoes, custo_todas):
    heapq.heapify(conexoes)

    uf = UnionFind(n)
    selecionadas = []
    historico = []
    custo_total = 0

    while conexoes and uf.grupos > 1:
        custo, u, v = heapq.heappop(conexoes)
        if uf.union(u, v):
            selecionadas.append((u, v, custo))
            custo_total += custo
            historico.append((u, v, custo, uf.grupos))

    viavel = uf.grupos <= 1
    descartadas = m - len(selecionadas)
    economia = custo_todas - custo_total if viavel else 0
    economia_pct = (economia / custo_todas) * 100 if viavel and custo_todas > 0 else 0.0

    return {
        "n": n,
        "m": m,
        "selecionadas": selecionadas,
        "descartadas": descartadas,
        "historico": historico,
        "custo_total": custo_total,
        "custo_todas": custo_todas,
        "economia": economia,
        "economia_pct": economia_pct,
        "viavel": viavel,
        "uf": uf,
    }


def salvar_historico(caminho, historico):
    with open(caminho, "w", encoding="utf-8") as f:
        linhas = [
            f"Conexão: {u} - {v}\nCusto: {custo}\nGrupos independentes restantes: {grupos}\n"
            for u, v, custo, grupos in historico
        ]
        f.writelines(linhas)


def exibir_relatorio(res, mostrar_conexoes=True):
    print("=== CONECTA BRASIL ===\n")
    print(f"Municípios analisados: {res['n']}")
    print(f"Conexões disponíveis: {res['m']}\n")

    if mostrar_conexoes:
        print("Conexões selecionadas:")
        for u, v, custo in res["selecionadas"]:
            print(f"{u} - {v} | Custo: {custo}")
        print("----------------------------\n")

    print(f"Total de conexões: {len(res['selecionadas'])}")
    print(f"Custo total: {res['custo_total']}\n")

    if res["viavel"]:
        pct = f"{res['economia_pct']:.2f}".replace(".", ",")
        print(f"Custo de todas as conexões: {res['custo_todas']}")
        print(f"Economia obtida: {res['economia']}")
        print(f"Economia percentual: {pct}%\n")
        print("Situação: REDE COMPLETAMENTE CONECTADA")
    else:
        grupos = res["uf"].obter_grupos()
        print("Situação: PROJETO INVIÁVEL — REDE DESCONECTADA")
        print(f"Grupos isolados encontrados ({len(grupos)}):")
        for idx, g in enumerate(grupos, start=1):
            if len(g) <= 20:
                texto = ", ".join(map(str, g))
            else:
                texto = ", ".join(map(str, g[:20])) + f", ... (+{len(g) - 20})"
            print(f"  Grupo {idx} ({len(g)}): [{texto}]")