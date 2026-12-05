import argparse
import time
import tracemalloc

from kruskal import carregar_rede, executar_kruskal, exibir_relatorio, salvar_historico


def municipio_valido(x, n):
    return 1 <= x <= n


def consultas_interativas(uf, n):
    print(f"\nConsulta de conectividade (1 a {n}). Digite dois números ou 'sair'.")

    while True:
        entrada = input("Municípios (A B): ").strip()
        if entrada.lower() in {"sair", "q", ""}:
            break

        partes = entrada.split()
        if len(partes) != 2 or not all(p.isdigit() for p in partes):
            print("Digite dois inteiros separados por espaço.")
            continue

        a, b = int(partes[0]), int(partes[1])
        if not (municipio_valido(a, n) and municipio_valido(b, n)):
            print(f"Valores fora do intervalo (1 a {n}).")
            continue

        if uf.conectados(a, b):
            print(f"{a} e {b}: CONECTADOS")
        else:
            print(f"{a} e {b}: NÃO conectados")


def main():
    parser = argparse.ArgumentParser(description="Operação Conecta Brasil")
    parser.add_argument("arquivo", help="Caminho do arquivo de rede")
    parser.add_argument("--historico", default="historico.txt", help="Arquivo de saída do histórico")
    parser.add_argument("--resumo", action="store_true", help="Oculta a lista de conexões selecionadas")
    parser.add_argument("--consultar", nargs=2, type=int, metavar=("A", "B"), help="Consulta se A e B estão conectados")
    parser.add_argument("--interativo", action="store_true", help="Abre consultas interativas no terminal")
    parser.add_argument("--metricas", action="store_true", help="Exibe tempo e pico de memória")

    args = parser.parse_args()

    if args.metricas:
        tracemalloc.start()

    inicio = time.perf_counter()

    n, m, conexoes, custo_todas = carregar_rede(args.arquivo)
    res = executar_kruskal(n, m, conexoes, custo_todas)
    salvar_historico(args.historico, res["historico"])

    tempo = time.perf_counter() - inicio

    pico_mb = None
    if args.metricas:
        _, pico = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        pico_mb = pico / (1024 * 1024)

    exibir_relatorio(res, mostrar_conexoes=not args.resumo)
    print(f"\nHistórico salvo em: {args.historico}")

    if args.metricas:
        print(f"Tempo: {tempo:.4f} s | Memória pico: {pico_mb:.2f} MB")

    if args.consultar:
        a, b = args.consultar
        if not (municipio_valido(a, n) and municipio_valido(b, n)):
            print(f"\nConsulta inválida: use valores entre 1 e {n}.")
        elif res["uf"].conectados(a, b):
            print(f"\nConsulta ({a}, {b}): CONECTADOS")
        else:
            print(f"\nConsulta ({a}, {b}): NÃO conectados")

    if args.interativo:
        consultas_interativas(res["uf"], n)


if __name__ == "__main__":
    main()