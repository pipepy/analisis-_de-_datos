import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px

ruta = 'https://github.com/juliandariogiraldoocampo/analisis_taltech/raw/refs/heads/main/explorador/Estado_de_la_prestaci%C3%B3n_del_servicio_de_energ%C3%ADa_en_Zonas_No_Interconectadas_20251021.csv'
df = pd.read_csv(ruta)

df['ENERGÍA REACTIVA'] = df['ENERGÍA REACTIVA'].str.replace(',', '').astype(float).astype(int)
df['ENERGÍA ACTIVA'] = df['ENERGÍA ACTIVA'].str.replace(',', '').astype(float).astype(int)
df['POTENCIA MÁXIMA'] = df['POTENCIA MÁXIMA'].str.replace(',', '').astype(float)

lst_cambio = [['Á','A'],['É','E'], ['Í','I'], ['Ó','O'], ['Ú','U']]

# Realizar los reemplazos en las columnas 'DEPARTAMENTO' y 'MUNICIPIO'
for i in range(5):
    df['DEPARTAMENTO'] = df['DEPARTAMENTO'].str.replace(lst_cambio[i][0],lst_cambio[i][1])
    df['MUNICIPIO'] = df['MUNICIPIO'].str.replace(lst_cambio[i][0],lst_cambio[i][1])

# Crear una condición negativa para filtrar los departamentos no deseados
condicion_filtro = ~df['DEPARTAMENTO'].isin([
'ARCHIPIELAGO DE SAN ANDRES',
'ARCHIPIELAGO DE SAN ANDRES y PROVIDENCIA',
'ARCHIPIELAGO DE SAN ANDRES, PROVIDENCIA Y SANTA CATALINA'
])
df_colombia_continental = df[condicion_filtro]
df_agrupado = df_colombia_continental.groupby(['DEPARTAMENTO', 'MUNICIPIO'])[['ENERGÍA ACTIVA', 'ENERGÍA REACTIVA']].sum().reset_index()

df_pivote = df_colombia_continental.pivot_table(
    index = 'DEPARTAMENTO',
    columns = 'AÑO SERVICIO',
    values = ['ENERGÍA ACTIVA'],
    aggfunc = 'sum'
)

# Cálculo de Total por Año de Energía Activa
df_activa = df_colombia_continental.pivot_table(
    columns = 'AÑO SERVICIO',
    values = ['ENERGÍA ACTIVA'],
    aggfunc = 'sum'
).reset_index(drop=True)

filas = df.shape[0]
columnas = df.shape[1]

##Calculos###
df_dpto_anios = df_colombia_continental.groupby(['DEPARTAMENTO', 'AÑO SERVICIO'])['ENERGÍA ACTIVA'].sum().reset_index()
departamentos = df_dpto_anios['DEPARTAMENTO'].unique().tolist()


tot_ac_25 = df_activa[2025].to_list()[0]
tot_ac_24 = df_activa[2024].to_list()[0]
tot_ac_23 = df_activa[2023].to_list()[0]
tot_ac_22 = df_activa[2022].to_list()[0]
tot_ac_21 = df_activa[2021].to_list()[0]

delta_25 = (tot_ac_25 - tot_ac_24)/tot_ac_24*100
delta_24 = (tot_ac_24 - tot_ac_23)/tot_ac_23*100
delta_23 = (tot_ac_23 - tot_ac_22)/tot_ac_22*100
delta_22 = (tot_ac_22 - tot_ac_21)/tot_ac_21*100

######################## VISUALIZACION EN STREAMLIT ###########################

st.set_page_config(
    page_title = 'Zonas No Interconectadas',
    layout= 'centered')
st.markdown (
    '''
    <style>
        .block-cointaner {max-width: 70%;
        }

    ''',
    unsafe_allow_html=True

)
#st.title('Dashboard Zonas No Interconectadas')
#st.header('Análisis de datos')
#st.subheader('Bootcamp Talento Tech')


st.image('/Users/flp/Desktop/ProyectoPython/img/Heading.png')
st.markdown('<a id="inicio"></a><br>')


#st.html ('<b> Tamaño Del Conjunto')
st.subheader('Tamaño del conjunto de Datos')
col1, col2 = st.columns(2)
with col1:
    st.markdown(
        f'''
        <h3 style =
        'color: #1CAEFC;
        background: #AACFF2;
        border: 2px solid #0EC4E8;
        border-radius:10px;
        margin: 30px;
        padding: 10px;
        text-align: center'>
        Número de Filas: {filas}
        </h3>
        ''',
        unsafe_allow_html=True
    )
    st.markdown(
         f'''
          <h3 style =
        'color: #1CAEFC;
        background: #AACFF2;
        border: 2px solid #0EC4E8;
        border-radius:10px;
        margin: 20px;
        text-align: center'>
        Número de Columnas: {columnas}
        </h3>
        ''',
        unsafe_allow_html=True
    )

with col2:
    with st.expander('Ver conjunto de datos completo'):
        st.dataframe(df)
    with st.expander('Ver Datos de Energía Activa por Departamento y Año'):
        {st.dataframe(df_pivote)}
unsafe_allow_html=True

   ####### GRAFICO INTERACTIVO DE BARRAS HORIZONTALES ####
with st.container(border=True):
        depto_selec=st.selectbox(
            'Selecciona un Departamento',
        options=departamentos
        )
        condicion_filtro = df_dpto_anios['DEPARTAMENTO']==depto_selec
        df_departamento = df_dpto_anios[condicion_filtro]

