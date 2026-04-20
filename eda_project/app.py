import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import folium
from streamlit_folium import st_folium
import kagglehub
import os
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import LabelEncoder

# Configuración de página
st.set_page_config(page_title="Analytics Dashboard", page_icon="📊", layout="wide")

# Estilos CSS personalizados
st.markdown("""
<style>
    .kpi-card {
        background-color: #f8f9fa;
        border-left: 5px solid #4F46E5;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 2px 2px 10px rgba(0,0,0,0.1);
        text-align: center;
    }
    .kpi-title {
        color: #6c757d;
        font-size: 14px;
        text-transform: uppercase;
        font-weight: bold;
    }
    .kpi-value {
        color: #212529;
        font-size: 28px;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# ------------------------------------------------------------------
# FUNCIONES DE CARGA Y PROCESAMIENTO DE DATOS
# ------------------------------------------------------------------
@st.cache_data
def load_data():
    try:
        path = kagglehub.dataset_download("waddahali/order-delivery-dataset")
        file_path = os.path.join(path, "talabat_enhanced_orders.csv")
        df = pd.read_csv(file_path)
        
        # Limpieza básica
        df['Order_Time'] = pd.to_datetime(df['Order_Time'])
        df['Delivery_Time'] = pd.to_datetime(df['Delivery_Time'])
        
        return df
    except Exception as e:
        st.error(f"Error cargando los datos: {e}")
        return pd.DataFrame()

@st.cache_resource
def train_model(df):
    """Entrena un modelo predictivo para estimar la duración de entrega."""
    features = ['Quantity', 'Total_Price', 'Delivery_Distance_km', 'Traffic_Level']
    target = 'Delivery_Duration_Minutes'
    
    # Filtrar datos sin nulos
    data = df[features + [target]].dropna().copy()
    
    # Codificar variables categóricas
    le = LabelEncoder()
    data['Traffic_Level'] = le.fit_transform(data['Traffic_Level'])
    
    X = data[features]
    y = data[target]
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    model = RandomForestRegressor(n_estimators=50, random_state=42)
    model.fit(X_train, y_train)
    
    return model, le

# ------------------------------------------------------------------
# COMPONENTES DE LA INTERFAZ
# ------------------------------------------------------------------
def render_kpis(df):
    """Renderiza las fichas (KPIs) en la parte superior."""
    col1, col2, col3, col4 = st.columns(4)
    
    total_orders = len(df)
    avg_price = df['Total_Price'].mean()
    avg_time = df['Delivery_Duration_Minutes'].mean()
    total_revenue = df['Total_Price'].sum()

    with col1:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-title">Total de Órdenes</div>
            <div class="kpi-value">{total_orders:,.0f}</div>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-title">Precio Promedio</div>
            <div class="kpi-value">${avg_price:.2f}</div>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-title">Tiempo Promedio (Min)</div>
            <div class="kpi-value">{avg_time:.1f}</div>
        </div>
        """, unsafe_allow_html=True)
    with col4:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-title">Ingresos Totales</div>
            <div class="kpi-value">${total_revenue:,.0f}</div>
        </div>
        """, unsafe_allow_html=True)

def render_descriptive_analysis(df):
    """Renderiza los gráficos y tablas descriptivas."""
    st.header("Análisis Descriptivo")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Distribución de Tiempos de Entrega")
        fig_time = px.histogram(df, x="Delivery_Duration_Minutes", nbins=30, 
                                title="Frecuencia de Tiempo de Entrega",
                                color_discrete_sequence=['#4F46E5'])
        st.plotly_chart(fig_time, use_container_width=True)
        
    with col2:
        st.subheader("Órdenes por Nivel de Tráfico")
        traffic_counts = df['Traffic_Level'].value_counts().reset_index()
        traffic_counts.columns = ['Tráfico', 'Cantidad']
        fig_traffic = px.pie(traffic_counts, values='Cantidad', names='Tráfico', 
                             title="Distribución de Tráfico",
                             color_discrete_sequence=px.colors.sequential.Teal)
        st.plotly_chart(fig_traffic, use_container_width=True)

    st.subheader("Tabla de Frecuencias: Métodos de Pago")
    freq_table = df['Payment_Method'].value_counts().reset_index()
    freq_table.columns = ['Método de Pago', 'Frecuencia']
    freq_table['Porcentaje (%)'] = (freq_table['Frecuencia'] / len(df) * 100).round(2)
    st.dataframe(freq_table, use_container_width=True)

def render_map(df):
    """Renderiza el mapa interactivo."""
    st.header("Mapa de Distribución (Muestra)")
    
    # Tomamos una muestra para no sobrecargar el mapa
    sample_df = df.sample(min(1000, len(df)), random_state=42)
    
    center_lat = sample_df['Restaurant_Lat'].mean()
    center_lon = sample_df['Restaurant_Lon'].mean()
    
    m = folium.Map(location=[center_lat, center_lon], zoom_start=11)
    
    # Limitar a 200 puntos para rendimiento
    for idx, row in sample_df.head(200).iterrows():
        folium.CircleMarker(
            location=[row['Restaurant_Lat'], row['Restaurant_Lon']],
            radius=5,
            popup=f"Restaurante: {row['Restaurant_ID']}<br>Precio: ${row['Total_Price']}",
            color="#4F46E5",
            fill=True,
            fill_color="#4F46E5"
        ).add_to(m)
        
    st_folium(m, width=1200, height=500)

def render_predictive_analysis(df):
    """Renderiza la sección de predicción en tiempo real."""
    st.header("Análisis Predictivo en Tiempo Real")
    st.markdown("Estima el tiempo de entrega basado en las condiciones de la orden.")
    
    model, le = train_model(df)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Configurar Parámetros")
        qty = st.number_input("Cantidad de Ítems", min_value=1, max_value=20, value=2)
        price = st.number_input("Precio Total ($)", min_value=1.0, max_value=1000.0, value=150.0)
        dist = st.number_input("Distancia de Entrega (km)", min_value=0.1, max_value=50.0, value=5.0)
        traffic_options = list(le.classes_)
        traffic = st.selectbox("Nivel de Tráfico", traffic_options)
        
    with col2:
        st.subheader("Resultado de la Predicción")
        
        if st.button("Predecir Tiempo de Entrega", type="primary"):
            traffic_encoded = le.transform([traffic])[0]
            input_data = pd.DataFrame({
                'Quantity': [qty],
                'Total_Price': [price],
                'Delivery_Distance_km': [dist],
                'Traffic_Level': [traffic_encoded]
            })
            
            prediction = model.predict(input_data)[0]
            
            st.success(f"⏱️ Tiempo Estimado de Entrega: **{prediction:.1f} minutos**")
            
            # Gráfico gauge para mostrar el tiempo
            fig = go.Figure(go.Indicator(
                mode = "gauge+number",
                value = prediction,
                domain = {'x': [0, 1], 'y': [0, 1]},
                title = {'text': "Minutos"},
                gauge = {'axis': {'range': [None, 120]},
                         'bar': {'color': "#10B981"},
                         'steps' : [
                             {'range': [0, 30], 'color': "lightgreen"},
                             {'range': [30, 60], 'color': "lightyellow"},
                             {'range': [60, 120], 'color': "salmon"}]}
            ))
            st.plotly_chart(fig, use_container_width=True)

# ------------------------------------------------------------------
# FUNCIÓN PRINCIPAL DE LA APLICACIÓN
# ------------------------------------------------------------------
def main():
    st.sidebar.image("https://img.icons8.com/color/96/000000/analytics.png", width=80)
    st.sidebar.title("Navegación")
    
    df_raw = load_data()
    
    if df_raw.empty:
        st.warning("No se pudieron cargar los datos.")
        return
        
    # Sección de Filtros en la barra lateral
    st.sidebar.subheader("Filtros Globales")
    
    ciudades = ['Todas'] + list(df_raw['City'].dropna().unique())
    ciudad_sel = st.sidebar.selectbox("Ciudad", ciudades)
    
    vehiculos = ['Todos'] + list(df_raw['Driver_Vehicle'].dropna().unique())
    vehiculo_sel = st.sidebar.selectbox("Vehículo", vehiculos)
    
    # Aplicar filtros
    df = df_raw.copy()
    if ciudad_sel != 'Todas':
        df = df[df['City'] == ciudad_sel]
    if vehiculo_sel != 'Todos':
        df = df[df['Driver_Vehicle'] == vehiculo_sel]
        
    st.sidebar.markdown("---")
    
    # Navegación
    menu = ["Resumen", "Análisis Descriptivo", "Mapa de Entregas", "Análisis Predictivo"]
    choice = st.sidebar.radio("Ir a:", menu)
    
    st.title("📊 Dashboard Analítico: Delivery Data")
    st.markdown("Exploración interactiva y predicciones en tiempo real.")
    
    # Fichas (Siempre visibles)
    render_kpis(df)
    st.markdown("---")
    
    # Rutas de la aplicación
    if choice == "Resumen":
        st.header("Vista de Datos")
        st.dataframe(df.head(100), use_container_width=True)
    elif choice == "Análisis Descriptivo":
        render_descriptive_analysis(df)
    elif choice == "Mapa de Entregas":
        render_map(df)
    elif choice == "Análisis Predictivo":
        render_predictive_analysis(df)

if __name__ == '__main__':
    main()
