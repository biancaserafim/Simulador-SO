from modelos import PCB, TCB
from simulador import Simulador


def testar_validacao_fcfs():
    # Seção 5: FCFS nos dois níveis
    p1 = PCB(1, 0, 1, threads=[TCB(1, 1, 0, 1, 3), TCB(2, 1, 0, 1, 2)])
    p2 = PCB(2, 1, 1, threads=[TCB(1, 2, 1, 1, 1)])

    sim = Simulador()
    m = sim.executar([p1, p2], "FCFS", "FCFS")

    assert m["duracao"] == 6
    assert m["utilizacao_cpu"] == 100.0
    assert m["trocas_processo"] == 1
    assert m["trocas_thread"] == 2
    assert (p1.first_execution - p1.arrival, p1.wait_time, p1.completion - p1.arrival) == (0, 0, 5)
    assert (p2.first_execution - p2.arrival, p2.wait_time, p2.completion - p2.arrival) == (4, 4, 5)
    print("OK - Validação FCFS (Seção 5)")


def testar_validacao_rr():
    # Seção 3.1 e 4.1: RR (quantum_proc=2, quantum_thread=3)
    p1 = PCB(1, 0, 1, threads=[TCB(1, 1, 0, 1, 4), TCB(2, 1, 0, 1, 2)])
    p2 = PCB(2, 0, 1, threads=[TCB(1, 2, 0, 1, 2)])

    sim = Simulador()
    m = sim.executar([p1, p2], "RR", "RR", quantum_proc=2, quantum_thread=3)

    assert m["duracao"] == 8
    assert m["utilizacao_cpu"] == 100.0
    assert m["trocas_processo"] == 2
    assert m["trocas_thread"] == 4
    assert (p1.wait_time, p2.wait_time) == (2, 2)
    assert (p1.threads[0].wait_time, p1.threads[1].wait_time) == (4, 5)
    # Verifica se registrou o fim de quantum no instante 6 mesmo mantendo P1/T2
    eventos_t6 = [desc for t, desc in sim.eventos if t == 6]
    assert any("Fim de quantum" in e for e in eventos_t6)
    print("OK - Validação RR e eventos de quantum (Seção 3.1)")


def testar_sjf_nao_preemptivo():
    # Seção 5.1: chegada de entidade mais curta não interrompe a atual
    p1 = PCB(1, 0, 1, threads=[TCB(1, 1, 0, 1, 4)])
    p2 = PCB(2, 1, 1, threads=[TCB(1, 2, 1, 1, 1)])  # chega em 1, mais curto que P1
    p3 = PCB(3, 1, 1, threads=[TCB(1, 3, 1, 1, 2)])

    sim = Simulador()
    sim.executar([p1, p2, p3], "SJF", "SJF")

    # P1 vai até 4 sem ser interrompido; depois P2 (demanda 1) ganha de P3 (demanda 2)
    assert p1.completion == 4
    assert p2.completion == 5
    assert p3.completion == 7
    print("OK - SJF não preemptivo (Seção 5.1)")


def testar_prioridade_e_empate():
    # Seção 5.1: chegada de prioridade maior não interrompe; empate respeita ordem da fila
    p1 = PCB(1, 0, 3, threads=[TCB(1, 1, 0, 1, 3)])  # prioridade 3 (baixa)
    p2 = PCB(2, 1, 1, threads=[TCB(1, 2, 1, 1, 2)])  # prioridade 1 (alta), chega em 1
    p3 = PCB(3, 1, 1, threads=[TCB(1, 3, 1, 1, 2)])  # prioridade 1 (empate com P2)

    sim = Simulador()
    sim.executar([p1, p2, p3], "PRIORIDADE", "PRIORIDADE")

    assert p1.completion == 3
    assert p2.completion == 5  # desempate FIFO: P2 veio antes de P3
    assert p3.completion == 7
    print("OK - Prioridade não preemptiva e empate (Seção 5.1)")


def testar_chegada_no_fim_do_quantum():
    # Seção 5.1: recém-chegado entra na fila antes de quem esgotou o quantum
    p1 = PCB(1, 0, 1, threads=[TCB(1, 1, 0, 1, 4)])
    p2 = PCB(2, 2, 1, threads=[TCB(1, 2, 2, 1, 1)])  # chega exatamente em t=2, fim do quantum de P1

    sim = Simulador()
    sim.executar([p1, p2], "RR", "FCFS", quantum_proc=2)

    # Em t=2, P2 é admitido antes da reinserção de P1, então P2 executa em [2, 3)
    assert p2.first_execution == 2
    assert p2.completion == 3
    print("OK - Chegada simultânea no fim do quantum (Seção 5.1)")


