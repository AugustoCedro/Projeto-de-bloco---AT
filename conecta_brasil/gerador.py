import os
import random


def gerar_rede_conectada(
    caminho_arquivo: str,
    num_municipios: int,
    num_conexoes: int,
    custo_min: int = 1,
    custo_max: int = 1000,
    seed: int = 42,
) -> None:
    """
    Gera um arquivo rede.txt garantindo conectividade completa entre os N municípios.
    """
    if num_conexoes < num_municipios - 1:
        raise ValueError("Número de conexões insuficiente para conectar todos os municípios.")

    rng = random.Random(seed)
    linhas = [f"{num_municipios} {num_conexoes}\n"]

    # 1. Garante conectividade criando uma árvore geradora aleatória (N - 1 conexões)
    municipios = list(range(1, num_municipios + 1))
    rng.shuffle(municipios)

    for i in range(1, num_municipios):
        u = municipios[i]
        v = municipios[rng.randint(0, i - 1)]
        custo = rng.randint(custo_min, custo_max)
        linhas.append(f"{u} {v} {custo}\n")

    # 2. Preenche o restante das conexões aleatoriamente entre pares distintos
    restantes = num_conexoes - (num_municipios - 1)
    for _ in range(restantes):
        u = rng.randint(1, num_municipios)
        v = rng.randint(1, num_municipios - 1)
        if v >= u:
            v += 1  # Garante u != v sem precisar de loop de repetição
        custo = rng.randint(custo_min, custo_max)
        linhas.append(f"{u} {v} {custo}\n")

    os.makedirs(os.path.dirname(caminho_arquivo) or ".", exist_ok=True)
    with open(caminho_arquivo, "w", encoding="utf-8") as arquivo:
        arquivo.writelines(linhas)


def gerar_rede_desconectada(
    caminho_arquivo: str,
    num_municipios: int,
    num_conexoes: int,
    num_ilhas: int = 3,
    custo_min: int = 1,
    custo_max: int = 1000,
    seed: int = 99,
) -> None:
    """
    Divide os municípios em 'num_ilhas' blocos isolados e gera conexões
    apenas dentro de cada bloco, garantindo inviabilidade (RF08).
    """
    if num_ilhas < 2 or num_municipios < num_ilhas:
        raise ValueError("É necessário pelo menos 2 ilhas e N >= num_ilhas.")

    rng = random.Random(seed)
    tamanho_ilha = num_municipios // num_ilhas
    ilhas: list[tuple[int, int]] = []

    for i in range(num_ilhas):
        inicio = i * tamanho_ilha + 1
        fim = (i + 1) * tamanho_ilha if i < num_ilhas - 1 else num_municipios
        ilhas.append((inicio, fim))

    linhas = [f"{num_municipios} {num_conexoes}\n"]

    for _ in range(num_conexoes):
        inicio, fim = rng.choice(ilhas)
        if inicio == fim:
            continue
        u = rng.randint(inicio, fim)
        v = rng.randint(inicio, fim - 1)
        if v >= u:
            v += 1
        custo = rng.randint(custo_min, custo_max)
        linhas.append(f"{u} {v} {custo}\n")

    os.makedirs(os.path.dirname(caminho_arquivo) or ".", exist_ok=True)
    with open(caminho_arquivo, "w", encoding="utf-8") as arquivo:
        arquivo.writelines(linhas)


def gerar_todos_cenarios(pasta_saida: str = "dados") -> dict[str, str]:
    """
    Gera os 3 cenários oficiais da avaliação experimental + cenário desconectado.
    """
    caminhos = {
        "A — Pequena rede (100 / 500)": os.path.join(pasta_saida, "cenario_a.txt"),
        "B — Rede regional (5.000 / 25.000)": os.path.join(pasta_saida, "cenario_b.txt"),
        "C — Rede nacional (50.000 / 250.000)": os.path.join(pasta_saida, "cenario_c.txt"),
        "D — Rede desconectada (300 / 600)": os.path.join(pasta_saida, "cenario_desconectado.txt"),
    }

    gerar_rede_conectada(caminhos["A — Pequena rede (100 / 500)"], 100, 500, seed=42)
    gerar_rede_conectada(caminhos["B — Rede regional (5.000 / 25.000)"], 5_000, 25_000, seed=43)
    gerar_rede_conectada(caminhos["C — Rede nacional (50.000 / 250.000)"], 50_000, 250_000, seed=44)
    gerar_rede_desconectada(
        caminhos["D — Rede desconectada (300 / 600)"], 300, 600, num_ilhas=3, seed=99
    )

    return caminhos


if __name__ == "__main__":
    arquivos = gerar_todos_cenarios()
    print("Cenários gerados com sucesso:")
    for nome, caminho in arquivos.items():
        print(f"  - {nome}: {caminho}")