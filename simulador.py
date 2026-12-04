
class Simulador:
    def __init__(self):
        self.tempo = 0

    # Avança o relógio em uma unidade
    def avancar_tempo(self):
        self.tempo += 1

    # Executa uma unidade de CPU da thread
    def executar_thread(self, thread, processo):

        if thread.remaining_cpu > 0:

            # Registra a primeira execução da thread
            if thread.first_execution is None:
                thread.first_execution = self.tempo

            # Registra a primeira execução do processo
            if processo.first_execution is None:
                processo.first_execution = self.tempo

            # Atualiza os estados
            thread.state = "executando"
            processo.state = "executando"

            # Desconta uma unidade de CPU
            thread.remaining_cpu -= 1
            self.avancar_tempo()

            # Verifica se a thread terminou
            if thread.remaining_cpu == 0:
                thread.state = "concluída"
                thread.completion = self.tempo

            # Atualiza o tempo restante do processo
            processo.total_cpu_demand = sum(
                t.cpu_demand for t in processo.threads
            )

            processo.remaining_cpu = sum(
                t.remaining_cpu for t in processo.threads
            )

            # Verifica se todas as threads terminaram
            if all(t.remaining_cpu == 0 for t in processo.threads):
                processo.state = "concluído"
                processo.completion = self.tempo
