from datetime import timedelta, datetime
import logging

try:
    from airflow import DAG
    from airflow.operators.python import PythonOperator
    from airflow.operators.bash import BashOperator
except ImportError:
    logging.warning("Airflow no está instalado en este entorno. El DAG es provisto como referencia estructural.")

# ------------------------------------------------------------------
# FUNCIONES DE LAS TAREAS ETL (Python Operators)
# ------------------------------------------------------------------

def extract_data(**kwargs):
    """
    Ejercicio 1: Extracción de Datos.
    Simula la descarga de datos desde una API o fuente externa (Kaggle).
    """
    logging.info("Iniciando la extracción de datos desde KaggleHub...")
    # Simularemos la extracción ya que en un entorno Airflow real, 
    # usaríamos kagglehub o un HttpHook para descargar.
    data_path = "/tmp/talabat_enhanced_orders.csv"
    logging.info(f"Datos extraídos temporalmente a {data_path}")
    return data_path

def transform_data(**kwargs):
    """
    Ejercicio 2: Transformación de Datos.
    Simula la limpieza y cálculos agregados.
    """
    # Recuperar el path usando XCom de Airflow
    ti = kwargs['ti']
    raw_data_path = ti.xcom_pull(task_ids='extract_task')
    
    logging.info(f"Transformando los datos desde {raw_data_path}...")
    # Aquí iría lógica Pandas: df = pd.read_csv(raw_data_path)
    # df.dropna(inplace=True)
    # df['Total_Price'] = df['Total_Price'] * 1.05 # Simulando impuesto
    
    clean_data_path = "/tmp/cleaned_orders.csv"
    logging.info(f"Datos limpios guardados en {clean_data_path}")
    return clean_data_path

def load_data(**kwargs):
    """
    Ejercicio 3: Carga de Datos.
    Simula la inserción de los datos limpios en una Base de Datos o Data Warehouse.
    """
    ti = kwargs['ti']
    clean_data_path = ti.xcom_pull(task_ids='transform_task')
    
    logging.info(f"Cargando los datos desde {clean_data_path} a la base de datos de producción...")
    # Aquí se conectaría a PostgresHook o similar.
    logging.info("Carga exitosa. El Dashboard está listo para usar los nuevos datos.")

# ------------------------------------------------------------------
# DEFINICIÓN DEL DAG
# ------------------------------------------------------------------

default_args = {
    'owner': 'data_engineer',
    'depends_on_past': False,
    'start_date': datetime(2026, 4, 20),
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

# Solo definimos el DAG si Airflow está disponible (para que no de error si el archivo se ejecuta sin el entorno)
if 'DAG' in globals():
    with DAG(
        'delivery_analytics_etl',
        default_args=default_args,
        description='Un DAG simple de ETL para el proyecto de Delivery Analytics',
        schedule_interval=timedelta(days=1),
        catchup=False,
        tags=['analytics', 'delivery', 'etl'],
    ) as dag:

        # Task 1: BashOperator para notificar el inicio
        start_pipeline = BashOperator(
            task_id='start_pipeline',
            bash_command='echo "Iniciando el pipeline de ETL para Delivery Analytics..."',
        )

        # Task 2: Extraer
        extract_task = PythonOperator(
            task_id='extract_task',
            python_callable=extract_data,
            provide_context=True,
        )

        # Task 3: Transformar
        transform_task = PythonOperator(
            task_id='transform_task',
            python_callable=transform_data,
            provide_context=True,
        )

        # Task 4: Cargar
        load_task = PythonOperator(
            task_id='load_task',
            python_callable=load_data,
            provide_context=True,
        )

        # Definir dependencias (Flujo de Ejecución)
        start_pipeline >> extract_task >> transform_task >> load_task
