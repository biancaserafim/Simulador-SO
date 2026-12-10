import json
import csv
from modelos import PCB, TCB

# PCB Represnta os processo e TCB representa as threads

#open abre o aruivo, "r" é para leitura, encoding é para ler caracteres especiais json.load() carrega o arquivo json e transforma em um dicionário python
def carregar_json(caminho):
    with open(caminho, "r", encoding="utf-8") as arquivo:
        dados = json.load(arquivo)

    processos = []

    for dados_processo in dados["processos"]:
        threads = []

        for dados_thread in dados_processo["threads"]:
            thread = TCB(
                tid=dados_thread["tid"],
                pid=dados_processo["pid"], #toda thread pertence a um processo, então o pid da thread é o mesmo do processo
                arrival=dados_thread["arrival"],
                priority=dados_thread["priority"],
                cpu_demand=dados_thread["cpu_demand"],#se o arquivo json estiver correto, mas a demanda de cpu for negativa, o método validar() da classe TCB vai lançar uma exceção
            )

            threads.append(thread)
        #Isntância de PCB, que representa um processo, com seus atributos e suas threads
        processo = PCB(
            pid=dados_processo["pid"],
            arrival=dados_processo["arrival"],
            priority=dados_processo["priority"],
            threads=threads,
        )

        processo.validar()# valida se o processo e suas threads estão corretos, se não estiverem lança uma exceção
        processos.append(processo)

    return processos


def carregar_csv(caminho):
    with open(caminho, "r", encoding="utf-8") as arquivo:
        leitor = csv.DictReader(arquivo)  # Vai ler cada linha do CSV
        grupos = {}  # agrupa as threads pelo pid
        for linha in leitor:
            pid = int(linha["pid"])

            if pid in grupos:
                if grupos[pid]["priority"] != int(linha["process_priority"]):
                    raise ValueError("Prioridades diferentes para o mesmo processo")

                if grupos[pid]["arrival"] != int(linha["process_arrival"]):
                    raise ValueError("Chegadas diferentes para o mesmo processo")
            else:
                grupos[pid] = {
                    "arrival": int(linha["process_arrival"]),
                    "priority": int(linha["process_priority"]),
                    "threads": [],
                }
            thread = {
                "tid": int(linha["tid"]),
                "arrival": int(linha["thread_arrival"]),
                "priority": int(linha["thread_priority"]),
                "cpu_demand": int(linha["cpu_demand"]),
            }
            grupos[pid]["threads"].append(thread)

        processos = []

    for pid, dados_processo in grupos.items():
        threads = []

        for dados_thread in dados_processo["threads"]:
            thread = TCB(
                tid=dados_thread["tid"],
                pid=pid,
                arrival=dados_thread["arrival"],
                priority=dados_thread["priority"],
                cpu_demand=dados_thread["cpu_demand"],
            )
            threads.append(thread)

        processo = PCB(
            pid=pid,
            arrival=dados_processo["arrival"],
            priority=dados_processo["priority"],
            threads=threads,
        )

        processo.validar()
        processos.append(processo)

    return processos

#o programa precisa conferir se a demanda total do processo corresponde a soma das demandas das threads para não haver inconsistência, caso haja, o método validar() da classe PCB vai lançar uma exceção