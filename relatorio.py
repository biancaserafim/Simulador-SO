
from simulador import Simulador
from entrada import carregar_json

processos = carregar_json("carga_exemplo.json")

sim = Simulador()

sim.executar(
    processos,
    politica_proc="RR",
    politica_thread="RR"
)

sim.exibir_relatorio("VALIDAÇÃO RR", incluir_eventos=True)
