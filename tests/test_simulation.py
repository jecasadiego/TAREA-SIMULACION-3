"""
Tests unitarios básicos para verificar la consistencia del simulador.
"""
import pytest
from bank_simulation.config import SimulationConfig, OPERACION_RETIRO, OPERACION_PAGO
from bank_simulation.simulation import run_replica
from bank_simulation.experiments import get_configurations

def test_simulation_config_arrival_rate():
    """Valida que la tasa de arribos se calcule correctamente y sea un número positivo."""
    config = SimulationConfig(p_retiro=0.5)
    rate = config.get_arrival_rate()
    assert rate > 0
    assert isinstance(rate, float)

def test_run_replica_mixto():
    """Valida la ejecución de una réplica en configuración mixta y que se atiendan clientes."""
    config = SimulationConfig(p_retiro=0.5, num_cajeros=3, es_mixto=True, sim_time=100.0)
    res = run_replica(replica_id=1, config=config, config_name="Test Mixto")
    
    assert res.replica_id == 1
    assert len(res.cajeros) == 3
    assert all(c.es_mixto for c in res.cajeros)
    # Deberíamos tener clientes si el tiempo es 100 minutos y la tasa es positiva
    assert len(res.clientes) > 0

def test_run_replica_especializado():
    """Valida que los cajeros especializados solo atiendan transacciones permitidas."""
    config = SimulationConfig(
        p_retiro=0.5, 
        num_cajeros=3, 
        cajeros_retiro=1, 
        cajeros_pago=2, 
        es_mixto=False, 
        sim_time=100.0
    )
    res = run_replica(replica_id=1, config=config, config_name="Test Especializado")
    
    assert len(res.cajeros) == 3
    # Verificar que el cajero 1 solo tiene permitidos retiros y los demás pagos
    cajero_1 = next(c for c in res.cajeros if c.id == 1)
    assert cajero_1.operaciones_permitidas == [OPERACION_RETIRO]
    
    # Verificar que los clientes asignados al cajero 1 solo hicieron retiros
    clientes_c1 = [c for c in res.clientes if c.cajero_id == 1]
    for cliente in clientes_c1:
        assert cliente.operacion == OPERACION_RETIRO
