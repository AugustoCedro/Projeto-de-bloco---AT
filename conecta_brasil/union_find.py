from array import array

class UnionFind:
    """
    Estrutura de Conjuntos Disjuntos (Union-Find / DSU) otimizada
    com path halving e união por ranque para a Operação Conecta Brasil.
    """

    def __init__(self, num_municipios: int):
        # Índices de 1 até N (índice 0 ignorado para mapear direto o ID da cidade)
        self.num_municipios = num_municipios
        self.pai = array("i", range(num_municipios + 1))
        self.ranque = array("B", [0]) * (num_municipios + 1)  # 1 byte por município (ranque nunca passa de ~30)
        self.grupos_restantes = num_municipios

    def find(self, municipio: int) -> int:
        """
        Retorna a raiz (líder) do grupo do município usando path halving
        iterativo (passada única, sem risco de RecursionError).
        """
        pai = self.pai
        while pai[municipio] != municipio:
            pai[municipio] = pai[pai[municipio]]  # Aponta direto para o avô
            municipio = pai[municipio]
        return municipio

    def union(self, municipio_a: int, municipio_b: int) -> bool:
        """
        Une os grupos de municipio_a e municipio_b se forem distintos.
        Retorna True se consolidou dois grupos, ou False se já estavam conectados.
        """
        raiz_a = self.find(municipio_a)
        raiz_b = self.find(municipio_b)

        if raiz_a == raiz_b:
            return False

        # Garante que raiz_a sempre tenha o maior (ou igual) ranque
        if self.ranque[raiz_a] < self.ranque[raiz_b]:
            raiz_a, raiz_b = raiz_b, raiz_a

        # Anexa a árvore menor sob a maior
        self.pai[raiz_b] = raiz_a

        # Só incrementa o ranque quando ambas tinham a mesma altura
        if self.ranque[raiz_a] == self.ranque[raiz_b]:
            self.ranque[raiz_a] += 1

        self.grupos_restantes -= 1
        return True

    def conectados(self, municipio_a: int, municipio_b: int) -> bool:
        """
        RF10: Verifica se dois municípios pertencem à mesma rede.
        """
        return self.find(municipio_a) == self.find(municipio_b)

    def obter_grupos(self) -> list[list[int]]:
        """
        RF08: Retorna a lista de grupos isolados de municípios.
        """
        grupos: dict[int, list[int]] = {}
        for municipio in range(1, self.num_municipios + 1):
            raiz = self.find(municipio)
            if raiz not in grupos:
                grupos[raiz] = []
            grupos[raiz].append(municipio)

        return list(grupos.values())