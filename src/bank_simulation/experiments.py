"""
Módulo de Experimentos para la Simulación del Banco de Colombia.
Orquesta la ejecución de múltiples réplicas y escenarios paramétricos
para las diferentes configuraciones del banco.
"""
from typing import List, Dict
from bank_simulation.config import SimulationConfig, NUM_REPLICAS
from bank_simulation.domain import ReplicaResult
from bank_simulation.simulation import run_replica

def get_configurations(p_retiro: float) -> Dict[str, SimulationConfig]:
    """Genera las configuraciones de cajeros a evaluar para un p_retiro dado."""
    return {
        "1. Tres Mixtos (3M)": SimulationConfig(
            p_retiro=p_retiro,
            num_cajeros=3,
            es_mixto=True
        ),
        "2. Especializado (1R - 2P)": SimulationConfig(
            p_retiro=p_retiro,
            num_cajeros=3,
            cajeros_retiro=1,
            cajeros_pago=2,
            es_mixto=False
        ),
        "3. Especializado (2R - 1P)": SimulationConfig(
            p_retiro=p_retiro,
            num_cajeros=3,
            cajeros_retiro=2,
            cajeros_pago=1,
            es_mixto=False
        ),
        # Configuraciones opcionales con 4 cajeros para evaluar si se justifica
        "4. Cuatro Mixtos (4M)": SimulationConfig(
            p_retiro=p_retiro,
            num_cajeros=4,
            es_mixto=True
        ),
        "5. Especializado (2R - 2P)": SimulationConfig(
            p_retiro=p_retiro,
            num_cajeros=4,
            cajeros_retiro=2,
            cajeros_pago=2,
            es_mixto=False
        ),
    }

def run_all_experiments(p_retiro_scenarios: List[float], num_replicas: int = NUM_REPLICAS) -> List[ReplicaResult]:
    """
    Ejecuta todas las simulaciones para los escenarios de p_retiro y las
    configuraciones definidas.
    """
    all_results: List[ReplicaResult] = []
    
    for p_retiro in p_retiro_scenarios:
        configs = get_configurations(p_retiro)
        for name, config in configs.items():
            for rep_id in range(1, num_replicas + 1):
                res = run_replica(replica_id=rep_id, config=config, config_name=name)
                all_results.append(res)
                
    return all_results
