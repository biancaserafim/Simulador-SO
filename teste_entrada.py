"""Testes da leitura de cargas (JSON e CSV) e das validações."""
import json
import os
import tempfile

from entrada import carregar_csv, carregar_json
from simulador import Simulador

CABECALHO = "pid,process_arrival,process_priority,tid,thread_arrival,thread_priority,cpu_demand\n"


def _arquivo(conteudo, sufixo):
    fd, caminho = tempfile.mkstemp(suffix=sufixo)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(conteudo)
    return caminho


def _json(processos):
    return _arquivo(json.dumps({"processos": processos}), ".json")


def _csv(linhas):
    return _arquivo(CABECALHO + "\n".join(linhas) + "\n", ".csv")


def _deve_falhar(funcao, caminho, trecho):
    try:
        funcao(caminho)
    except ValueError as e:
        assert trecho in str(e), f"mensagem inesperada: {e}"
        return
    finally:
        os.remove(caminho)
    raise AssertionError(f"era esperado erro contendo '{trecho}'")


def _proc(pid=1, arrival=0, priority=1, threads=None):
    if threads is None:
        threads = [{"tid": 1, "arrival": arrival, "priority": 1, "cpu_demand": 2}]
    return {"pid": pid, "arrival": arrival, "priority": priority, "threads": threads}


def testar_cargas_validas_json_e_csv():
    for nome in ("carga_exemplo", "carga_2"):
        a = Simulador().executar(carregar_json(f"{nome}.json"), "RR", "SJF", quantum_proc=2, quantum_thread=2)
        b = Simulador().executar(carregar_csv(f"{nome}.csv"), "RR", "SJF", quantum_proc=2, quantum_thread=2)
        assert a == b, f"JSON e CSV divergem em {nome}"
    print("OK - JSON e CSV equivalentes (carga_exemplo e carga_2)")


def testar_json_invalido():
    t = lambda **k: {"tid": 1, "arrival": 0, "priority": 1, "cpu_demand": 2, **k}
    _deve_falhar(carregar_json, _json([_proc(priority=0)]), "Prioridade inválida")
    _deve_falhar(carregar_json, _json([_proc(arrival=-1, threads=[t(arrival=0)])]), "Chegada inválida")
    _deve_falhar(carregar_json, _json([_proc(threads=[t(cpu_demand=0)])]), "Demanda inválida")
    _deve_falhar(carregar_json, _json([_proc(threads=[])]), "pelo menos uma thread")
    _deve_falhar(carregar_json, _json([_proc(threads=[t(), t()])]), "TID duplicado")
    _deve_falhar(carregar_json, _json([_proc(arrival=5, threads=[t(arrival=3)])]), "antes do processo")
    print("OK - JSON inválido é recusado (6 casos)")


def testar_csv_invalido():
    _deve_falhar(carregar_csv, _csv(["1,0,1,1,0,1,2", "1,0,2,2,0,1,2"]), "Prioridades diferentes")
    _deve_falhar(carregar_csv, _csv(["1,0,1,1,0,1,2", "1,3,1,2,3,1,2"]), "Chegadas diferentes")
    _deve_falhar(carregar_csv, _csv(["1,0,1,1,0,1,2", "1,0,1,1,1,1,2"]), "TID duplicado")
    _deve_falhar(carregar_csv, _csv(["1,0,1,1,0,1,0"]), "Demanda inválida")
    print("OK - CSV inválido é recusado (4 casos)")


def testar_pid_duplicado():
    procs = carregar_json(_json([_proc(pid=1), _proc(pid=1)]))
    try:
        Simulador().executar(procs, "FCFS", "FCFS")
    except ValueError as e:
        assert "PID duplicado" in str(e)
        print("OK - PID duplicado é recusado ao carregar no simulador")
        return
    raise AssertionError("PID duplicado deveria falhar")


if __name__ == "__main__":
    testar_cargas_validas_json_e_csv()
    testar_json_invalido()
    testar_csv_invalido()
    testar_pid_duplicado()
    print("\nTodos os testes de entrada passaram!")