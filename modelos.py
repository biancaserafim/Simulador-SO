
from dataclasses import dataclass, field


@dataclass
class TCB:
    tid: int
    pid: int
    arrival: int
    priority: int
    cpu_demand: int
    remaining_cpu: int
    state: str = "não chegou"
    first_execution: int | None = None
    completion: int | None = None


@dataclass
class PCB:
    pid: int
    arrival: int
    priority: int
    threads: list[TCB] = field(default_factory=list)
    total_cpu_demand: int = 0
    remaining_cpu: int = 0
    state: str = "não chegou"
    first_execution: int | None = None
    completion: int | None = None
