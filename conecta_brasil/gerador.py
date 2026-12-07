import os
import random


def gerar_rede_conectada(caminho, n, m, custo_min=1, custo_max=1000, seed=42):
    if m < n - 1:
        raise ValueError("m precisa ser pelo menos n - 1 para conectar todos os municípios.")

    rng = random.Random(seed)
    linhas = [f"{n} {m}\n"]

    # monta uma árvore aleatória primeiro para garantir conectividade
    nos = list(range(1, n + 1))
    rng.shuffle(nos)
    for i in range(1, n):
        u = nos[i]
        v = nos[rng.randint(0, i - 1)]
        linhas.append(f"{u} {v} {rng.randint(custo_min, custo_max)}\n")

    for _ in range(m - (n - 1)):
        u = rng.randint(1, n)
        v = rng.randint(1, n - 1)
        if v >= u:
            v += 1
        linhas.append(f"{u} {v} {rng.randint(custo_min, custo_max)}\n")

    os.makedirs(os.path.dirname(caminho) or ".", exist_ok=True)
    with open(caminho, "w", encoding="utf-8") as f:
        f.writelines(linhas)


def gerar_rede_desconectada(caminho, n, m, num_ilhas=3, custo_min=1, custo_max=1000, seed=99):
    if num_ilhas < 2 or n < num_ilhas * 2:
        raise ValueError("Parâmetros inválidos para gerar rede desconectada.")

    rng = random.Random(seed)
    tam = n // num_ilhas
    ilhas = []
    for i in range(num_ilhas):
        ini = i * tam + 1
        fim = (i + 1) * tam if i < num_ilhas - 1 else n
        ilhas.append((ini, fim))

    linhas = [f"{n} {m}\n"]
    for _ in range(m):
        ini, fim = rng.choice(ilhas)
        if ini == fim:
            continue
        u = rng.randint(ini, fim)
        v = rng.randint(ini, fim - 1)
        if v >= u:
            v += 1
        linhas.append(f"{u} {v} {rng.randint(custo_min, custo_max)}\n")

    os.makedirs(os.path.dirname(caminho) or ".", exist_ok=True)
    with open(caminho, "w", encoding="utf-8") as f:
        f.writelines(linhas)


def gerar_todos_cenarios(pasta="dados"):
    caminhos = {
        "A — Pequena rede (100 / 500)": os.path.join(pasta, "cenario_a.txt"),
        "B — Rede regional (5.000 / 25.000)": os.path.join(pasta, "cenario_b.txt"),
        "C — Rede nacional (50.000 / 250.000)": os.path.join(pasta, "cenario_c.txt"),
        "D — Rede desconectada (300 / 600)": os.path.join(pasta, "cenario_desconectado.txt"),
    }

    gerar_rede_conectada(caminhos["A — Pequena rede (100 / 500)"], 100, 500, seed=42)
    gerar_rede_conectada(caminhos["B — Rede regional (5.000 / 25.000)"], 5_000, 25_000, seed=43)
    gerar_rede_conectada(caminhos["C — Rede nacional (50.000 / 250.000)"], 50_000, 250_000, seed=44)
    gerar_rede_desconectada(caminhos["D — Rede desconectada (300 / 600)"], 300, 600, num_ilhas=3, seed=99)

    return caminhos


if __name__ == "__main__":
    arquivos = gerar_todos_cenarios()
    for nome, caminho in arquivos.items():
        print(f"{nome}: {caminho}")