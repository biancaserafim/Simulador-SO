from collections import deque


class Fila:
    def __init__(self):
        self.itens = deque()

    def adicionar(self, item):
        self.itens.append(item)

    # Devolve o item ao início da fila (usado para thread suspensa)
    def adicionar_inicio(self, item):
        self.itens.appendleft(item)

    def remover(self):
        if not self.esta_vazia():
            return self.itens.popleft()
        return None

    # Remove e retorna o item com menor valor da chave, mantendo a ordem FIFO em empates
    def remover_melhor(self, chave_fn):
        if self.esta_vazia():
            return None
        melhor_idx = 0
        melhor_val = chave_fn(self.itens[0])
        for i in range(1, len(self.itens)):
            val = chave_fn(self.itens[i])
            if val < melhor_val:
                melhor_val = val
                melhor_idx = i
        item = self.itens[melhor_idx]
        del self.itens[melhor_idx]
        return item

    def esta_vazia(self):
        return len(self.itens) == 0


# Duas filas fixas: prioridade 1 vai para alta (RR) e demais vão para normal (FCFS)
class FilaMultipla:
    def __init__(self):
        self.alta = Fila()
        self.normal = Fila()

    def adicionar(self, item):
        if item.priority == 1:
            self.alta.adicionar(item)
        else:
            self.normal.adicionar(item)

    def adicionar_inicio(self, item):
        if item.priority == 1:
            self.alta.adicionar_inicio(item)
        else:
            self.normal.adicionar_inicio(item)

    # Retorna (item, eh_fila_alta)
    def remover_proximo(self):
        if not self.alta.esta_vazia():
            return self.alta.remover(), True
        if not self.normal.esta_vazia():
            return self.normal.remover(), False
        return None, False

    def esta_vazia(self):
        return self.alta.esta_vazia() and self.normal.esta_vazia()