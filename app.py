import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# Configuración de la página web
st.set_page_config(page_title="Simulación Electoral", layout="wide")

# TÍTULO Y DESCRIPCIÓN
st.title("Simulación de Escenarios Políticos: Modelo de Monte Carlo")
st.write("""
Este proyecto analiza la participación electoral en Colombia, Costa Rica, Chile y México. 
En lugar de predecir un único resultado, utiliza el modelo de Monte Carlo para simular 10,000 
escenarios posibles y calcular las probabilidades matemáticas de las próximas elecciones.
""")

# 1. CARGA Y LIMPIEZA DE DATOS (Mismo código de tu Fase 1)
@st.cache_data # Esto hace que la web cargue súper rápido
def cargar_datos():
    url = 'https://raw.githubusercontent.com/juansepamu/Datos-elecciones-presidente-paises-LATAM/refs/heads/main/Datos%20elecciones%20presidenciales.csv'
    df = pd.read_csv(url, sep=';')
    df = df.rename(columns={'PAÍS': 'Pais', 'AÑO': 'Anio', 'PRESIDENCIAL-VOTO TOTAL': 'Votos_Totales', 'PRESIDENCIAL-REGISTRO': 'Censo_Electoral'})
    df['Anio'] = df['Anio'].astype(str).str[:4].astype(int)
    for col in ['Votos_Totales', 'Censo_Electoral']:
        df[col] = df[col].astype(str).str.replace(',', '.').astype(float)
    df['Participacion_Porcentaje'] = (df['Votos_Totales'] / df['Censo_Electoral']) * 100
    return df.sort_values(by=['Pais', 'Anio']).reset_index(drop=True)

df = cargar_datos()

# 2. GRÁFICA HISTÓRICA (Tu Fase 2)
st.subheader("1. Evolución Histórica de la Participación")
fig_historico = px.line(df, x="Anio", y="Participacion_Porcentaje", color="Pais", markers=True, template="plotly_white")
fig_historico.update_traces(line=dict(width=3), marker=dict(size=8))
st.plotly_chart(fig_historico, use_container_width=True)

# 3. MOTOR DE MONTE CARLO (Tu Fase 3)
num_simulaciones = 10000
resultados_simulacion = {}
estadisticas_base = []

for pais in df['Pais'].unique():
    datos_pais = df[df['Pais'] == pais]['Participacion_Porcentaje']
    media = datos_pais.mean()
    desviacion = datos_pais.std()
    estadisticas_base.append({'Pais': pais, 'Media Histórica (%)': media, 'Volatilidad': desviacion})
    simulaciones = np.random.normal(media, desviacion, num_simulaciones)
    resultados_simulacion[pais] = np.clip(simulaciones, 0, 100)

df_simulaciones = pd.DataFrame(resultados_simulacion)
df_estadisticas = pd.DataFrame(estadisticas_base)

# 4. HISTOGRAMAS (Tu Fase 4)
st.subheader("2. Distribución de Probabilidad (10,000 Simulaciones)")
df_sim_melted = df_simulaciones.melt(var_name='Pais', value_name='Participacion_Simulada')
fig_dist = px.histogram(df_sim_melted, x="Participacion_Simulada", color="Pais", facet_col="Pais", facet_col_wrap=2, nbins=60, template="plotly_white")
fig_dist.update_layout(showlegend=False, bargap=0.1)
fig_dist.update_xaxes(range=[0, 100])
fig_dist.update_yaxes(matches=None, title="")
st.plotly_chart(fig_dist, use_container_width=True)

# 5. MAPA INTERACTIVO (Tu Fase 5)
st.subheader("3. Mapa de Riesgo de Abstención")
iso_codes = {'Colombia': 'COL', 'Costa Rica': 'CRI', 'Chile': 'CHL', 'Mexico': 'MEX'}
df_estadisticas['ISO_Code'] = df_estadisticas['Pais'].map(iso_codes)
df_estadisticas['Abstencion_Media'] = 100 - df_estadisticas['Media Histórica (%)']

fig_mapa = px.choropleth(df_estadisticas, locations="ISO_Code", color="Abstencion_Media", hover_name="Pais", color_continuous_scale="Reds")
fig_mapa.update_geos(fitbounds="locations", visible=False)
st.plotly_chart(fig_mapa, use_container_width=True)

# 6. DASHBOARD INTERACTIVO (Tu Fase 6)
st.subheader("4. Dashboard Prospectivo Interactivo")
st.write("Selecciona un país y mueve el deslizador para calcular la probabilidad de alcanzar la meta de participación.")

# Controles nativos de la web
col1, col2 = st.columns(2)
with col1:
    pais_elegido = st.selectbox("Selecciona el País:", df_estadisticas['Pais'].tolist())
with col2:
    umbral = st.slider("Umbral de Éxito (%):", min_value=20.0, max_value=90.0, value=55.0, step=1.0)

# Gráfico dinámico
sim_data = df_simulaciones[pais_elegido]
probabilidad = (sim_data >= umbral).mean() * 100
media_historica = df_estadisticas[df_estadisticas['Pais'] == pais_elegido]['Media Histórica (%)'].values[0]

fig_dash = go.Figure()
fig_dash.add_trace(go.Histogram(x=sim_data, nbinsx=60, marker_color='#2c3e50'))
fig_dash.add_vline(x=media_historica, line_dash="dash", line_color="orange", annotation_text="Media")
fig_dash.add_vline(x=umbral, line_dash="solid", line_color="red", annotation_text="Umbral")
fig_dash.update_layout(title=f"Probabilidad de superar el {umbral}%: <b>{probabilidad:.2f}%</b>", template="plotly_white", xaxis=dict(range=[0, 100]))

st.plotly_chart(fig_dash, use_container_width=True)

# Veredicto
st.success(f"Veredicto: Existe un {probabilidad:.2f}% de probabilidad de que {pais_elegido} supere el {umbral}% de participación.")
