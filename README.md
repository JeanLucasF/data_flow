# 📊 AI Data Analyst App

Una aplicación interactiva de análisis de datos impulsada por Inteligencia Artificial. Sube tus archivos CSV o Excel y utiliza modelos avanzados de Lenguaje (Groq - Llama 3) para obtener sugerencias de KPIs clave y generar visualizaciones interactivas utilizando lenguaje natural.

## 🌟 Características Principales

- **Carga de Datos Simplificada**: Soporte para formatos `.csv`, `.xls` y `.xlsx`.
- **Detección Automática y Limpieza**: Análisis seguro que evita el cuelgue de la aplicación ante archivos corruptos o vacíos.
- **Sugerencias de KPIs mediante IA**: Al cargar tus datos, la aplicación extrae una muestra y genera 3 sugerencias estratégicas de visualización enfocadas al negocio.
- **Chat Interactivo en Lenguaje Natural**: Pídele a la IA gráficos específicos ("Crea un gráfico de pastel mostrando las ventas por región") usando texto simple.
- **Generación Dinámica de Código**: El motor de IA escribe código fuente de `Plotly` en tiempo real y la aplicación lo ejecuta localmente de forma segura para renderizar gráficos altamente interactivos.
- **Dark Mode Moderno**: Interfaz de usuario premium diseñada con estética Dark y efectos "Glassmorphism" (Efecto Cristal).

## 📋 Requisitos Previos

Asegúrate de tener instalado Python (>=3.10) o un gestor de entornos como Anaconda/Miniconda.

## 🚀 Instalación y Configuración

**1. Navega al directorio del proyecto:**
```bash
cd tu_ruta_del_proyecto
```

**2. Crear y activar un entorno virtual (Recomendado con Conda):**
```bash
conda create -p ./env python=3.11 -y
conda activate ./env
```

**3. Instalar dependencias:**
```bash
pip install -r requirements.txt
```

## 🔑 Configuración de Seguridad (API Key de Groq)

Este proyecto utiliza el hardware optimizado de **Groq** ejecutando **Llama-3.3-70b-versatile** para un procesamiento analítico casi instantáneo.

1. En la raíz del proyecto, debes crear un archivo llamado exactamente `local_var.py`.
2. Añade la siguiente configuración con tu propia clave de API obtenida de [Groq Console](https://console.groq.com/):

```python
# Archivo de configuración local - NO COMPARTIR
GROQ_API_KEY = "tu_clave_de_groq_aqui"
```

> **Importante:** El archivo `local_var.py` está excluido en el `.gitignore` por defecto para proteger la privacidad de tu infraestructura.

## 💻 Uso de la Aplicación

Inicia la interfaz de servidor web ejecutando:

```bash
streamlit run app.py
```

### Flujo de Uso:
1. Una pestaña se abrirá de forma automática en tu navegador web.
2. Arrastra tu dataset a la zona designada en el **Panel Lateral (Sidebar)**.
3. Espera un par de segundos mientras el motor de Groq estudia la estructura de tus datos.
4. Interactúa con los botones de **Sugerencias de la IA** o utiliza la **Caja de Chat** inferior para graficar cualquier relación entre los datos que tengas en mente.

## 📂 Arquitectura de Archivos

- `app.py`: Punto de entrada de Streamlit. Renderiza la UI y gestiona el historial de chat junto al entorno dinámico de ejecución de código.
- `ai_engine.py`: Motor cerebro de la aplicación. Integra la SDK de Groq, forja los prompts sistemáticos y normaliza salidas JSON.
- `data_manager.py`: Capa de preprocesamiento, encargada de la ingesta de Pandas y manejo defensivo de errores en los datasets.
- `requirements.txt`: Listado de librerías estrictamente necesarias para el despliegue del proyecto.
- `local_var.py`: (Creado por el usuario) Almacén seguro de claves maestras.
