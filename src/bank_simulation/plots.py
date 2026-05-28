"""
Módulo de Visualización para la Simulación del Banco de Colombia.
Genera gráficos estilizados (premium) para analizar el comportamiento
de las colas bajo diferentes configuraciones.
"""
import os
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np

# Paleta de colores premium (Estilo Moderno/Slate)
COLORS_DARK = ["#1e293b", "#0f172a", "#334155", "#475569", "#64748b"]
ACCENTS = ["#0284c7", "#0ea5e9", "#38bdf8", "#7dd3fc", "#f43f5e"]
THEME_COLORS = {
    "1. Tres Mixtos (3M)": "#0284c7",
    "2. Especializado (1R - 2P)": "#f43f5e",
    "3. Especializado (2R - 1P)": "#10b981",
    "4. Cuatro Mixtos (4M)": "#8b5cf6",
    "5. Especializado (2R - 2P)": "#f59e0b",
}

def set_style():
    """Configura los estilos generales de matplotlib para que sean premium."""
    plt.style.use("seaborn-v0_8-whitegrid" if "seaborn-v0_8-whitegrid" in plt.style.available else "default")
    plt.rcParams["font.family"] = "sans-serif"
    plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Helvetica", "Arial"]
    plt.rcParams["axes.edgecolor"] = "#e2e8f0"
    plt.rcParams["axes.linewidth"] = 0.8
    plt.rcParams["grid.color"] = "#f1f5f9"
    plt.rcParams["grid.linestyle"] = "--"
    plt.rcParams["figure.facecolor"] = "#ffffff"
    plt.rcParams["axes.facecolor"] = "#ffffff"

def plot_wait_times(df_config_summary: pd.DataFrame, output_dir: str):
    """Genera gráfico de barras comparando el tiempo de espera promedio por configuración."""
    set_style()
    p_retiro_vals = df_config_summary["p_retiro"].unique()
    
    for p_ret in p_retiro_vals:
        df_sub = df_config_summary[df_config_summary["p_retiro"] == p_ret].sort_values("espera_promedio_prom")
        
        fig, ax = plt.subplots(figsize=(10, 6))
        bars = ax.barh(
            df_sub["config_name"], 
            df_sub["espera_promedio_prom"],
            color=[THEME_COLORS.get(c, "#64748b") for c in df_sub["config_name"]],
            height=0.6,
            edgecolor="#e2e8f0"
        )
        
        # Línea de umbral de 5 minutos
        ax.axvline(5.0, color="#ef4444", linestyle="--", linewidth=1.5, label="Umbral SLA (5 min)")
        
        # Añadir valores en las barras
        for bar in bars:
            width = bar.get_width()
            ax.text(
                width + 0.1, 
                bar.get_y() + bar.get_height()/2, 
                f"{width:.2f} min", 
                va="center", 
                ha="left", 
                fontsize=10, 
                fontweight="bold",
                color="#334155"
            )
            
        ax.set_title(f"Tiempo Promedio de Espera por Configuración (p_retiro = {p_ret})", fontsize=14, fontweight="bold", pad=20, color="#0f172a")
        ax.set_xlabel("Tiempo de Espera (minutos)", fontsize=11, color="#475569")
        ax.set_ylabel("Configuración de Cajeros", fontsize=11, color="#475569")
        ax.legend(loc="lower right")
        ax.xaxis.grid(True, linestyle="--", alpha=0.7)
        ax.yaxis.grid(False)
        plt.tight_layout()
        
        filename = os.path.join(output_dir, f"espera_promedio_p_{int(p_ret*100)}.png")
        plt.savefig(filename, dpi=300)
        plt.close()