#CREAR GRAFICO DE BARRAS HORIZONTALENS
# CREAR EL OBJETO FIGURE 
        fig_barras = go.Figure()


        fig_barras = go.Figure(
        fig_barras.add_trace(
             go.Bar(
                  x=df_departamento['ENERGÍA ACTIVA'],
                  y=df_dpto_anios['AÑO SERVICIO'].astype(str),
                  orientation=('h'),
                  marker_color='#1CAEFC',
                  text=df_departamento['ENERGÍA ACTIVA'],
                  texttemplate='%{text:,.0f}',
                  textposition='auto'

             )
        ))
        fig_barras.update_layout(
             height=400,
             xaxis_title='ENERGIA ACTIVA kWH',
             yaxis_title='AÑO',
             showlegend=False,
             yaxis={'categoryorder':'total ascending'}
        )

        st.plotly_chart(fig_barras,use_container_width=True)

st.subheader('Indicadores de Energía Activa por año en Millones de kWh')
col3, col4, col5, col6 = st.columns(4)

col3.metric(
    label='2022',
    value= round(tot_ac_22,2),
    delta= f'{round(delta_22,2)}%',
    help='Este es un valor de ejemplo',
    border=True
)

col4.metric(
    label='2023',
    value= round(tot_ac_23,2),
    delta= f'{round(delta_23,2)}%',
    border=True
)

col5.metric(
    label='2024',
    value= round(tot_ac_24,2),
    delta= f'{round(delta_24,2)}%',
    border=True
)

col6.metric(
    label='2025',
    value= round(tot_ac_25,2),
    delta= f'{round(delta_25,2)}%',
    border=True
)

with st.container(border=True):
    df_activa = df_activa[[2022,2023,2024,2025]].T

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x= df_activa.index,
            y= df_activa[0],
            mode='lines+markers',
            line=dict(color='#1CAEFC')
        )
    )
    fig.update_layout(height=300)
    st.plotly_chart(fig, config = {'scrollZoom': False})
    st.caption ('**Fuente de datos abiertos Gobierno nacional**')
    

#######################################################################
#       INDICADORES DE ENERGIA ACTIVA POR AÑO EN MILLONES DE KHW      #
#######################################################################

with st.container(border=True):
     st.html ('<font size=5><font color=#1CAEFC>Gráficos de Energía Activa y Reactiva por Municipio</font>')
     col9, col10 = st.columns(2)
     
     with col9:
        # Del df_agrupapado, ordenamos por Energia Activa descendente y elegimos los 5 primeros 
        df_mayores = df_agrupado.sort_values(by='ENERGÍA ACTIVA', ascending=False).head(5)
        
        # crear el objeto y agregar graficos
        fig = px.bar(
            df_mayores,
            x = "MUNICIPIO",
            y = 'ENERGÍA ACTIVA',
            color = 'DEPARTAMENTO',
            title = 'Top 5 Municipios Energia Activa',
            labels = {'MUNICIPIO': 'Municipios','ENERGÍA ACTIVA': 'Energia Activa (KWh)', 'DEPARTAMENTO': 'DEPARTAMENTO'},
            color_discrete_sequence=px.colors.sequential.Tealgrn,
            height=400
        )

     with col10:
        # Del df_agrupapado, ordenamos por Energia Activa descendente y elegimos los 5 primeros 
        df_mayores = df_agrupado.sort_values(by='ENERGÍA REACTIVA', ascending=False).head(5)
        
        # crear el objeto y agregar graficos
        fig = px.bar(
            df_mayores,
            x = "MUNICIPIO",
            y = 'ENERGÍA REACTIVA',
            color = 'DEPARTAMENTO',
            title = 'Top 5 Municipios Energia Reactiva',
            labels = {'MUNICIPIO': 'Municipios','ENERGÍA REACTIVA': 'Energia reactiva (KWh)', 'DEPARTAMENTO': 'DEPARTAMENTO'},
            color_discrete_sequence=px.colors.sequential.Emrld,
            height=400
        )
    
     # 2. Actualizacion del diseño
        fig.update_traces(
         textposition='outside',
         texttemplate='%{y:,.0f}'
           )
    
        # 3. Mostrar
        st.plotly_chart(fig, use_container_width=True)

#with st.container(border=True):
 #   st.html('<font size=5><font color=#1CAEFC>Gráficos de Energía Activa y Reactiva por Municipio</font>')
    
  #  col11, col12, = st.columns(2)
   # with col11:
    #    df_depto_activa = df_agrupado.groupby('DEPARTAMENTO')['ENERGÍA ACTIVA'].sum()
     #   df_depto_activa = df_depto_activa.sort_values(by='ENERGÍA ACTIVA',ascending=False)

      #  fig = px.pie(
       #     df_depto_activa,
        #    names = 'DEPARTAMENTO',
         #   values = 'ENERGÍA ACTIVA',
          #  title = 'Top 10 Departamentos - Energia Activa',
           # hole = 
    #)
         # 3. Mostrar
      #  st.plotly_chart(fig, use_container_width=True)

#######################################################################
#                            MENU LATERAL                             #
#######################################################################

with st.sidebar.container():
    st.markdown('''
                <style>
                [data-testid="stSidebar"] a {
                    display: block;
                    color: #3D6E85;
                    text-decoration: none;
                    padding: 10px 5px;
                    border-radius: 6px;
                }
                [data-testid="stSidebar"] a:hover {
                    background-color: #FFFFFF;
                }
                </style>
                ''',
                unsafe_allow_html=True)
    st.html('<font size=4><font color=#3D6E85>Menú de Navegación</font>')
    st.markdown('[Inicio](#inicio)')
    st.markdown('[Acerca de los Datos](#acerca-de)')
    st.markdown('[Evolución de Energía Activa](#evolucion)')
    st.markdown('[Indicadores de Energía Activa](#indicadores)')
    st.markdown('[Gráfico por Municipio](#barras)')
    st.markdown('[Gráfico por Departamento](#tortas)')