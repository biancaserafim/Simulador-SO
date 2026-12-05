from entrada import carregar_csv, carregar_json

processos = carregar_csv("carga_exemplo.csv")

for processo in processos:
    print(f"Processo: P{processo.pid}")
    print(f"Demanda total: {processo.total_cpu_demand}")

    for thread in processo.threads:
        print(f"  Thread T{thread.tid}: {thread.cpu_demand} UT")

