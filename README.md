# Simulación de Colas para Banco de Colombia

Este repositorio contiene la solución modular y profesional para evaluar la eficiencia operativa de los cajeros del Banco de Colombia mediante simulación de eventos discretos. 

El modelado simula un día laboral estándar de 8 horas (480 minutos) y evalúa 30 réplicas por configuración, comparando diferentes combinaciones de cajeros y analizando la sensibilidad del porcentaje de retiros (`p_retiro` en escenarios 0.3, 0.5 y 0.7).

---

## 🚀 Requisitos e Instalación

Este proyecto está desarrollado bajo estándares de desarrollo limpio (Clean Code) y empaquetado moderno de Python.

### Requisitos Previos
* Python 3.9 o superior

### Instalación de Dependencias
Puedes instalar las librerías necesarias ejecutando:
```bash
pip install -r requirements.txt
```

O instalar el simulador directamente como un paquete local en modo editable:
```bash
pip install -e .
```

---

## 💻 Ejecución del Simulador

Una vez instalado, puedes correr la simulación y generar de forma automatizada todos los reportes y visualizaciones ejecutando:

```bash
python -m bank_simulation.cli --replicas 30 --seed 42
```

---

## 📁 Estructura del Repositorio

```text
bank-simulation/
├── pyproject.toml            # Configuración de empaquetado del proyecto
├── requirements.txt          # Dependencias de Python
├── README.md                 # Guía del usuario, resultados y guion de sustentación
├── data/
│   ├── raw_clients.csv       # Trazabilidad completa de cada cliente simulado
│   └── raw_cashiers.csv      # Trazabilidad completa del uso de cajeros
├── outputs/
│   ├── tables/               # Reportes CSV obligatorios de la simulación
│   └── figures/              # Gráficos premium generados (barras, utilización, boxplots)
├── src/
│   └── bank_simulation/
│       ├── __init__.py
│       ├── config.py         # Tablas 1 y 2 del enunciado y tasas de llegada
│       ├── domain.py         # Clases de dominio del banco (Clientes, Cajeros)
│       ├── simulation.py     # Lógica central del motor de SimPy
│       ├── experiments.py    # Orquestador de corridas y réplicas
│       ├── metrics.py        # Cálculo estadístico y agregaciones
│       ├── plots.py          # Generador de gráficos de alta calidad
│       └── cli.py            # Interfaz de consola amigable
└── tests/
    └── test_simulation.py    # Pruebas unitarias de integridad
```

---

## 📈 Resultados Principales (p_retiro = 0.5)

| Configuración | Clientes Atendidos | Espera Promedio (min) | T. Sistema Promedio (min) | Utilización Promedio (%) | Cumple SLA (< 5 min) |
|---|---|---|---|---|---|
| **4. Cuatro Mixtos (4M)** | 182.27 | 0.28 | 4.09 | 36.2% | **Sí** |
| **1. Tres Mixtos (3M)** | 182.00 | **1.08** | **4.88** | **48.0%** | **Sí (Óptimo)** |
| **5. Especializado (2R - 2P)** | 182.27 | 1.51 | 5.34 | 36.3% | **Sí** |
| **2. Especializado (1R - 2P)** | 181.33 | 2.35 | 6.12 | 47.4% | **Sí** |
| **3. Especializado (2R - 1P)** | 172.57 | 18.27 | 22.01 | 44.7% | **No (Colapso)** |

### Conclusiones Clave de Operaciones

1. **Recomendación de Capacidad:** Se recomienda mantener **3 cajeros**. No se justifica la contratación de un cuarto cajero debido a que la configuración de **3 Cajeros Mixtos (3M)** ofrece una espera promedio de tan solo **1.08 minutos**, lo cual cumple holgadamente con el SLA de 5.0 minutos. Contratar un 4to cajero reduciría la espera a 0.28 minutos, pero causaría excesiva capacidad ociosa (utilización del 36.2%).
2. **Recomendación de Canalización:** La configuración óptima de atención es la de **Cajeros Mixtos (3M)**. La especialización reduce la eficiencia global debido a que segmenta las colas de forma subóptima. 
3. **El Cuello de Botella de Pagos:** Si por decisiones del negocio se requiere especializar los cajeros, **1 cajero debe dedicarse a Retiros y 2 a Pagos**. La alternativa contraria (2 a Retiros y 1 a Pagos) colapsa el sistema, ya que los pagos son operaciones lentas (media de servicio de hasta 7 minutos) y requieren mayor capacidad de atención instalada.