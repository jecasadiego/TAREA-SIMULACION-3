"""
Módulo CLI para la Simulación del Banco de Colombia.
Interfaz de línea de comandos para ejecutar la simulación, exportar
tablas y generar los gráficos del análisis.
"""
import argparse
import os
import sys
import pandas as pd
from tabulate import tabulate

from bank_simulation.config import NUM_REPLICAS, BASE_SEED
from bank_simulation.experiments import run_all_experiments
from bank_simulation.metrics import (
    extract_flat_client_data,
    extract_flat_cashier_data,
    compute_replica_summary,
    compute_config_summary,
    compute_users_by_type_all_cashiers,
    compute_users_by_type_by_replica,
    compute_cashier_metrics,
    compute_config_comparison,
    generate_recommendations
)
from bank_simulation.plots import (
    plot_wait_times,
    plot_system_times,
    plot_cashier_utilization,
    plot_users_by_type,
    plot_wait_time_boxplot
)

def ensure_dirs():
    """Garantiza que existan los directorios de salida."""
    os.makedirs("outputs/tables", exist_ok=True)
    os.makedirs("outputs/figures", exist_ok=True)
    os.makedirs("data", exist_ok=True)

def main():
    parser = argparse.ArgumentParser(
        description="Simulador de Colas de Cajeros del Banco de Colombia (M/M/1 con SimPy)"
    )
    parser.add_argument(
        "--replicas",
        type=int,
        default=NUM_REPLICAS,
        help=f"Número de réplicas a simular por configuración (default: {NUM_REPLICAS})"
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=BASE_SEED,
        help=f"Semilla aleatoria base para reproducibilidad (default: {BASE_SEED})"
    )
    args = parser.parse_args()

    ensure_dirs()
    print("=" * 70)
    print("  SIMULACIÓN DE COLAS DE CAJEROS - BANCO DE COLOMBIA")
    print("  Desarrollado con SimPy, Pandas, Numpy y Matplotlib")
    print("=" * 70)
    print(f"-> Ejecutando {args.replicas} réplicas por configuración...")
    print(f"-> Semilla base: {args.seed}")
    
    # 1. Definir los escenarios de p_retiro (0.3, 0.5, 0.7)
    scenarios = [0.3, 0.5, 0.7]
    
    # 2. Ejecutar experimentos
    raw_results = run_all_experiments(p_retiro_scenarios=scenarios, num_replicas=args.replicas)
    print(f"-> Experimentos completados. Total de réplicas simuladas: {len(raw_results)}")
    
    # 3. Extraer DataFrames planos
    print("\n-> Extrayendo y transformando datos...")
    df_clients = extract_flat_client_data(raw_results)
    df_cashiers = extract_flat_cashier_data(raw_results)
    
    # Guardar datos crudos para trazabilidad
    df_clients.to_csv("data/raw_clients.csv", index=False)
    df_cashiers.to_csv("data/raw_cashiers.csv", index=False)
    
    # 4. Calcular Tablas Requeridas por la Rúbrica
    print("-> Procesando métricas y estadísticas...")
    
    # Tabla 2: Resumen por réplica
    df_replica_summary = compute_replica_summary(df_clients, df_cashiers)
    df_replica_summary.to_csv("outputs/tables/2_resumen_por_replica.csv", index=False)
    
    # Tabla 1: Resumen por configuración (promedio de réplicas)
    df_config_summary = compute_config_summary(df_replica_summary)
    df_config_summary.to_csv("outputs/tables/1_resumen_por_configuracion.csv", index=False)
    
    # Tabla 3: Usuarios por tipo en todos los cajeros
    df_users_type_all = compute_users_by_type_all_cashiers(df_clients)
    df_users_type_all.to_csv("outputs/tables/3_usuarios_tipo_todos_cajeros.csv", index=False)
    
    # Tabla 4: Usuarios por tipo por réplica
    df_users_type_rep = compute_users_by_type_by_replica(df_clients)
    df_users_type_rep.to_csv("outputs/tables/4_usuarios_tipo_por_replica.csv", index=False)
    
    # Tabla 5: Métricas por cajero
    df_cashier_metrics = compute_cashier_metrics(df_clients, df_cashiers)
    df_cashier_metrics.to_csv("outputs/tables/5_metricas_por_cajero.csv", index=False)
    
    # Identificar cajeros extremos por configuración
    print("   -> Identificando cajeros extremos (menor y mayor atención)...")
    cajeros_extremos = []
    for (p_ret, config), group in df_cashier_metrics.groupby(["p_retiro", "config_name"]):
        idx_min = group["atencion_promedio_cajero"].idxmin()
        idx_max = group["atencion_promedio_cajero"].idxmax()
        row_min = group.loc[idx_min]
        row_max = group.loc[idx_max]
        cajeros_extremos.append({
            "p_retiro": p_ret,
            "configuracion": config,
            "cajero_menor_tiempo": f"Cajero {row_min['cajero_id']} ({row_min['atencion_promedio_cajero']:.2f} min)",
            "cajero_mayor_tiempo": f"Cajero {row_max['cajero_id']} ({row_max['atencion_promedio_cajero']:.2f} min)"
        })
    df_cajeros_extremos = pd.DataFrame(cajeros_extremos)
    df_cajeros_extremos.to_csv("outputs/tables/5_cajeros_extremos.csv", index=False)
    
    # Tabla 6: Comparación de configuraciones
    df_comparison = compute_config_comparison(df_config_summary)
    df_comparison.to_csv("outputs/tables/6_comparacion_configuraciones.csv", index=False)
    
    # Tabla 7: Recomendación final
    df_rec = generate_recommendations(df_config_summary, df_cashier_metrics)
    df_rec.to_csv("outputs/tables/7_recomendacion_final.csv", index=False)
    
    # Detalle de réplica con menor cantidad de usuarios por tipo (Rúbrica 2.2)
    print("   -> Identificando réplicas con menor demanda por tipo...")
    min_demanda_records = []
    for t in ["RAPIDO", "NORMAL", "LENTO", "MUY_LENTO"]:
        idx_min = df_users_type_rep[t].idxmin()
        row = df_users_type_rep.loc[idx_min]
        min_demanda_records.append({
            "tipo_usuario": t,
            "replica_id": row["replica_id"],
            "config_name": row["config_name"],
            "p_retiro": row["p_retiro"],
            "cantidad_usuarios": row[t]
        })
    df_min_demanda = pd.DataFrame(min_demanda_records)
    df_min_demanda.to_csv("outputs/tables/2_replica_menor_usuarios_tipo.csv", index=False)
    
    # 5. Generar Gráficos
    print("\n-> Generando visualizaciones premium en outputs/figures/...")
    plot_wait_times(df_config_summary, "outputs/figures")
    plot_system_times(df_config_summary, "outputs/figures")
    plot_cashier_utilization(df_cashier_metrics, "outputs/figures")
    plot_users_by_type(df_users_type_all, "outputs/figures")
    plot_wait_time_boxplot(df_clients, "outputs/figures")
    
    # 6. Imprimir Resumen del Escenario Base (p_retiro = 0.5) en Consola
    print("\n" + "=" * 70)
    print("  RESULTADOS DE LA CONFIGURACIÓN BASE (p_retiro = 0.5)")
    print("=" * 70)
    
    df_base_comp = df_comparison[df_comparison["p_retiro"] == 0.5][
        ["config_name", "clientes_atendidos_prom", "espera_promedio_prom", "tiempo_sistema_prom", "utilizacion_prom", "cumple_sla"]
    ]
    df_base_comp["utilizacion_prom"] = df_base_comp["utilizacion_prom"] * 100
    df_base_comp.rename(columns={
        "config_name": "Configuración",
        "clientes_atendidos_prom": "Clientes Atendidos",
        "espera_promedio_prom": "Espera Prom (min)",
        "tiempo_sistema_prom": "T. Sistema (min)",
        "utilizacion_prom": "Utilización (%)",
        "cumple_sla": "Cumple SLA"
    }, inplace=True)
    
    print(tabulate(df_base_comp, headers="keys", tablefmt="pretty", showindex=False))
    
    print("\n" + "=" * 70)
    print("  RECOMENDACIÓN FINAL DEL INGENIERO DE SIMULACIÓN")
    print("=" * 70)
    for idx, row in df_rec.iterrows():
        print(f"\n[Escenario p_retiro = {row['p_retiro']}]")
        print(f"  * Cajeros Recomendados: {row['cajeros_recomentados'] if 'cajeros_recomentados' in row else row['cajeros_recomendados']}")
        print(f"  * Configuración Óptima: {row['configuracion_optima']}")
        print(f"  * Espera Promedio: {row['espera_promedio_optima']:.2f} minutos")
        print(f"  * Justificación: {row['justificacion']}")
    print("=" * 70)
    print("\nSimulación completada con éxito. Todos los archivos CSV y PNG están disponibles en 'outputs/'.")

if __name__ == "__main__":
    main()
