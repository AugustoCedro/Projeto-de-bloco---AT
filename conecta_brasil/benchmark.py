import gc
import time
import tracemalloc

from gerador import gerar_todos_cenarios
from kruskal import carregar_rede, executar_kruskal


def medir_cenario(caminho_arquivo: str) -> dict:
    gc.collect()
    tracemalloc.start()
    inicio = time.perf_counter()

    n, m, conexoes, custo_todas = carregar_rede(caminho_arquivo)
    resultado = executar_kruskal(n, m, conexoes, custo_todas)

    tempo_total = time.perf_counter() - inicio
    _, pico_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    return {
        "n": n,
        "m": m,
        "tempo_s": tempo_total,
        "memoria_mb": pico_bytes / (1024 * 1024),
        "selecionadas": len(resultado["conexoes_selecionadas"]),
        "descartadas": resultado["conexoes_descartadas"],
        "custo_final": resultado["custo_total"],
        "viavel": resultado["viavel"],
        "grupos_isolados": resultado["uf"].grupos_restantes,
    }


def main() -> None:
    print("Gerando arquivos de teste...")
    cenarios = gerar_todos_cenarios("dados")

    print("\n=== AVALIAÇÃO EXPERIMENTAL — OPERAÇÃO CONECTA BRASIL ===\n")
    cabecalho = (
        f"{'Cenário':<38} | {'Tempo (s)':>9} | {'Memória (MB)':>12} | "
        f"{'Selecionadas':>12} | {'Descartadas':>11} | {'Custo Final':>12} | {'Situação'}"
    )
    print(cabecalho)
    print("-" * len(cabecalho))

    for nome, caminho in cenarios.items():
        m = medir_cenario(caminho)
        situacao = (
            "CONECTADA"
            if m["viavel"]
            else f"INVIÁVEL ({m['grupos_isolados']} grupos)"
        )
        print(
            f"{nome:<38} | {m['tempo_s']:>9.4f} | {m['memoria_mb']:>12.2f} | "
            f"{m['selecionadas']:>12} | {m['descartadas']:>11} | "
            f"{m['custo_final']:>12} | {situacao}"
        )


if __name__ == "__main__":
    main()