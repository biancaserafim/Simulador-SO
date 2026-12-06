import argparse
import csv

import matplotlib.pyplot as plt

from experimentos import carregar, medir

ap = argparse.ArgumentParser()
ap.add_argument("carga")
ap.add_argument("--nivel", choices=["processos", "threads"], default="processos")
ap.add_argument("--fixo", type=int, default=2, help="quantum do nível que não varia")
ap.add_argument("--quanta", type=int, nargs="+", default=[1, 2, 3, 4, 5, 6, 8])
ap.add_argument("--saida", default="resultados_quantum.csv")
a = ap.parse_args()

processos = carregar(a.carga)
campos = ["carga", "nivel_variado", "quantum_processos", "quantum_threads",
          "media_resposta_proc", "media_espera_proc", "media_retorno_proc",
          "media_resposta_thread", "media_espera_thread", "media_retorno_thread",
          "trocas_processo", "trocas_thread"]
linhas = []
for q in a.quanta:
    qp, qt = (q, a.fixo) if a.nivel == "processos" else (a.fixo, q)
    m, _ = medir(processos, "RR", "RR", qp, qt)
    linhas.append({"carga": a.carga, "nivel_variado": a.nivel,
                   "quantum_processos": qp, "quantum_threads": qt,
                   **{c: m[c] for c in campos[4:]}})

with open(a.saida, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=campos, delimiter=";")
    w.writeheader()
    for l in linhas:
        w.writerow({k: (f"{v:.4f}".replace(".", ",") if isinstance(v, float) else v) for k, v in l.items()})

fig, ax = plt.subplots(1, 2, figsize=(11, 4))
for c, rot in [("media_resposta_proc", "Resposta (processos)"),
               ("media_espera_proc", "Espera (processos)"),
               ("media_retorno_proc", "Retorno (processos)")]:
    ax[0].plot(a.quanta, [l[c] for l in linhas], marker="o", label=rot)
ax[0].set_xlabel(f"Quantum de {a.nivel} (u.t.)"); ax[0].set_ylabel("Tempo médio (u.t.)")
ax[0].legend(); ax[0].set_title("Métricas médias de tempo")
ax[1].plot(a.quanta, [l["trocas_processo"] for l in linhas], marker="o", label="Trocas de processo")
ax[1].plot(a.quanta, [l["trocas_thread"] for l in linhas], marker="s", label="Trocas de thread")
ax[1].set_xlabel(f"Quantum de {a.nivel} (u.t.)"); ax[1].set_ylabel("Contagem")
ax[1].legend(); ax[1].set_title("Trocas de contexto")
fig.suptitle(f"RR/RR, {a.carga}, outro nível fixo em {a.fixo} u.t.")
fig.tight_layout()
fig.savefig(a.saida.replace(".csv", ".png"), dpi=150)
print(f"Salvo {a.saida} e {a.saida.replace('.csv', '.png')}")