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

---

## 🎙️ Guion para el Video de Sustentación (5 Minutos)

Este guion está optimizado para destacar el rigor técnico, la arquitectura de código limpio y el análisis cuantitativo.

### **Minuto 0:00 - 0:45 | Introducción y Planteamiento**
* **Visual:** Mostrar diapositiva de portada del Banco de Colombia y la estructura de archivos del proyecto en VSCode.
* **Guion:** *"Hola a todos. Mi nombre es [Tu Nombre] y hoy presentaré el análisis de simulación para optimizar los cajeros del Banco de Colombia. Nos enfrentamos a un problema clásico de diseño de sistemas de colas: determinar si 3 cajeros son suficientes para procesar operaciones de Retiros y Pagos en una jornada de 8 horas, decidir si deben especializarse o ser mixtos, y evaluar si se requiere un 4to cajero basándonos en un SLA máximo de 5 minutos de espera. El análisis es robusto: ejecutamos 30 réplicas por configuración para asegurar estabilidad estadística y evaluamos 3 escenarios de sensibilidad paramétrica para el volumen de retiros."*

### **Minuto 0:45 - 2:00 | Modelo Conceptual y Arquitectura**
* **Visual:** Mostrar el archivo `src/bank_simulation/simulation.py` y destacar el cálculo del flujo de llegada global en `config.py`.
* **Guion:** *"El sistema se modeló utilizando SimPy para la simulación de eventos discretos. Los arribos se generaron a través de un proceso de Poisson unificado, donde cada cliente se clasifica probabilísticamente según el porcentaje de retiros. Una vez clasificado, el tiempo de servicio se genera con distribución exponencial basada en la velocidad del usuario (Rápido, Normal, Lento, Muy Lento) de la Tabla 1. El enrutamiento de clientes se diseñó con un enfoque inteligente tipo JSQ (Join the Shortest Queue): el cliente evalúa los cajeros que permiten su transacción y entra directamente a la fila más corta. Todo el proyecto se estructuró con código limpio, modular, tipado estricto con Type Hints y dataclasses para la trazabilidad de clientes."*

### **Minuto 2:00 - 3:30 | Análisis de Resultados y Gráficos**
* **Visual:** Mostrar los gráficos `espera_promedio_p_50.png` y `utilizacion_cajeros_p_50.png` de la carpeta `outputs/figures/`.
* **Guion:** *"Vayamos a los datos para el escenario base del 50% de retiros. Al simular las configuraciones, encontramos que la especialización 2 Cajeros para Retiros y 1 para Pagos es inviable: colapsa la cola de pagos generando esperas promedio de 18.27 minutos, incumpliendo el SLA. Esto ocurre porque las consignaciones son transacciones lentas. Por el contrario, al unificar las colas en una configuración de 3 Cajeros Mixtos, logramos balancear la carga dinámicamente. La espera promedio cae drásticamente a 1.08 minutos, con una utilización saludable del 48.0% por cajero. Si añadimos un cuarto cajero, la espera baja a 0.28 minutos, pero la utilización cae a un ineficiente 36%, lo que incrementa los costos ociosos sin agregar valor perceptible al cliente."*

### **Minuto 3:30 - 4:30 | Análisis de Sensibilidad y Conclusiones**
* **Visual:** Mostrar la tabla del escenario $p\_retiro = 0.3$ y $0.7$ (`outputs/tables/6_comparacion_configuraciones.csv`).
* **Guion:** *"Al realizar el análisis de sensibilidad, confirmamos la robustez de la recomendación. Cuando el volumen de retiros baja al 30% (aumentando los pagos lentos), la configuración de 3 Cajeros Mixtos sigue cumpliendo el SLA con una espera de 1.61 minutos. Cuando el volumen de retiros sube al 70%, la espera baja a 0.76 minutos. En ningún escenario evaluado de 3 Cajeros Mixtos se supera la barrera de los 5 minutos, por lo que concluimos técnicamente que NO se justifica la contratación de un cuarto cajero."*

### **Minuto 4:30 - 5:00 | Despedida e Integridad del Repositorio**
* **Visual:** Mostrar los archivos de salida generados en `outputs/tables/` y terminar el video.
* **Guion:** *"Todo el código, las réplicas y los gráficos son 100% reproducibles fijando la semilla aleatoria del simulador. Los resultados detallados por réplica y cliente están exportados en CSVs para auditorías. Muchas gracias por su atención."*
