"""
Módulo de Métricas para la Simulación del Banco de Colombia.
Procesa los resultados en bruto de las réplicas para calcular estadísticas
agregadas y generar las 7 tablas obligatorias del reporte.
"""
import numpy as np
import pandas as pd
from typing import List, Dict, Tuple
from bank_simulation.domain import ReplicaResult, Cliente
from bank_simulation.config import WAIT_THRESHOLD

def extract_flat_client_data(results: List[ReplicaResult]) -> pd.DataFrame:
    """Convierte los resultados de clientes de las réplicas en un DataFrame plano."""
    records = []
    for res in results:
        for c in res.clientes:
            records.append({
                "replica_id": res.replica_id,
                "config_name": res.config_name,
                "p_retiro": res.p_retiro,
                "cliente_id": c.id,
                "operacion": c.operacion,
                "tipo_usuario": c.tipo_usuario,
                "t_arribo": c.t_arribo,
                "t_inicio_servicio": c.t_inicio_servicio,
                "t_fin_servicio": c.t_fin_servicio,
                "tiempo_espera": c.tiempo_espera,
                "tiempo_servicio": c.tiempo_servicio,
                "tiempo_sistema": c.tiempo_sistema,
                "cajero_id": c.cajero_id
            })
    return pd.DataFrame(records)

def extract_flat_cashier_data(results: List[ReplicaResult]) -> pd.DataFrame:
    """Convierte los resultados de cajeros de las réplicas en un DataFrame plano."""
    records = []
    for res in results:
        for caj in res.cajeros:
            # Calcular porcentaje de utilización (tiempo ocupado / tiempo de simulación)
            utilizacion = (caj.tiempo_ocupado / res.tiempo_simulacion_real)
            records.append({
                "replica_id": res.replica_id,
                "config_name": res.config_name,
                "p_retiro": res.p_retiro,
                "cajero_id": caj.id,
                "es_mixto": caj.es_mixto,
                "operaciones_permitidas": ",".join(caj.operaciones_permitidas),
                "tiempo_ocupado": caj.tiempo_ocupado,
                "clientes_atendidos": caj.clientes_atendidos,
                "utilizacion": min(1.0, utilizacion)  # Prevenir > 1.0 por redondeo numérico
            })
    return pd.DataFrame(records)

def compute_replica_summary(df_clients: pd.DataFrame, df_cashiers: pd.DataFrame) -> pd.DataFrame:
    """Tabla 2: Resumen detallado por réplica y configuración."""
    if df_clients.empty:
        return pd.DataFrame()
        
    # Agrupar por escenario de p_retiro, configuración y réplica
    grp = df_clients.groupby(["p_retiro", "config_name", "replica_id"])
    
    summary = grp.agg(
        clientes_atendidos=("cliente_id", "count"),
        espera_promedio=("tiempo_espera", "mean"),
        servicio_promedio=("tiempo_servicio", "mean"),
        tiempo_sistema_promedio=("tiempo_sistema", "mean"),
        espera_maxima=("tiempo_espera", "max")
    ).reset_index()
    
    # Calcular percentiles usando funciones personalizadas en apply
    percentiles = grp["tiempo_espera"].apply(lambda x: pd.Series({
        "espera_p50": np.percentile(x, 50) if len(x) > 0 else 0.0,
        "espera_p90": np.percentile(x, 90) if len(x) > 0 else 0.0,
        "espera_p95": np.percentile(x, 95) if len(x) > 0 else 0.0
    })).unstack().reset_index()
    
    summary = pd.merge(summary, percentiles, on=["p_retiro", "config_name", "replica_id"])
    
    # Conteo por operación
    ops = df_clients.groupby(["p_retiro", "config_name", "replica_id", "operacion"]).size().unstack(fill_value=0).reset_index()
    if "RETIRO" not in ops.columns: ops["RETIRO"] = 0
    if "PAGO" not in ops.columns: ops["PAGO"] = 0
    summary = pd.merge(summary, ops[["p_retiro", "config_name", "replica_id", "RETIRO", "PAGO"]], on=["p_retiro", "config_name", "replica_id"])
    summary.rename(columns={"RETIRO": "clientes_retiro", "PAGO": "clientes_pago"}, inplace=True)
    
    # Utilización promedio de los cajeros en la réplica
    caj_mean = df_cashiers.groupby(["p_retiro", "config_name", "replica_id"])["utilizacion"].mean().reset_index()
    caj_mean.rename(columns={"utilizacion": "utilizacion_promedio_cajeros"}, inplace=True)
    summary = pd.merge(summary, caj_mean, on=["p_retiro", "config_name", "replica_id"])
    
    return summary

