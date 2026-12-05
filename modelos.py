from dataclasses import dataclass, field

INDISPONIVEL = "indisponivel"
PRONTO = "pronto"
EXECUTANDO = "executando"
CONCLUIDO = "concluido"


@dataclass
class TCB:
    tid: int
    pid: int
    arrival: int
    priority: int
    cpu_demand: int
    remaining_cpu: int | None = None
    state: str = INDISPONIVEL
    first_execution: int | None = None
    completion: int | None = None
    wait_time: int = 0
    quantum_left: int = 0

    def __post_init__(self):
        if self.arrival < 0:
            raise ValueError(f"Chegada inválida para T{self.tid}: {self.arrival}")
        if self.cpu_demand <= 0:
            raise ValueError(f"Demanda inválida para T{self.tid}: {self.cpu_demand}")
        if self.priority < 1:
            raise ValueError(f"Prioridade inválida para T{self.tid}: {self.priority}")
        if self.remaining_cpu is None:
            self.remaining_cpu = self.cpu_demand

    def resetar(self):
        self.remaining_cpu = self.cpu_demand
        self.state = INDISPONIVEL
        self.first_execution = None
        self.completion = None
        self.wait_time = 0
        self.quantum_left = 0


@dataclass
class PCB:
    pid: int
    arrival: int
    priority: int
    threads: list[TCB] = field(default_factory=list)
    total_cpu_demand: int | None = None
    remaining_cpu: int = 0
    state: str = INDISPONIVEL
    first_execution: int | None = None
    completion: int | None = None
    wait_time: int = 0
    quantum_left: int = 0

    def validar(self):
        if self.arrival < 0:
            raise ValueError(f"Chegada inválida para P{self.pid}: {self.arrival}")
        if self.priority < 1:
            raise ValueError(f"Prioridade inválida para P{self.pid}: {self.priority}")
        if not self.threads:
            raise ValueError(f"Processo P{self.pid} deve ter pelo menos uma thread.")

        tids_vistos = set()
        soma_demandas = 0
        for t in self.threads:
            if t.tid in tids_vistos:
                raise ValueError(f"TID duplicado {t.tid} no processo P{self.pid}.")
            if t.pid != self.pid:
                raise ValueError(
                    f"Thread T{t.tid} informa PID {t.pid}, mas pertence ao processo P{self.pid}."
                )
            if t.arrival < self.arrival:
                raise ValueError(
                    f"Thread P{self.pid}/T{t.tid} chega em {t.arrival}, antes do processo ({self.arrival})."
                )
            tids_vistos.add(t.tid)
            soma_demandas += t.cpu_demand

        if self.total_cpu_demand is not None and self.total_cpu_demand != soma_demandas:
            raise ValueError(
                f"Demanda total informada ({self.total_cpu_demand}) diverge da soma das threads ({soma_demandas}) em P{self.pid}."
            )
        self.total_cpu_demand = soma_demandas
        self.remaining_cpu = soma_demandas

    def resetar(self):
        self.validar()
        self.state = INDISPONIVEL
        self.first_execution = None
        self.completion = None
        self.wait_time = 0
        self.quantum_left = 0
        for t in self.threads:
            t.resetar()