def plot_system_times(df_config_summary: pd.DataFrame, output_dir: str):
    """Genera gráfico de barras comparando el tiempo total en el sistema por configuración."""
    set_style()
    p_retiro_vals = df_config_summary["p_retiro"].unique()
    
    for p_ret in p_retiro_vals:
        df_sub = df_config_summary[df_config_summary["p_retiro"] == p_ret].sort_values("tiempo_sistema_prom")
        
        fig, ax = plt.subplots(figsize=(10, 6))
        bars = ax.barh(
            df_sub["config_name"], 
            df_sub["tiempo_sistema_prom"],
            color=[THEME_COLORS.get(c, "#64748b") for c in df_sub["config_name"]],
            height=0.6,
            edgecolor="#e2e8f0"
        )
        
        for bar in bars:
            width = bar.get_width()
            ax.text(
                width + 0.1, 
                bar.get_y() + bar.get_height()/2, 
                f"{width:.2f} min", 
                va="center", 
                ha="left", 
                fontsize=10, 
                fontweight="bold",
                color="#334155"
            )
            
        ax.set_title(f"Tiempo Total Promedio en Sistema por Configuración (p_retiro = {p_ret})", fontsize=14, fontweight="bold", pad=20, color="#0f172a")
        ax.set_xlabel("Tiempo en el Sistema (minutos)", fontsize=11, color="#475569")
        ax.set_ylabel("Configuración de Cajeros", fontsize=11, color="#475569")
        ax.xaxis.grid(True, linestyle="--", alpha=0.7)
        ax.yaxis.grid(False)
        plt.tight_layout()
        
        filename = os.path.join(output_dir, f"tiempo_sistema_promedio_p_{int(p_ret*100)}.png")
        plt.savefig(filename, dpi=300)
        plt.close()

def plot_cashier_utilization(df_cashier_metrics: pd.DataFrame, output_dir: str):
    """Grafica la utilización promedio por cajero en cada configuración."""
    set_style()
    p_retiro_vals = df_cashier_metrics["p_retiro"].unique()
    
    for p_ret in p_retiro_vals:
        df_sub = df_cashier_metrics[df_cashier_metrics["p_retiro"] == p_ret]
        configs = df_sub["config_name"].unique()
        
        fig, ax = plt.subplots(figsize=(12, 7))
        
        # Posicionamiento de barras agrupadas
        x = np.arange(len(configs))
        width = 0.18
        
        # Graficar hasta 4 cajeros
        for c_id in range(1, 5):
            c_data = df_sub[df_sub["cajero_id"] == c_id]
            # Mapear a los mismos configs en orden
            util_vals = []
            for conf in configs:
                row = c_data[c_data["config_name"] == conf]
                if not row.empty:
                    util_vals.append(row.iloc[0]["utilizacion_prom"] * 100)
                else:
                    util_vals.append(0.0)
            
            # Solo graficar si hay datos (el cajero existe en alguna config)
            if sum(util_vals) > 0:
                ax.bar(x + (c_id - 2.5) * width, util_vals, width, label=f"Cajero {c_id}", alpha=0.85)
        
        # Línea de utilización recomendada óptima (70%-85%)
        ax.axhspan(70.0, 85.0, color="#f0fdf4", alpha=0.5, label="Rango Óptimo (70%-85%)")
        ax.axhline(100.0, color="#ef4444", linestyle=":", linewidth=1)
        
        ax.set_title(f"Utilización Promedio por Cajero (p_retiro = {p_ret})", fontsize=14, fontweight="bold", pad=20, color="#0f172a")
        ax.set_xlabel("Configuración de Cajeros", fontsize=11, color="#475569")
        ax.set_ylabel("Utilización (%)", fontsize=11, color="#475569")
        ax.set_xticks(x)
        ax.set_xticklabels(configs, rotation=15, ha="right", fontsize=9)
        ax.set_ylim(0, 110)
        ax.legend(loc="upper right", frameon=True)
        plt.tight_layout()
        
        filename = os.path.join(output_dir, f"utilizacion_cajeros_p_{int(p_ret*100)}.png")
        plt.savefig(filename, dpi=300)
        plt.close()

