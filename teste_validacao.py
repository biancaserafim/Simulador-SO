from modelos import PCB, TCB
from simulador import Simulador

t1 = TCB(1, 1, 0, 1, 3)
t2 = TCB(2, 1, 0, 1, 2)
p1 = PCB(1, 0, 1, threads=[t1, t2])

t3 = TCB(1, 2, 1, 1, 1)
p2 = PCB(2, 1, 1, threads=[t3])

sim = Simulador()
sim.executar([p1, p2], "FCFS", "FCFS")
sim.exibir_relatorio("VALIDAÇÃO SEÇÃO 5 | Proc: FCFS | Thread: FCFS", incluir_eventos=False)