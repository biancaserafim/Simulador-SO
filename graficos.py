import pandas as pd
import matplotlib.pyplot as plt

# Ler os resultados do experimento
dados = pd.read_csv(
    "resultados_experimentos.csv",
    sep=";",
    decimal=","
)

# Agrupar os resultados pela política de processos
espera = dados.groupby("politica_processos")[
    "media_espera_proc"
].mean()

# Criar o gráfico
espera.plot(kind="bar")

plt.title("Tempo médio de espera por política de processos")
plt.xlabel("Política de processos")
plt.ylabel("Tempo médio de espera (UT)")
plt.xticks(rotation=0)
plt.tight_layout()

plt.show()


# Agrupar os resultados pela política de threads
espera_threads = dados.groupby("politica_threads")[
    "media_espera_thread"
].mean()

# Criar o gráfico
espera_threads.plot(kind="bar")

plt.title("Tempo médio de espera por política de threads")
plt.xlabel("Política de threads")
plt.ylabel("Tempo médio de espera (UT)")
plt.xticks(rotation=0)
plt.tight_layout()

plt.show()


# Dados de utilização das três cargas
cargas = ["Carga 1", "Carga 2", "Carga 3"]
utilizacao = [100, 85.7143, 81.3953]

# Criar gráfico
plt.bar(cargas, utilizacao)

plt.title("Utilização da CPU por carga experimental")
plt.xlabel("Cargas experimentais")
plt.ylabel("Utilização da CPU (%)")
plt.ylim(0, 110)

plt.tight_layout()
plt.show()

