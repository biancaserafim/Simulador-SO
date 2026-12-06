import argparse
import csv
from copy import deepcopy
from statistics import median
from time import perf_counter_ns

from entrada import carregar_json, carregar_csv
from simulador import Simulador

POLITICAS = ["FCFS", "SJF", "PRIORIDADE", "RR", "MULTIPLAS_FILAS"]
REPETICOES = 5


def carregar(caminho):
    return carregar_csv(caminho) if caminho.lower().endswith(".csv") else carregar_json(caminho)


def medir(processos, pol_proc, pol_thread, qp, qt):
    """Retorna (métricas, mediana do tempo em ms). A carga é copiada antes do cronômetro."""
    tempos, metricas = [], None
    for _ in range(REPETICOES):
        carga = deepcopy(processos)
        sim = Simulador()
        ini = perf_counter_ns()
        metricas = sim.executar(carga, pol_proc, pol_thread, quantum_proc=qp, quantum_thread=qt)
        tempos.append((perf_counter_ns() - ini) / 1_000_000)
    return metricas, median(tempos)


def rodar_todas(caminho, qp, qt):
    processos = carregar(caminho)
    linhas = []
    for pp in POLITICAS:
        for pt in POLITICAS:
            m, ms = medir(processos, pp, pt, qp, qt)
            linhas.append({"carga": caminho, "politica_processos": pp, "politica_threads": pt,
                           "quantum_processos": qp, "quantum_threads": qt,
                           "tempo_execucao_ms": ms, **m})
    return linhas


def salvar_csv(linhas, saida):
    with open(saida, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(linhas[0].keys()), delimiter=";")
        w.writeheader()
        for l in linhas:
            w.writerow({k: (f"{v:.4f}".replace(".", ",") if isinstance(v, float) else v)
                        for k, v in l.items()})


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("carga")
    ap.add_argument("--qp", type=int, default=2, help="quantum dos processos")
    ap.add_argument("--qt", type=int, default=2, help="quantum das threads")
    ap.add_argument("--saida", default="resultados_experimentos.csv")
    a = ap.parse_args()
    linhas = rodar_todas(a.carga, a.qp, a.qt)

    salvar_csv(linhas, a.saida)
    print(f"Salvo {a.saida} com {len(linhas)} linhas de resultados")