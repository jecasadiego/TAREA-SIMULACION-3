"""
Módulo de Dominio para la Simulación del Banco de Colombia.
Contiene las clases base y estructuras de datos para representar Clientes,
Cajeros y los resultados de cada réplica.
"""
from dataclasses import dataclass, field
from typing import List, Optional

@dataclass
class Cliente:
    """Representa un cliente que llega al banco."""
    id: int
    operacion: str               # 'RETIRO' o 'PAGO'
    tipo_usuario: str            # 'RAPIDO', 'NORMAL', 'LENTO', 'MUY_LENTO'
    t_arribo: float              # Tiempo en el que llega al banco (minutos)
    t_inicio_servicio: float = 0.0  # Tiempo en el que empieza a ser atendido
    t_fin_servicio: float = 0.0     # Tiempo en el que termina su atención
    cajero_id: int = -1          # ID del cajero que lo atendió

    @property
    def tiempo_espera(self) -> float:
        """Tiempo que el cliente esperó en la cola."""
        return max(0.0, self.t_inicio_servicio - self.t_arribo)

    @property
    def tiempo_servicio(self) -> float:
        """Tiempo neto que tomó su atención en el cajero."""
        return max(0.0, self.t_fin_servicio - self.t_inicio_servicio)

    @property
    def tiempo_sistema(self) -> float:
        """Tiempo total transcurrido desde la llegada hasta la salida."""
        return max(0.0, self.t_fin_servicio - self.t_arribo)


@dataclass
class Cajero:
    """Representa a un cajero del banco dentro del modelo de dominio."""
    id: int
    es_mixto: bool
    operaciones_permitidas: List[str]
    tiempo_ocupado: float = 0.0
    clientes_atendidos: int = 0


@dataclass
class ReplicaResult:
    """Almacena todos los datos recopilados en una sola réplica (corrida)."""
    replica_id: int
    config_name: str
    p_retiro: float
    clientes: List[Cliente] = field(default_factory=list)
    cajeros: List[Cajero] = field(default_factory=list)
    tiempo_simulacion_real: float = 480.0
