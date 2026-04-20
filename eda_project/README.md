# Data Analytics Dashboard & ETL Pipeline

![Python](https://img.shields.io/badge/python-3670A0?style=for-the-badge&logo=python&logoColor=ffdd54)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![GitHub](https://img.shields.io/badge/github-%23121011.svg?style=for-the-badge&logo=github&logoColor=white)
![Apache Airflow](https://img.shields.io/badge/Airflow-017CEE?style=for-the-badge&logo=Apache%20Airflow&logoColor=white)

Este proyecto transforma un Análisis Exploratorio de Datos (EDA) estático sobre un dataset de delivery en una aplicación web interactiva en tiempo real y define un flujo de trabajo de datos simulado (ETL) utilizando Apache Airflow.

## 🚀 Características del Proyecto

- **Landing Page (`index.html`):** Una página de inicio estilizada que explica conceptualmente las 5 fases del análisis exploratorio de datos.
- **Dashboard Interactivo (`app.py`):** Desarrollado con Streamlit, ofrece:
  - Fichas (KPIs) con métricas clave del negocio.
  - Filtros dinámicos por ciudad y tipo de vehículo.
  - Análisis descriptivo con gráficos interactivos y tablas de frecuencia.
  - Mapa de visualización espacial de entregas.
  - Modelo de *Machine Learning* predictivo (Random Forest) para estimar el tiempo de entrega en tiempo real.
- **Flujo ETL (Airflow):** Implementación de DAGs simulando ejercicios básicos de ingeniería de datos (Extracción, Transformación y Carga).
- **Código Modular:** Escrito siguiendo buenas prácticas de programación, evitando "código espagueti" y asegurando mantenibilidad.

## 📁 Estructura del Proyecto

```text
.
├── app.py                  # Aplicación Streamlit principal
├── index.html              # Landing page del proyecto
├── requirements.txt        # Dependencias de Python
├── README.md               # Documentación del proyecto
└── dags/
    └── airflow_dag.py      # DAG de Airflow con tareas ETL
```

## 🛠️ Instalación y Uso

1. **Clonar o descargar** este repositorio en tu máquina local.
2. **Instalar dependencias:**
   ```bash
   pip install -r requirements.txt
   ```
3. **Ejecutar la aplicación Streamlit:**
   ```bash
   streamlit run app.py
   ```
   Esto abrirá una ventana en tu navegador por defecto mostrando el Dashboard.
4. **Ver la Landing Page:**
   Abre el archivo `index.html` directamente en tu navegador (doble clic) para ver la introducción interactiva del EDA.

## 🔄 Integración con Airflow

En la carpeta `dags/` encontrarás `airflow_dag.py`, el cual simula 3 ejercicios inspirados en los conceptos fundamentales de Airflow (https://airflowdocker.netlify.app/):

1.  **Extract:** Tarea que simula la descarga o lectura de datos iniciales.
2.  **Transform:** Tarea que aplica limpieza (eliminación de nulos) y transformaciones (cálculo de métricas).
3.  **Load:** Tarea que simula la carga de los datos procesados a una base de datos o data warehouse para el consumo de analítica.