def compute_config_summary(df_replica_summary: pd.DataFrame) -> pd.DataFrame:
    """Tabla 1: Resumen agregado por configuración y escenario (promedio de réplicas)."""
    if df_replica_summary.empty:
        return pd.DataFrame()
        
    grp = df_replica_summary.groupby(["p_retiro", "config_name"])
    return grp.agg(
        clientes_atendidos_prom=("clientes_atendidos", "mean"),
        espera_promedio_prom=("espera_promedio", "mean"),
        servicio_promedio_prom=("servicio_promedio", "mean"),
        tiempo_sistema_prom=("tiempo_sistema_promedio", "mean"),
        espera_max_prom=("espera_maxima", "mean"),
        espera_p50_prom=("espera_p50", "mean"),
        espera_p90_prom=("espera_p90", "mean"),
        espera_p95_prom=("espera_p95", "mean"),
        utilizacion_prom=("utilizacion_promedio_cajeros", "mean")
    ).reset_index()

def compute_users_by_type_all_cashiers(df_clients: pd.DataFrame) -> pd.DataFrame:
    """Tabla 3: Promedio de usuarios de cada tipo atendidos en todos los cajeros por configuración."""
    if df_clients.empty:
        return pd.DataFrame()
        
    # Contar total por replica
    df_counts = df_clients.groupby(["p_retiro", "config_name", "replica_id", "tipo_usuario"]).size().unstack(fill_value=0).reset_index()
    
    # Promediar sobre las réplicas
    grp = df_counts.groupby(["p_retiro", "config_name"])
    cols = [c for c in ["RAPIDO", "NORMAL", "LENTO", "MUY_LENTO"] if c in df_counts.columns]
    return grp[cols].mean().reset_index()

def compute_users_by_type_by_replica(df_clients: pd.DataFrame) -> pd.DataFrame:
    """Tabla 4: Conteo total de usuarios de cada tipo en cada réplica."""
    if df_clients.empty:
        return pd.DataFrame()
        
    df_counts = df_clients.groupby(["p_retiro", "config_name", "replica_id", "tipo_usuario"]).size().unstack(fill_value=0).reset_index()
    # Asegurar que todas las columnas existan
    for t in ["RAPIDO", "NORMAL", "LENTO", "MUY_LENTO"]:
        if t not in df_counts.columns:
            df_counts[t] = 0
    return df_counts[["p_retiro", "config_name", "replica_id", "RAPIDO", "NORMAL", "LENTO", "MUY_LENTO"]]

def compute_cashier_metrics(df_clients: pd.DataFrame, df_cashiers: pd.DataFrame) -> pd.DataFrame:
    """Tabla 5: Métricas detalladas por cajero individual (promedio de réplicas)."""
    if df_cashiers.empty:
        return pd.DataFrame()
        
    # Obtener tiempos promedios de espera y atención de clientes por cajero y réplica
    client_grp = df_clients.groupby(["p_retiro", "config_name", "replica_id", "cajero_id"])
    client_stats = client_grp.agg(
        espera_cajero=("tiempo_espera", "mean"),
        servicio_cajero=("tiempo_servicio", "mean")
    ).reset_index()
    
    # Combinar con los datos del cajero (utilización, atendidos)
    df_merged = pd.merge(df_cashiers, client_stats, on=["p_retiro", "config_name", "replica_id", "cajero_id"], how="left")
    df_merged.fillna(0.0, inplace=True)
    
    # Promediar sobre las réplicas
    grp = df_merged.groupby(["p_retiro", "config_name", "cajero_id"])
    cashier_summary = grp.agg(
        es_mixto=("es_mixto", "first"),
        operaciones_permitidas=("operaciones_permitidas", "first"),
        clientes_atendidos_prom=("clientes_atendidos", "mean"),
        utilizacion_prom=("utilizacion", "mean"),
        espera_promedio_cajero=("espera_cajero", "mean"),
        atencion_promedio_cajero=("servicio_cajero", "mean")
    ).reset_index()
    
    # Identificar el cajero con menor y mayor tiempo promedio de atención por configuración
    # Esto se puede hacer marcando en columnas auxiliares o por cálculo dinámico posterior.
    return cashier_summary

