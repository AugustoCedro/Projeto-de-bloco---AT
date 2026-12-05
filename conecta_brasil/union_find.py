class UnionFind:
    def __init__(self, n):
        self.n = n
        self.pai = list(range(n + 1))
        self.ranque = [0] * (n + 1)
        self.grupos = n

    def find(self, x):
        pai = self.pai
        while pai[x] != x:
            pai[x] = pai[pai[x]]  # path halving
            x = pai[x]
        return x

    def union(self, a, b):
        ra = self.find(a)
        rb = self.find(b)

        if ra == rb:
            return False

        if self.ranque[ra] < self.ranque[rb]:
            ra, rb = rb, ra

        self.pai[rb] = ra
        if self.ranque[ra] == self.ranque[rb]:
            self.ranque[ra] += 1

        self.grupos -= 1
        return True

    def conectados(self, a, b):
        return self.find(a) == self.find(b)

    def obter_grupos(self):
        comp = {}
        for i in range(1, self.n + 1):
            r = self.find(i)
            comp.setdefault(r, []).append(i)
        return list(comp.values())