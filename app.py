import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from data_manager import load_data
from ai_engine import suggest_kpis, generate_plotly_code

# --- CONFIGURACIÓN DE LA PÁGINA ---
# Establecemos el diseño para ocupar toda la pantalla y el título de la pestaña del navegador
st.set_page_config(page_title="AI Data Analyst App", layout="wide", page_icon="📊")

# --- INYECCIÓN DE CSS: DISEÑO DARK MODE MODERNO ---
# Modificamos los estilos por defecto de Streamlit usando CSS puro (HTML inyectado)
st.markdown("""
<style>
    /* Fondo oscuro moderno y texto claro */
    .stApp {
        background-color: #0B0F19; 
        color: #E2E8F0;
    }
    
    /* Estilo de los botones principales (Gradiente vibrante) */
    .stButton>button {
        background: linear-gradient(135deg, #6366F1 0%, #8B5CF6 100%);
        color: white;
        border: none;
        border-radius: 8px;
        font-weight: 600;
        padding: 0.6rem;
        transition: all 0.3s ease-in-out;
    }
    
    /* Animación de elevación al pasar el mouse por los botones */
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 15px rgba(139, 92, 246, 0.4);
    }
    
    /* Tarjetas de información (KPIs) usando Glassmorphism (Efecto Cristal) */
    div.stAlert {
        background-color: rgba(30, 41, 59, 0.65);
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 12px;
        color: #F1F5F9;
    }
    
    /* Panel lateral oscuro y profundo */
    [data-testid="stSidebar"] {
        background-color: #0F172A;
        border-right: 1px solid rgba(255, 255, 255, 0.05);
    }
    
    /* Títulos atractivos y minimalistas */
    h1, h2, h3 {
        color: #F8FAFC !important;
        font-family: 'Inter', sans-serif;
    }
    
    /* Caja de entrada de chat flotante y elegante */
    [data-testid="stChatInput"] {
        background-color: #1E293B;
        border-radius: 20px;
        border: 1px solid rgba(255, 255, 255, 0.1);
    }
</style>
""", unsafe_allow_html=True)

# Título principal de la aplicación
st.title("📊 AI Data Analyst App")

# --- BARRA LATERAL (SIDEBAR) PARA CARGA DE DATOS ---
with st.sidebar:
    st.header("1. Cargar Datos")
    st.caption("Soporta formatos .csv, .xls y .xlsx")
    # Widget de carga de archivos
    uploaded_file = st.file_uploader("", type=["csv", "xls", "xlsx"])

