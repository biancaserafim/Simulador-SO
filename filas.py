
from collections import deque


class Fila:
    def __init__(self):
        self.itens = deque()

    def adicionar(self, item):
        self.itens.append(item)

    def remover(self):
        if not self.esta_vazia():
            return self.itens.popleft()
        return None

    def esta_vazia(self):
        return len(self.itens) == 0