def compute_config_comparison(df_config_summary: pd.DataFrame) -> pd.DataFrame:
    """Tabla 6: Comparación directa de configuraciones para cada escenario de p_retiro."""
    if df_config_summary.empty:
        return pd.DataFrame()
        
    # Ordenar por p_retiro y tiempo de espera promedio ascendente
    comp = df_config_summary.copy()
    comp["cumple_sla"] = comp["espera_promedio_prom"] <= WAIT_THRESHOLD
    comp = comp.sort_values(by=["p_retiro", "espera_promedio_prom"])
    return comp

def generate_recommendations(df_config_summary: pd.DataFrame, df_cashier_metrics: pd.DataFrame) -> pd.DataFrame:
    """Tabla 7: Recomendaciones y decisiones operacionales justificadas con datos."""
    records = []
    
    for p_ret in df_config_summary["p_retiro"].unique():
        sub_conf = df_config_summary[df_config_summary["p_retiro"] == p_ret]
        
        # Filtrar configuraciones con 3 cajeros y con 4 cajeros
        conf_3 = sub_conf[sub_conf["config_name"].str.contains("3M|1R - 2P|2R - 1P")]
        conf_4 = sub_conf[sub_conf["config_name"].str.contains("4M|2R - 2P")]
        
        # Mejor configuración de 3 cajeros
        best_3 = conf_3.sort_values(by="espera_promedio_prom").iloc[0]
        
        # ¿Supera el umbral de 5 minutos en la mejor de 3?
        supera_umbral = best_3["espera_promedio_prom"] > WAIT_THRESHOLD
        
        # Si supera el umbral, comparamos con la mejor de 4 cajeros
        best_4 = conf_4.sort_values(by="espera_promedio_prom").iloc[0] if not conf_4.empty else None
        
        cajeros_recomendados = 3
        config_recomendada = best_3["config_name"]
        espera_rec = best_3["espera_promedio_prom"]
        utilizacion_rec = best_3["utilizacion_prom"]
        justificacion = (
            f"Con p_retiro={p_ret}, la mejor opción de 3 cajeros es {best_3['config_name']} "
            f"con una espera promedio de {best_3['espera_promedio_prom']:.2f} min (Utilización: {best_3['utilizacion_prom']*100:.1f}%). "
        )
        
        if supera_umbral:
            cajeros_recomendados = 4
            config_recomendada = best_4["config_name"] if best_4 is not None else best_3["config_name"]
            espera_rec = best_4["espera_promedio_prom"] if best_4 is not None else best_3["espera_promedio_prom"]
            utilizacion_rec = best_4["utilizacion_prom"] if best_4 is not None else best_3["utilizacion_prom"]
            justificacion += (
                f"Sin embargo, dado que la espera supera el umbral de {WAIT_THRESHOLD} min, "
                f"se JUSTIFICA la contratación de un 4to cajero, recomendando la configuración "
                f"{config_recomendada} que reduce la espera a {espera_rec:.2f} min."
            )
        else:
            justificacion += "No se justifica contratar un 4to cajero ya que se cumple el SLA de espera (< 5 min)."
            
        records.append({
            "p_retiro": p_ret,
            "cajeros_recomendados": cajeros_recomendados,
            "configuracion_optima": config_recomendada,
            "espera_promedio_optima": espera_rec,
            "utilizacion_promedio_optima": utilizacion_rec,
            "justificacion": justificacion
        })
        
    return pd.DataFrame(records)