# --- LÓGICA PRINCIPAL (Solo se ejecuta si hay archivo cargado) ---
if uploaded_file is not None:
    
    # Validamos si el archivo cargado es diferente al guardado en memoria.
    # Esto evita reprocesar y hacer llamadas a la IA cada vez que interactuamos con la página.
    if "df" not in st.session_state or st.session_state.get("file_name") != uploaded_file.name:
        
        # Llamamos a nuestra función de carga con MANEJO DE ERRORES
        df, error_msg = load_data(uploaded_file)
        
        # Si la función detectó un archivo corrupto, mostramos el error y detenemos la app
        if error_msg:
            st.sidebar.error("Error al leer el archivo.")
            st.error(f"❌ No se pudo procesar el archivo: {error_msg}")
            st.info("💡 Asegúrate de que el archivo no esté protegido con contraseña o dañado internamente.")
            st.stop() # Detiene la ejecución aquí
            
        if df is not None:
            # Guardamos el DataFrame exitoso en la memoria de la sesión
            st.session_state["df"] = df
            st.session_state["file_name"] = uploaded_file.name
            
            # Pedimos a la IA que nos sugiera 3 KPIs analizando solo el encabezado y las 5 primeras filas
            with st.spinner("🧠 Analizando datos y sugiriendo KPIs..."):
                columns = df.columns.tolist()
                sample_data = df.head().to_csv(index=False)
                suggestions = suggest_kpis(columns, sample_data)
                
                # Almacenamos los KPIs para renderizarlos luego
                st.session_state["kpi_suggestions"] = suggestions.get("kpis", [])
            
            # Reiniciamos las variables del chat porque cargamos un archivo nuevo
            st.session_state["chat_history"] = []
            st.session_state["shortcut_query"] = None
        else:
            st.stop()
            
    # Recuperamos los datos de la memoria
    df = st.session_state["df"]
    
    # Vista previa colapsable de los datos
    with st.expander("🔍 Ver vista previa de la tabla (5 primeras filas)"):
        st.dataframe(df.head())

    # --- SECCIÓN: SUGERENCIAS DE IA ---
    kpis = st.session_state.get("kpi_suggestions", [])
    if kpis:
        st.subheader("💡 Descubrimientos Sugeridos")
        
        # Distribuimos los KPIs equitativamente usando columnas de Streamlit
        cols = st.columns(len(kpis))
        for i, kpi in enumerate(kpis):
            with cols[i]:
                # Mostramos la tarjeta de la sugerencia
                st.info(f"**{kpi.get('nombre')}**\n\n{kpi.get('descripcion')}")
                
                # Botón de atajo: En lugar de que el usuario escriba, simulamos que pidió este gráfico
                if st.button(f"📊 Generar Gráfico", key=f"btn_kpi_{i}", use_container_width=True):
                    tipo_grafico = kpi.get("tipo_grafico_sugerido", "gráfico")
                    # Registramos el atajo en la memoria para procesarlo en el bloque de chat
                    st.session_state["shortcut_query"] = f"Genera un {tipo_grafico} detallado para analizar el KPI: {kpi.get('nombre')}."

    st.divider() # Línea divisoria elegante
    
    # --- SECCIÓN: CHAT Y GENERACIÓN DE GRÁFICOS ---
    st.subheader("💬 Chatea con tus datos")
    
    # Renderizamos el historial previo (mensajes del usuario y respuestas de la IA con gráficos)
    for msg in st.session_state.get("chat_history", []):
        with st.chat_message(msg["role"]):
            if "text" in msg:
                st.markdown(msg["text"]) # Texto de la respuesta
            if "fig" in msg:
                st.plotly_chart(msg["fig"], use_container_width=True) # Gráfico Plotly renderizado
            if "code" in msg:
                # El código generado se esconde en un expander para no ensuciar la vista de chat
                with st.expander("Ver código ejecutado"):
                    st.code(msg["code"], language="python")

    # Capturamos la entrada del usuario en el cuadro de chat
    user_query = st.chat_input("Ejemplo: 'Crea un gráfico de barras mostrando las ventas por categoría'")
    
    # Si el usuario usó un botón sugerido o escribió algo, lo procesamos
    shortcut_query = st.session_state.get("shortcut_query", None)
    query = user_query or shortcut_query

    # Si hay una petición activa
    if query:
        # Limpiamos el atajo para evitar que se ejecute en bucle en futuros refrescos
        if st.session_state.get("shortcut_query"):
            st.session_state["shortcut_query"] = None
            
        # Añadimos la petición del usuario al historial visual
        st.session_state["chat_history"].append({"role": "user", "text": query})
        with st.chat_message("user"):
            st.markdown(query)

        # Generamos la respuesta
        with st.chat_message("assistant"):
            with st.spinner("🤖 Generando visualización..."):
                columns = df.columns.tolist()
                sample_data = df.head().to_csv(index=False)
                
                # Solicitamos el código Python a la IA
                code = generate_plotly_code(query, columns, sample_data)
                
                if code:
                    # Entorno local controlado donde se ejecutará el código (Sandboxing básico)
                    # Le entregamos a la función exec() las librerías permitidas y el DataFrame
                    local_env = {
                        "df": df,
                        "px": px,
                        "go": go,
                        "pd": pd
                    }
                    try:
                        # MANEJO DE ERRORES AL EJECUTAR CÓDIGO
                        # Ejecutamos el string generado dinámicamente
                        exec(code, {}, local_env)
                        
                        # Comprobamos que el código realmente creó la variable 'fig' como le ordenamos
                        if "fig" in local_env:
                            fig = local_env["fig"]
                            st.plotly_chart(fig, use_container_width=True) # Mostrar en pantalla
                            
                            # Guardar éxito en el historial
                            st.session_state["chat_history"].append({
                                "role": "assistant",
                                "text": "✅ Aquí tienes el gráfico que solicitaste:",
                                "fig": fig,
                                "code": code
                            })
                        else:
                            # Caso: El código funcionó pero no creó 'fig'
                            error_msg = "⚠️ La IA generó código, pero omitió guardar el resultado en la variable 'fig'."
                            st.error(error_msg)
                            st.code(code, language="python") # Mostramos el código defectuoso para auditar
                            st.session_state["chat_history"].append({"role": "assistant", "text": error_msg, "code": code})
                            
                    except Exception as e:
                        # Caso: El código de la IA falló por errores de sintaxis o lógica (Ej. columna no existente)
                        error_msg = f"❌ Ocurrió un error al intentar dibujar el gráfico: `{e}`"
                        st.error(error_msg)
                        st.code(code, language="python")
                        st.session_state["chat_history"].append({"role": "assistant", "text": error_msg, "code": code})
                else:
                    st.error("❌ No pudimos obtener una respuesta de los servidores de IA en este momento.")
else:
    # Pantalla de bienvenida (se muestra si no hay archivo)
    st.info("👈 Para empezar la magia, por favor arrastra un archivo en la barra lateral izquierda.")
