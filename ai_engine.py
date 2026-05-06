import os
import json
from groq import Groq

# Módulo encargado de la comunicación con la API de IA (Groq)
# y la generación tanto de código Python como de sugerencias estructuradas.

# Importamos la clave desde el archivo local de configuración
try:
    from local_var import GROQ_API_KEY
except ImportError:
    print("⚠️ ADVERTENCIA: No se encontró el archivo local_var.py con GROQ_API_KEY.")
    GROQ_API_KEY = ""

# Inicializamos el cliente de Groq
client = Groq(api_key=GROQ_API_KEY)

def suggest_kpis(columns: list, sample_data: str) -> dict:
    """
    Envía los nombres de columnas y una muestra representativa de los datos a Groq 
    para obtener 3 sugerencias de KPIs estratégicos en formato JSON.
    """
    prompt = f"""
Eres un experto Analista de Datos AI.
A continuación te proporciono las columnas y las primeras 5 filas de un dataset.
Tu tarea es sugerir exactamente 3 KPIs (Indicadores Clave de Rendimiento) que aporten valor analítico.

Columnas: {columns}
Muestra de datos (5 filas):
{sample_data}

REGLA ESTRICTA: Tu respuesta DEBE ser ÚNICAMENTE un objeto JSON válido. 
No incluyas texto adicional, saludos ni bloques markdown.
El JSON debe tener exactamente esta estructura:
{{
  "kpis": [
    {{
      "nombre": "Nombre del KPI",
      "descripcion": "Breve descripción de lo que mide y su valor de negocio",
      "tipo_grafico_sugerido": "barras, lineas, pastel, dispersion, etc."
    }},
    ... (3 elementos)
  ]
}}
"""
    
    try:
        # Petición a Groq
        # Usamos response_format={"type": "json_object"} para forzar un JSON válido
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2,
            response_format={"type": "json_object"}
        )
        
        result_text = response.choices[0].message.content.strip()
        
        # Limpieza defensiva en caso de markdown
        if result_text.startswith("```json"):
            result_text = result_text[7:]
        elif result_text.startswith("```"):
            result_text = result_text[3:]
            
        if result_text.endswith("```"):
            result_text = result_text[:-3]
            
        return json.loads(result_text.strip())
        
    except Exception as e:
        print(f"Error interno al generar KPIs con Groq: {e}")
        return {"error": str(e), "kpis": []}

def generate_plotly_code(query: str, columns: list, sample_data: str) -> str:
    """
    Traduce la petición en lenguaje natural del usuario a código de Python (Plotly) ejecutable usando Groq.
    """
    prompt = f"""
Eres un experto programador en Python y Científico de Datos.
El usuario tiene un DataFrame de pandas cargado en memoria bajo la variable `df`.

Columnas: {columns}
Muestra de datos (5 filas):
{sample_data}

Solicitud del usuario: "{query}"

Tu tarea es escribir el código en Python usando la librería Plotly (importada como px o go) para generar el gráfico solicitado.

REGLAS ESTRICTAS:
1. El código debe asumir que el dataframe `df` ya existe. NO uses pd.read_csv ni intentes cargar datos.
2. Debes guardar el gráfico resultante en una variable estrictamente llamada `fig`. (Ejemplo: `fig = px.bar(df, x='col1', y='col2')`).
3. NO incluyas comandos como `fig.show()`. La app se encargará de renderizar 'fig'.
4. Devuelve ÚNICAMENTE el código fuente de Python limpio. Nada de saludos ni explicaciones de los pasos.
"""
    
    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.0
        )
        
        result_text = response.choices[0].message.content.strip()
        
        # Limpieza defensiva de markdown
        if result_text.startswith("```python"):
            result_text = result_text[9:]
        elif result_text.startswith("```"):
            result_text = result_text[3:]
            
        if result_text.endswith("```"):
            result_text = result_text[:-3]
            
        return result_text.strip()
        
    except Exception as e:
        print(f"Error interno al generar código Plotly con Groq: {e}")
        return ""
