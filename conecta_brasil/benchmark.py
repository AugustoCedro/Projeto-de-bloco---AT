import gc
import time
import tracemalloc

from gerador import gerar_todos_cenarios
from kruskal import carregar_rede, executar_kruskal


def medir(caminho):
    gc.collect()
    tracemalloc.start()
    inicio = time.perf_counter()

    n, m, conexoes, custo_todas = carregar_rede(caminho)
    res = executar_kruskal(n, m, conexoes, custo_todas)

    tempo = time.perf_counter() - inicio
    _, pico = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    return {
        "tempo": tempo,
        "memoria_mb": pico / (1024 * 1024),
        "selecionadas": len(res["selecionadas"]),
        "descartadas": res["descartadas"],
        "custo_final": res["custo_total"],
        "viavel": res["viavel"],
        "grupos": res["uf"].grupos,
    }


def main():
    cenarios = gerar_todos_cenarios("dados")

    cabecalho = (
        f"{'Cenário':<38} | {'Tempo (s)':>9} | {'Memória (MB)':>12} | "
        f"{'Selecionadas':>12} | {'Descartadas':>11} | {'Custo Final':>12} | {'Situação'}"
    )
    print(cabecalho)
    print("-" * len(cabecalho))

    for nome, caminho in cenarios.items():
        r = medir(caminho)
        situacao = "CONECTADA" if r["viavel"] else f"INVIÁVEL ({r['grupos']} grupos)"
        print(
            f"{nome:<38} | {r['tempo']:>9.4f} | {r['memoria_mb']:>12.2f} | "
            f"{r['selecionadas']:>12} | {r['descartadas']:>11} | "
            f"{r['custo_final']:>12} | {situacao}"
        )


if __name__ == "__main__":
    main()