def testar_thread_futura_e_ociosidade():
    # Seção 5.1: T1 em [0, 2), T2 chega em 5 -> CPU ociosa em [2, 5) fora da espera de P1
    p1 = PCB(1, 0, 1, threads=[TCB(1, 1, 0, 1, 2), TCB(2, 1, 5, 1, 2)])

    sim = Simulador()
    m = sim.executar([p1], "FCFS", "FCFS")

    assert m["duracao"] == 7
    assert m["tempo_ocupado"] == 4
    assert m["tempo_ocioso"] == 3
    assert p1.wait_time == 0          # ociosidade não conta como espera do processo
    assert p1.completion - p1.arrival == 7  # mas entra no retorno
    print("OK - Thread futura e ociosidade (Seção 5.1)")


def testar_multiplas_filas():
    # Seção 5.1: fila normal (prio > 1) cede para fila alta (prio == 1) na próxima seleção
    p_normal = PCB(1, 0, 2, threads=[TCB(1, 1, 0, 2, 3)])
    p_alta = PCB(2, 1, 1, threads=[TCB(1, 2, 1, 1, 2)])

    sim = Simulador()
    sim.executar([p_normal, p_alta], "MULTIPLAS_FILAS", "FCFS", quantum_proc=2)

    # P1 termina em 3 (não preemptivo na normal) e P2 (alta) executa em [3, 5)
    assert p_normal.completion == 3
    assert p_alta.completion == 5
    print("OK - Múltiplas Filas (Seção 5.1)")


def testar_thread_suspensa_sjf():
    # Seção 3: thread suspensa pelo quantum do processo deve ser retomada
    p1 = PCB(1, 0, 1, threads=[TCB(1, 1, 0, 2, 4), TCB(2, 1, 1, 1, 1)])
    p2 = PCB(2, 0, 1, threads=[TCB(1, 2, 0, 1, 2)])

    sim = Simulador()
    sim.executar([p1, p2], "RR", "SJF", quantum_proc=2)

    # Em t=4, P1 volta e retoma T1 (suspensa), mesmo T2 sendo mais curta
    assert p1.threads[0].completion == 6
    assert p1.threads[1].first_execution == 6
    assert p1.threads[1].completion == 7
    print("OK - Thread suspensa retomada com SJF interno (Seção 3)")


def testar_trocas_com_ociosidade():
    p1 = PCB(1, 0, 1, threads=[
        TCB(1, 1, 0, 1, 2)
    ])

    p2 = PCB(2, 5, 1, threads=[
        TCB(1, 2, 5, 1, 2)
    ])

    sim = Simulador()
    m = sim.executar([p1, p2], "FCFS", "FCFS")

    assert m["duracao"] == 7
    assert m["tempo_ocioso"] == 3
    assert m["trocas_processo"] == 0
    assert m["trocas_thread"] == 0

    print("OK - Trocas com intervalo ocioso")

def testar_fim_simultaneo_dos_quanta():
    # Seção 5.1: quantum do processo e da thread terminam juntos
    p1 = PCB(1, 0, 1, threads=[TCB(1, 1, 0, 1, 4), TCB(2, 1, 0, 1, 2)])
    p2 = PCB(2, 0, 1, threads=[TCB(1, 2, 0, 1, 2)])

    sim = Simulador()
    sim.executar([p1, p2], "RR", "RR", quantum_proc=2, quantum_thread=2)

    # Em t=2 acabam os dois quanta de P1: P1 volta ao fim da fila externa e T1 ao fim
    # da fila interna. Por isso P2 executa em [2, 4) e, quando P1 volta, é T2 que executa.
    assert (2, "Fim simultâneo de quantum P1 e P1/T1") in sim.eventos
    assert sim.linha_do_tempo[2][2:] == (2, 1)   # [2, 3) P2/T1
    assert sim.linha_do_tempo[4][2:] == (1, 2)   # [4, 5) P1/T2 (e não P1/T1)
    assert p2.completion == 4
    assert p1.threads[1].completion == 6
    assert p1.threads[0].completion == 8
    print("OK - Fim simultâneo dos dois quanta (Seção 5.1)")


def testar_tempo_espera():
    p1 = PCB(1, 0, 1, threads=[
        TCB(1, 1, 0, 1, 3)
    ])

    p2 = PCB(2, 1, 1, threads=[
        TCB(1, 2, 1, 1, 2)
    ])

    sim = Simulador()
    sim.executar([p1, p2], "FCFS", "FCFS")

    assert p1.wait_time == 0
    assert p2.wait_time == 2

    assert p1.threads[0].wait_time == 0
    assert p2.threads[0].wait_time == 2

    print("OK - Tempo de espera de processos e threads")


if __name__ == "__main__":
    testar_validacao_fcfs()
    testar_validacao_rr()
    testar_sjf_nao_preemptivo()
    testar_prioridade_e_empate()
    testar_chegada_no_fim_do_quantum()
    testar_thread_futura_e_ociosidade()
    testar_multiplas_filas()
    testar_thread_suspensa_sjf()
    testar_trocas_com_ociosidade()
    testar_fim_simultaneo_dos_quanta()
    testar_tempo_espera()
    print("\nTodos os testes passaram com sucesso!")