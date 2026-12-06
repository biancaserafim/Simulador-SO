from modelos import INDISPONIVEL, PRONTO, EXECUTANDO, CONCLUIDO
from filas import Fila, FilaMultipla


class Simulador:
    def __init__(self):
        self.tempo = 0
        self.processos = []
        self.fila_processos = None
        self.filas_threads = {}
        # Thread suspensa pelo quantum do processo: pid -> (thread, usa_quantum)
        self.thread_suspensa = {}
        self.linha_do_tempo = []  # (inicio, fim, pid, tid)
        self.eventos = []         # (tempo, descricao)

    def _criar_estrutura_fila(self, politica: str):
        if politica == "MULTIPLAS_FILAS":
            return FilaMultipla()
        return Fila()

    # Retorna (entidade, usa_quantum) conforme a política do nível
    def _selecionar_proximo(self, fila, politica: str, eh_processo: bool):
        if politica == "FCFS":
            return fila.remover(), False
        elif politica == "RR":
            return fila.remover(), True
        elif politica == "SJF":
            if eh_processo:
                # Soma demanda restante de todas as threads, inclusive futuras
                chave = lambda p: sum(t.remaining_cpu for t in p.threads)
            else:
                chave = lambda t: t.remaining_cpu
            return fila.remover_melhor(chave), False
        elif politica == "PRIORIDADE":
            return fila.remover_melhor(lambda x: x.priority), False
        elif politica == "MULTIPLAS_FILAS":
            item, eh_alta = fila.remover_proximo()
            return item, eh_alta
        else:
            raise ValueError(f"Política desconhecida: {politica}")

    def carregar(self, processos, politica_proc="FCFS", politica_thread="FCFS"):
        pids_vistos = set()
        for p in processos:
            if p.pid in pids_vistos:
                raise ValueError(f"PID duplicado: {p.pid}")
            pids_vistos.add(p.pid)
            p.resetar()

        self.tempo = 0
        self.processos = processos
        self.linha_do_tempo = []
        self.eventos = []
        self.fila_processos = self._criar_estrutura_fila(politica_proc)
        self.thread_suspensa = {}
        self.filas_threads = {
            p.pid: self._criar_estrutura_fila(politica_thread) for p in processos
        }

    def admitir_chegadas(self):
        for p in self.processos:
            for t in p.threads:
                if t.state == INDISPONIVEL and t.arrival <= self.tempo:
                    t.state = PRONTO
                    self.filas_threads[p.pid].adicionar(t)
                    self.eventos.append((self.tempo, f"Chegada P{p.pid}/T{t.tid}"))

                    if p.state == INDISPONIVEL:
                        p.state = PRONTO
                        self.fila_processos.adicionar(p)

    def acumular_espera(self):
        for p in self.processos:
            if p.state == PRONTO:
                p.wait_time += 1
            for t in p.threads:
                if t.state == PRONTO:
                    t.wait_time += 1

    def executar_1_ut(self, thread, processo):
        if thread.first_execution is None:
            thread.first_execution = self.tempo
        if processo.first_execution is None:
            processo.first_execution = self.tempo

        thread.state = EXECUTANDO
        processo.state = EXECUTANDO

        self.linha_do_tempo.append((self.tempo, self.tempo + 1, processo.pid, thread.tid))
        self.acumular_espera()

        thread.remaining_cpu -= 1
        processo.remaining_cpu -= 1
        self.tempo += 1

        # 1. Registra conclusões primeiro (regra da seção 3)
        if thread.remaining_cpu == 0:
            thread.state = CONCLUIDO
            thread.completion = self.tempo
            self.eventos.append((self.tempo, f"Conclusão P{processo.pid}/T{thread.tid}"))

        if all(t.remaining_cpu == 0 for t in processo.threads):
            processo.state = CONCLUIDO
            processo.completion = self.tempo
            self.eventos.append((self.tempo, f"Conclusão P{processo.pid}"))

    def todos_concluidos(self):
        return all(p.state == CONCLUIDO for p in self.processos)

    def executar(
        self,
        processos,
        politica_proc: str = "FCFS",
        politica_thread: str = "FCFS",
        quantum_proc: int = 2,
        quantum_thread: int = 2,
    ):
        self.carregar(processos, politica_proc, politica_thread)

        while not self.todos_concluidos():
            self.admitir_chegadas()

            if self.fila_processos.esta_vazia():
                self.linha_do_tempo.append((self.tempo, self.tempo + 1, None, None))
                self.tempo += 1
                continue

            processo, proc_usa_quantum = self._selecionar_proximo(
                self.fila_processos, politica_proc, eh_processo=True
            )
            if proc_usa_quantum:
                processo.quantum_left = quantum_proc

            fila_t = self.filas_threads[processo.pid]

            while not fila_t.esta_vazia() or processo.pid in self.thread_suspensa:
                if proc_usa_quantum and processo.quantum_left == 0:
                    break

                if processo.pid in self.thread_suspensa:
                    # Retoma a thread suspensa, com seu saldo de quantum
                    thread, thread_usa_quantum = self.thread_suspensa.pop(processo.pid)
                else:
                    thread, thread_usa_quantum = self._selecionar_proximo(
                        fila_t, politica_thread, eh_processo=False
                    )
                if thread_usa_quantum and thread.quantum_left == 0:
                    thread.quantum_left = quantum_thread

                while True:
                    self.executar_1_ut(thread, processo)
                    if proc_usa_quantum:
                        processo.quantum_left -= 1
                    if thread_usa_quantum:
                        thread.quantum_left -= 1

                    # 2. Admite chegadas deste instante antes de reinserir por quantum
                    self.admitir_chegadas()

                    t_terminou = thread.remaining_cpu == 0
                    p_terminou = processo.state == CONCLUIDO
                    q_proc_expirou = (not p_terminou) and proc_usa_quantum and processo.quantum_left == 0
                    q_thread_expirou = (not t_terminou) and thread_usa_quantum and thread.quantum_left == 0

                    # Registro dos eventos de fim de quantum (apenas se não concluiu neste instante)
                    if q_proc_expirou and q_thread_expirou:
                        self.eventos.append(
                            (self.tempo, f"Fim simultâneo de quantum P{processo.pid} e P{processo.pid}/T{thread.tid}")
                        )
                    elif q_proc_expirou:
                        self.eventos.append((self.tempo, f"Fim de quantum do processo P{processo.pid}"))
                    elif q_thread_expirou:
                        self.eventos.append((self.tempo, f"Fim de quantum da thread P{processo.pid}/T{thread.tid}"))

                    if t_terminou or q_proc_expirou or q_thread_expirou:
                        break

                # 3. Reinsere a thread se ainda não terminou
                if thread.remaining_cpu > 0:
                    thread.state = PRONTO
                    if thread_usa_quantum and thread.quantum_left == 0:
                        # Quantum interno acabou: vai para o fim da fila
                        fila_t.adicionar(thread)
                    else:
                        # Suspensa pelo quantum do processo: guarda à parte
                        self.thread_suspensa[processo.pid] = (thread, thread_usa_quantum)

            # Destino do processo ao sair da CPU
            if processo.state != CONCLUIDO:
                if not fila_t.esta_vazia() or processo.pid in self.thread_suspensa:
                    processo.state = PRONTO
                    self.fila_processos.adicionar(processo)
                else:
                    # Sem threads prontas no momento, mas faltam threads futuras
                    processo.state = INDISPONIVEL

        return self.calcular_metricas()

    def calcular_metricas(self):
        duracao = self.tempo
        tempo_ocupado = sum(1 for _, _, pid, _ in self.linha_do_tempo if pid is not None)
        tempo_ocioso = duracao - tempo_ocupado
        utilizacao = (100.0 * tempo_ocupado / duracao) if duracao > 0 else 0.0

        # Trocas de processo e thread (excluindo primeiro despacho e intervalos ociosos)
        trocas_proc = 0
        trocas_thread = 0
        ultimo_par = None

        for _, _, pid, tid in self.linha_do_tempo:
            if pid is None:
                ultimo_par = None
                continue
            par_atual = (pid, tid)
            if ultimo_par is not None:
                if par_atual[0] != ultimo_par[0]:
                    trocas_proc += 1
                    trocas_thread += 1
                elif par_atual != ultimo_par:
                    trocas_thread += 1
            ultimo_par = par_atual

        respostas_p = [p.first_execution - p.arrival for p in self.processos]
        esperas_p = [p.wait_time for p in self.processos]
        retornos_p = [p.completion - p.arrival for p in self.processos]

        todas_threads = [t for p in self.processos for t in p.threads]
        respostas_t = [t.first_execution - t.arrival for t in todas_threads]
        esperas_t = [t.wait_time for t in todas_threads]
        retornos_t = [t.completion - t.arrival for t in todas_threads]

        return {
            "duracao": duracao,
            "tempo_ocupado": tempo_ocupado,
            "tempo_ocioso": tempo_ocioso,
            "utilizacao_cpu": utilizacao,
            "vazao_processos": len(self.processos) / duracao if duracao > 0 else 0.0,
            "vazao_threads": len(todas_threads) / duracao if duracao > 0 else 0.0,
            "trocas_processo": trocas_proc,
            "trocas_thread": trocas_thread,
            "media_resposta_proc": sum(respostas_p) / len(respostas_p),
            "media_espera_proc": sum(esperas_p) / len(esperas_p),
            "media_retorno_proc": sum(retornos_p) / len(retornos_p),
            "media_resposta_thread": sum(respostas_t) / len(respostas_t),
            "media_espera_thread": sum(esperas_t) / len(esperas_t),
            "media_retorno_thread": sum(retornos_t) / len(retornos_t),
        }

    def mostrar_linha_do_tempo(self, incluir_eventos=False):
        blocos = []
        for ini, fim, pid, tid in self.linha_do_tempo:
            if blocos and blocos[-1][2:] == (pid, tid) and blocos[-1][1] == ini:
                blocos[-1] = (blocos[-1][0], fim, pid, tid)
            else:
                blocos.append((ini, fim, pid, tid))

        for ini, fim, pid, tid in blocos:
            if pid is None:
                print(f"[{ini}, {fim}) OCIOSA")
            else:
                print(f"[{ini}, {fim}) P{pid}/T{tid}")

        if incluir_eventos:
            print("\nEventos registrados:")
            for tempo, desc in self.eventos:
                print(f"  t={tempo}: {desc}")

    def exibir_relatorio(self, titulo="SIMULAÇÃO", incluir_eventos=False):
        m = self.calcular_metricas()
        print(f"\n{titulo}")
        print("-" * 55)

        print("Linha do tempo:")
        self.mostrar_linha_do_tempo(incluir_eventos=False)

        if incluir_eventos:
            print("-" * 55)
            print("Eventos de fim de quantum:")
            eventos_q = [(t, d) for t, d in self.eventos if "quantum" in d.lower()]
            if eventos_q:
                for t, desc in eventos_q:
                    print(f"  t={t} -> {desc}")
            else:
                print("  Nenhum")

        print("-" * 55)
        print(f"{'Entidade':<9} {'Cheg':>4} {'Dem':>4} {'Ini':>4} {'Fim':>4} {'Resp':>4} {'Esp':>4} {'Ret':>4}")
        print("-" * 55)
        for p in self.processos:
            resp_p = p.first_execution - p.arrival
            ret_p = p.completion - p.arrival
            print(f"P{p.pid:<8} {p.arrival:>4} {p.total_cpu_demand:>4} {p.first_execution:>4} {p.completion:>4} {resp_p:>4} {p.wait_time:>4} {ret_p:>4}")
            for t in p.threads:
                resp_t = t.first_execution - t.arrival
                ret_t = t.completion - t.arrival
                nome_t = f"P{p.pid}/T{t.tid}"
                print(f"  {nome_t:<7} {t.arrival:>4} {t.cpu_demand:>4} {t.first_execution:>4} {t.completion:>4} {resp_t:>4} {t.wait_time:>4} {ret_t:>4}")

        print("-" * 55)
        print(f"Duração: {m['duracao']} u.t. | Ocupada: {m['tempo_ocupado']} u.t. | Ociosa: {m['tempo_ocioso']} u.t. | CPU: {m['utilizacao_cpu']:.1f}%")
        print(f"Vazão: {m['vazao_processos']:.3f} proc/u.t. | {m['vazao_threads']:.3f} threads/u.t.")
        print(f"Trocas: {m['trocas_processo']} processos | {m['trocas_thread']} threads")
        print(f"Média Processos -> Resp: {m['media_resposta_proc']:.2f} | Esp: {m['media_espera_proc']:.2f} | Ret: {m['media_retorno_proc']:.2f}")
        print(f"Média Threads   -> Resp: {m['media_resposta_thread']:.2f} | Esp: {m['media_espera_thread']:.2f} | Ret: {m['media_retorno_thread']:.2f}")
        print("-" * 55)