def plot_users_by_type(df_users_by_type: pd.DataFrame, output_dir: str):
    """Grafica el promedio de usuarios atendidos de cada tipo por configuración."""
    set_style()
    p_retiro_vals = df_users_by_type["p_retiro"].unique()
    
    for p_ret in p_retiro_vals:
        df_sub = df_users_by_type[df_users_by_type["p_retiro"] == p_ret]
        configs = df_sub["config_name"].unique()
        
        # Estructurar datos
        rapido = df_sub["RAPIDO"].values
        normal = df_sub["NORMAL"].values
        lento = df_sub["LENTO"].values
        muy_lento = df_sub["MUY_LENTO"].values
        
        fig, ax = plt.subplots(figsize=(12, 7))
        
        x = np.arange(len(configs))
        width = 0.15
        
        ax.bar(x - 1.5*width, rapido, width, label="Rápido", color="#38bdf8")
        ax.bar(x - 0.5*width, normal, width, label="Normal", color="#60a5fa")
        ax.bar(x + 0.5*width, lento, width, label="Lento", color="#fbbf24")
        ax.bar(x + 1.5*width, muy_lento, width, label="Muy Lento", color="#f87171")
        
        ax.set_title(f"Promedio de Clientes Atendidos por Tipo de Usuario (p_retiro = {p_ret})", fontsize=14, fontweight="bold", pad=20, color="#0f172a")
        ax.set_xlabel("Configuración de Cajeros", fontsize=11, color="#475569")
        ax.set_ylabel("Clientes Atendidos", fontsize=11, color="#475569")
        ax.set_xticks(x)
        ax.set_xticklabels(configs, rotation=15, ha="right", fontsize=9)
        ax.legend(title="Tipo de Usuario", loc="upper right")
        plt.tight_layout()
        
        filename = os.path.join(output_dir, f"clientes_por_tipo_p_{int(p_ret*100)}.png")
        plt.savefig(filename, dpi=300)
        plt.close()

def plot_wait_time_boxplot(df_clients_flat: pd.DataFrame, output_dir: str):
    """Genera boxplots detallados para visualizar la dispersión del tiempo de espera."""
    set_style()
    p_retiro_vals = df_clients_flat["p_retiro"].unique()
    
    for p_ret in p_retiro_vals:
        df_sub = df_clients_flat[df_clients_flat["p_retiro"] == p_ret]
        
        # Obtener lista de configuraciones
        configs = list(df_sub["config_name"].unique())
        
        data_to_plot = [df_sub[df_sub["config_name"] == c]["tiempo_espera"].values for c in configs]
        
        fig, ax = plt.subplots(figsize=(12, 7))
        
        box = ax.boxplot(
            data_to_plot,
            patch_artist=True,
            labels=configs,
            showfliers=False,  # Ocultar outliers para una visualización más limpia
            widths=0.5
        )
        
        # Estilizar el boxplot
        for patch, conf in zip(box["boxes"], configs):
            patch.set_facecolor(THEME_COLORS.get(conf, "#94a3b8"))
            patch.set_edgecolor("#334155")
            patch.set_alpha(0.7)
            
        for median in box["medians"]:
            median.set_color("#0f172a")
            median.set_linewidth(2)
            
        for whisker in box["whiskers"]:
            whisker.set_color("#64748b")
            whisker.set_linewidth(1)
            
        ax.axhline(5.0, color="#ef4444", linestyle="--", linewidth=1.5, label="Umbral SLA (5 min)")
        
        ax.set_title(f"Dispersión del Tiempo de Espera por Configuración (p_retiro = {p_ret})", fontsize=14, fontweight="bold", pad=20, color="#0f172a")
        ax.set_xlabel("Configuración de Cajeros", fontsize=11, color="#475569")
        ax.set_ylabel("Tiempo de Espera (minutos)", fontsize=11, color="#475569")
        ax.set_xticklabels(configs, rotation=15, ha="right", fontsize=9)
        ax.legend()
        plt.tight_layout()
        
        filename = os.path.join(output_dir, f"boxplot_espera_p_{int(p_ret*100)}.png")
        plt.savefig(filename, dpi=300)
        plt.close()
