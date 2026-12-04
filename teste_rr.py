from modelos import PCB, TCB
from simulador import Simulador

t1 = TCB(1, 1, 0, 1, 4)
t2 = TCB(2, 1, 0, 1, 2)
p1 = PCB(1, 0, 1, threads=[t1, t2])

t3 = TCB(1, 2, 0, 1, 2)
p2 = PCB(2, 0, 1, threads=[t3])

sim = Simulador()
sim.executar([p1, p2], "RR", "RR", quantum_proc=2, quantum_thread=3)
sim.exibir_relatorio("VALIDAÇÃO SEÇÃO 3.1 | Proc: RR (q=2) | Thread: RR (q=3)", incluir_eventos=True)