
# Importa as classes necessárias
from modelos import PCB, TCB
from simulador import Simulador


# Cria o simulador
simulador = Simulador()

# Cria duas threads do processo P1
t1 = TCB(1, 1, 0, 1, 4, 4)
t2 = TCB(2, 1, 0, 1, 2, 2)

# Cria o processo e associa suas threads
p1 = PCB(1, 0, 1)
p1.threads = [t1, t2]


# Executa T1 até terminar
for i in range(4):
    simulador.executar_thread(t1, p1)

print("Após T1:")
print("Estado de T1:", t1.state)
print("Estado de P1:", p1.state)


# Executa T2 até terminar
for i in range(2):
    simulador.executar_thread(t2, p1)

print("\nApós T2:")
print("Estado de T2:", t2.state)
print("Estado de P1:", p1.state)
print("Conclusão de P1:", p1.completion)
