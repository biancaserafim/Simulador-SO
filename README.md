# Simulador-SO — Escalonamento em dois níveis

Simulador de escalonamento de processos e threads em uma CPU, desenvolvido em Python para a disciplina de **Sistemas Operacionais 1** (IFSULDEMINAS — Campus Machado).

**Autores:** Bianca Serafim e Ruan Viana

---

## Sumário

- [Modelo](#modelo)
- [Requisitos](#requisitos)
- [Como executar](#como-executar)
  - [Uma configuração (demonstração)](#uma-configuração-demonstração)
  - [Comparar duas configurações](#comparar-duas-configurações)
  - [As 25 combinações de uma carga](#as-25-combinações-de-uma-carga)
  - [Teste de quantum (RR/RR)](#teste-de-quantum-rrrr)
- [Testes](#testes)
- [Formato das cargas](#formato-das-cargas)
- [Cargas incluídas](#cargas-incluídas)
- [Parâmetros dos experimentos](#parâmetros-dos-experimentos)
- [Medição do tempo real de execução](#medição-do-tempo-real-de-execução)
- [Estrutura do projeto](#estrutura-do-projeto)

---

## Modelo

- Uma CPU, tempos inteiros em unidades de tempo (u.t.), sem E/S e com troca de contexto de custo zero.
- O **escalonador externo** escolhe um processo pronto e o **interno** escolhe uma thread pronta desse processo.
- Cinco políticas, implementadas nos dois níveis: `FCFS`, `SJF`, `PRIORIDADE`, `RR` e `MULTIPLAS_FILAS`.
- **Prioridade:** menor valor numérico = maior prioridade. Em Múltiplas Filas, prioridade 1 vai para a fila alta (RR) e as demais para a fila normal (FCFS).
- Os quanta de processos e de threads são configuráveis separadamente.

## Requisitos

- Python 3.10 ou superior
- `matplotlib`, usado apenas no gráfico do teste de quantum:

```bash
pip install matplotlib
```

## Como executar

Abra o terminal na pasta do projeto (no VS Code: <kbd>Ctrl</kbd> + <kbd>'</kbd>) e use os comandos abaixo.

> **Windows:** se `python` não funcionar, use `py`.

### Uma configuração (demonstração)

```bash
python main.py carga_variada.json --proc RR --thread SJF --qp 2 --qt 2
```

Mostra a linha do tempo, os eventos de fim de quantum, os dados de cada processo e thread e as métricas gerais.

| Parâmetro  | Significado                  | Padrão |
|------------|------------------------------|--------|
| `--proc`   | Política dos processos       | `FCFS` |
| `--thread` | Política das threads         | `FCFS` |
| `--qp`     | Quantum dos processos (u.t.) | `2`    |
| `--qt`     | Quantum das threads (u.t.)   | `2`    |

### Comparar duas configurações

Os parâmetros terminados em `2` definem a segunda execução. O que não for informado é herdado da primeira.

```bash
python main.py carga_variada.json --proc RR --thread RR --qp 2 --qt 2 --qp2 4
python main.py carga_variada.json --proc RR --thread FCFS --proc2 SJF
```

### As 25 combinações de uma carga

```bash
python experimentos.py carga_exemplo.json --qp 2 --qt 2 --saida resultados_experimentos.csv
python experimentos.py carga_variada.json --qp 2 --qt 2 --saida resultados_carga_variada.csv
```

Cada linha do CSV identifica a carga, as duas políticas, os dois quanta, o tempo real (mediana) e todas as métricas.

### Teste de quantum (RR/RR)

```bash
python experimento_quantum.py carga_exemplo.json --nivel processos --fixo 2
```

Varia o quantum de um nível (padrão: 1, 2, 3, 4, 5, 6 e 8) mantendo o outro fixo. Gera `resultados_quantum.csv` e `resultados_quantum.png` (gráfico de linhas).

- Use `--nivel threads` para variar o quantum das threads.
- Use `--quanta 1 2 4` para escolher os valores.

## Testes

```bash
python testes.py
```

Os testes cobrem:

- validação manual (FCFS/FCFS);
- exemplo de interação entre quanta (RR com quantum 2 e 3);
- SJF e Prioridade sem preempção;
- empates;
- chegada no fim do quantum;
- thread futura com ociosidade;
- Múltiplas Filas;
- retomada de thread suspensa;
- trocas com intervalo ocioso;
- tempos de espera.

## Formato das cargas

### JSON

```json
{
  "processos": [
    {
      "pid": 1, "arrival": 0, "priority": 1,
      "threads": [
        {"tid": 1, "arrival": 0, "priority": 1, "cpu_demand": 3},
        {"tid": 2, "arrival": 2, "priority": 2, "cpu_demand": 2}
      ]
    }
  ]
}
```

### CSV (uma linha por thread)

```csv
pid,process_arrival,process_priority,tid,thread_arrival,thread_priority,cpu_demand
1,0,1,1,0,1,3
1,0,1,2,2,2,2
```

### Validações na leitura

- PIDs únicos e TIDs únicos dentro de cada processo.
- Chegadas não negativas, demandas positivas e prioridades inteiras maiores ou iguais a 1.
- Cada processo tem pelo menos uma thread, e nenhuma thread chega antes do seu processo.
- A demanda total do processo é a soma das demandas das suas threads.

## Cargas incluídas

| Arquivo                        | Descrição |
|--------------------------------|-----------|
| `carga_exemplo.json` / `.csv`  | Carga pequena com 2 processos e 3 threads |
| `carga_variada.json`           | 6 processos, múltiplas threads, thread chegando depois do processo e intervalo de ociosidade |

As cargas são fixas, sem geração aleatória, então os resultados são reproduzíveis.

## Parâmetros dos experimentos

- **25 combinações por carga**, com quantum de processos = 2 u.t. e quantum de threads = 2 u.t.
- **Teste de quantum:** RR/RR na carga de exemplo, quantum de processos de 1 a 8 e quantum de threads fixo em 2.

## Medição do tempo real de execução

- Relógio monotônico `time.perf_counter_ns()`.
- 5 repetições por configuração, reiniciando o estado a cada uma; a mediana em ms é registrada.
- A carga é copiada antes de iniciar o cronômetro. Leitura de arquivos, impressão e gráficos ficam fora da medição.
- **Ambiente:** Python, Windows 10 Pro, AMD Ryzen 3 2200G, 16 GB DDR4, SSD.

## Estrutura do projeto

| Arquivo                  | Função |
|--------------------------|--------|
| `modelos.py`             | Classes PCB e TCB e estados das entidades |
| `filas.py`               | Fila FIFO e fila dupla de Múltiplas Filas |
| `simulador.py`           | Núcleo da simulação, linha do tempo e métricas |
| `entrada.py`             | Leitura e validação de cargas em JSON e CSV |
| `main.py`                | Execução e comparação de configurações |
| `experimentos.py`        | As 25 combinações e medição do tempo real |
| `experimento_quantum.py` | Efeito do quantum com CSV e gráfico |
| `graficos.py`            | Gráficos de barras dos resultados |
| `testes.py`              | Testes de validação |
