"""
Módulo de Configuración para la Simulación del Banco de Colombia.
Contiene todas las constantes del sistema, probabilidades y parámetros operacionales.
"""
from dataclasses import dataclass, field
from typing import Dict, Tuple

# Constantes de Operación y Tiempos
SIM_TIME: float = 480.0  # Duración de un día laboral en minutos (8 horas)
NUM_REPLICAS: int = 30    # Número de réplicas a ejecutar por escenario
WAIT_THRESHOLD: float = 5.0  # Umbral máximo aceptable de espera (minutos)
BASE_SEED: int = 42      # Semilla base para reproducibilidad

# Definición de Clases y Velocidades
OPERACION_RETIRO = "RETIRO"
OPERACION_PAGO = "PAGO"

TIPOS_CLIENTE = ["RAPIDO", "NORMAL", "LENTO", "MUY_LENTO"]

# Tabla 1: Tiempos medios de servicio y llegada (en minutos)
# Estructura: {Operacion: {Tipo: (medio_servicio, medio_llegada)}}
TIEMPOS_MEDIOS: Dict[str, Dict[str, Tuple[float, float]]] = {
    OPERACION_RETIRO: {
        "RAPIDO": (1.0, 1.0),
        "NORMAL": (2.0, 2.0),
        "LENTO": (3.0, 3.0),
        "MUY_LENTO": (4.0, 3.0),
    },
    OPERACION_PAGO: {
        "RAPIDO": (3.0, 1.0),
        "NORMAL": (3.0, 2.0),
        "LENTO": (5.0, 3.0),
        "MUY_LENTO": (7.0, 4.0),
    }
}

# Tabla 2: Probabilidades por tipo de usuario
# Estructura: {Operacion: {Tipo: probabilidad}}
PROBABILIDADES_TIPO: Dict[str, Dict[str, float]] = {
    OPERACION_RETIRO: {
        "RAPIDO": 0.23,
        "NORMAL": 0.40,
        "LENTO": 0.17,
        "MUY_LENTO": 0.20,
    },
    OPERACION_PAGO: {
        "RAPIDO": 0.10,
        "NORMAL": 0.20,
        "LENTO": 0.30,
        "MUY_LENTO": 0.40,
    }
}

@dataclass
class SimulationConfig:
    """Configuración ejecutable para un escenario de simulación."""
    p_retiro: float  # Probabilidad de que un cliente haga un Retiro (1 - p_retiro para Pago)
    num_cajeros: int = 3
    cajeros_retiro: int = 3  # Solo relevante si no es mixto
    cajeros_pago: int = 0    # Solo relevante si no es mixto
    es_mixto: bool = True
    sim_time: float = SIM_TIME
    seed: int = BASE_SEED

    def get_arrival_rate(self) -> float:
        """
        Calcula la tasa global de llegadas (lambda) a partir de la mezcla de probabilidades.
        La tasa global se define como la suma ponderada de las tasas de llegada de cada tipo,
        o alternativamente como el inverso de la media ponderada del tiempo entre arribos.
        Siguiendo la estrategia de flujo global solicitada:
        T_global = sum_{c,s} P(c,s) * T_llegada_{c,s}
        Tasa_global = 1 / T_global
        """
        t_global = 0.0
        for op, p_op in [(OPERACION_RETIRO, self.p_retiro), (OPERACION_PAGO, 1.0 - self.p_retiro)]:
            for tipo, prob_tipo in PROBABILIDADES_TIPO[op].items():
                _, t_llegada = TIEMPOS_MEDIOS[op][tipo]
                p_joint = p_op * prob_tipo
                t_global += p_joint * t_llegada
        return 1.0 / t_global if t_global > 0 else 1.0
