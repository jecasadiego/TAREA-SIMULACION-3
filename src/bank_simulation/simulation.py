"""
Módulo de Simulación del Banco de Colombia.
Contiene la lógica central utilizando SimPy para modelar las colas, las llegadas
globales de clientes y la atención en cajeros.
"""
import random
import simpy
from typing import List

from bank_simulation.config import (
    SimulationConfig,
    OPERACION_RETIRO,
    OPERACION_PAGO,
    PROBABILIDADES_TIPO,
    TIEMPOS_MEDIOS,
)
from bank_simulation.domain import Cliente, Cajero, ReplicaResult


class SimPyCajero:
    """Envoltura de SimPy para un recurso de cajero."""
    def __init__(self, env: simpy.Environment, domain_cajero: Cajero):
        self.env = env
        self.domain = domain_cajero
        self.resource = simpy.Resource(env, capacity=1)

    @property
    def queue_length(self) -> int:
        """Longitud de la cola más el cliente en atención."""
        return len(self.resource.queue) + self.resource.count


def cliente_proceso(
    env: simpy.Environment,
    cliente: Cliente,
    cajeros_compatibles: List[SimPyCajero],
    resultados_clientes: List[Cliente]
):
    """Proceso de SimPy que simula el ciclo de vida de un cliente."""
    # Seleccionar el cajero con la cola más corta
    cajero_seleccionado = min(cajeros_compatibles, key=lambda c: c.queue_length)
    cliente.cajero_id = cajero_seleccionado.domain.id

    # Solicitar el cajero
    with cajero_seleccionado.resource.request() as req:
        # Esperar en cola
        yield req
        cliente.t_inicio_servicio = env.now

        # Obtener tiempo de servicio
        mediana_servicio, _ = TIEMPOS_MEDIOS[cliente.operacion][cliente.tipo_usuario]
        # Generar tiempo de servicio exponencial
        tiempo_servicio = random.expovariate(1.0 / mediana_servicio)

        # Simular tiempo de atención
        yield env.timeout(tiempo_servicio)

        cliente.t_fin_servicio = env.now
        
        # Registrar métricas en el cajero de dominio
        cajero_seleccionado.domain.tiempo_ocupado += tiempo_servicio
        cajero_seleccionado.domain.clientes_atendidos += 1
        
        # Guardar cliente
        resultados_clientes.append(cliente)


def generador_llegadas(
    env: simpy.Environment,
    config: SimulationConfig,
    cajeros: List[SimPyCajero],
    resultados_clientes: List[Cliente]
):
    """Generador global de llegadas de clientes al banco."""
    cliente_id = 1
    arrival_rate = config.get_arrival_rate()

    while True:
        # Generar tiempo hasta la siguiente llegada (exponencial)
        tiempo_entre_arribos = random.expovariate(arrival_rate)
        yield env.timeout(tiempo_entre_arribos)

        t_arribo = env.now
        if t_arribo >= config.sim_time:
            break

        # 1. Determinar operación (retiro o pago)
        operacion = (
            OPERACION_RETIRO
            if random.random() < config.p_retiro
            else OPERACION_PAGO
        )

        # 2. Determinar tipo de velocidad (Rápido, Normal, Lento, Muy Lento)
        probs_tipo = PROBABILIDADES_TIPO[operacion]
        r = random.random()
        acumulado = 0.0
        tipo_usuario = list(probs_tipo.keys())[-1]  # Por defecto por seguridad
        for tipo, prob in probs_tipo.items():
            acumulado += prob
            if r <= acumulado:
                tipo_usuario = tipo
                break

        # Crear entidad cliente
        cliente = Cliente(
            id=cliente_id,
            operacion=operacion,
            tipo_usuario=tipo_usuario,
            t_arribo=t_arribo,
        )

        # 3. Filtrar cajeros compatibles
        cajeros_compatibles = [
            c for c in cajeros if operacion in c.domain.operaciones_permitidas
        ]

        if cajeros_compatibles:
            # Iniciar proceso del cliente
            env.process(
                cliente_proceso(env, cliente, cajeros_compatibles, resultados_clientes)
            )
            cliente_id += 1


def run_replica(replica_id: int, config: SimulationConfig, config_name: str) -> ReplicaResult:
    """Ejecuta una réplica individual de la simulación con una semilla específica."""
    # Configurar semilla reproducible
    # La semilla de cada réplica es única pero predecible a partir de la semilla base
    seed_value = config.seed + replica_id
    random.seed(seed_value)

    env = simpy.Environment()

    # Inicializar cajeros de dominio
    cajeros_dominio = []
    if config.es_mixto:
        for idx in range(1, config.num_cajeros + 1):
            cajeros_dominio.append(
                Cajero(id=idx, es_mixto=True, operaciones_permitidas=[OPERACION_RETIRO, OPERACION_PAGO])
            )
    else:
        # Especializados
        idx = 1
        for _ in range(config.cajeros_retiro):
            cajeros_dominio.append(
                Cajero(id=idx, es_mixto=False, operaciones_permitidas=[OPERACION_RETIRO])
            )
            idx += 1
        for _ in range(config.cajeros_pago):
            cajeros_dominio.append(
                Cajero(id=idx, es_mixto=False, operaciones_permitidas=[OPERACION_PAGO])
            )
            idx += 1

    # Crear cajeros en SimPy
    cajeros_simpy = [SimPyCajero(env, c) for c in cajeros_dominio]
    clientes_resultados: List[Cliente] = []

    # Iniciar generador
    env.process(generador_llegadas(env, config, cajeros_simpy, clientes_resultados))

    # Ejecutar simulación
    env.run(until=config.sim_time)

    # Devolver resultados
    return ReplicaResult(
        replica_id=replica_id,
        config_name=config_name,
        p_retiro=config.p_retiro,
        clientes=clientes_resultados,
        cajeros=[c.domain for c in cajeros_simpy],
        tiempo_simulacion_real=config.sim_time,
    )
