import argparse

from entrada import carregar_json, carregar_csv
from simulador import Simulador

POL = ["FCFS", "SJF", "PRIORIDADE", "RR", "MULTIPLAS_FILAS"]
ap = argparse.ArgumentParser()
ap.add_argument("carga", help="arquivo .json ou .csv")
ap.add_argument("--proc", choices=POL, default="FCFS")
ap.add_argument("--thread", choices=POL, default="FCFS")
ap.add_argument("--qp", type=int, default=2)
ap.add_argument("--qt", type=int, default=2)
ap.add_argument("--proc2", choices=POL)
ap.add_argument("--thread2", choices=POL)
ap.add_argument("--qp2", type=int)
ap.add_argument("--qt2", type=int)
a = ap.parse_args()


def carga():
    return carregar_csv(a.carga) if a.carga.lower().endswith(".csv") else carregar_json(a.carga)


def rodar(pp, pt, qp, qt):
    sim = Simulador()
    sim.executar(carga(), pp, pt, quantum_proc=qp, quantum_thread=qt)
    sim.exibir_relatorio(f"Carga: {a.carga} | Processos: {pp} (q={qp}) | Threads: {pt} (q={qt})",
                         incluir_eventos=True)


rodar(a.proc, a.thread, a.qp, a.qt)
if a.proc2 or a.thread2 or a.qp2 or a.qt2:
    rodar(a.proc2 or a.proc, a.thread2 or a.thread, a.qp2 or a.qp, a.qt2 or a.qt)