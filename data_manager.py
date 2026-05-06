import pandas as pd

# Módulo encargado de la lectura y limpieza inicial de datos

def load_data(file):
    """
    Carga un archivo CSV o Excel y retorna un DataFrame de Pandas junto con un posible mensaje de error.
    Implementa manejo de excepciones para lidiar con archivos corruptos o formatos inválidos.
    
    Args:
        file: Objeto de archivo subido a través de Streamlit (UploadedFile).
        
    Returns:
        tuple: (df, error_msg) -> DataFrame o None si hubo error, y mensaje de error o None.
    """
    try:
        # Obtenemos el nombre del archivo para identificar su extensión.
        # Lo convertimos a minúsculas para evitar problemas con extensiones como '.CSV' o '.XLSX'.
        file_name = getattr(file, "name", str(file)).lower()
        
        # Leemos el archivo dependiendo de su extensión utilizando los métodos de Pandas correspondientes
        if file_name.endswith('.csv'):
            df = pd.read_csv(file)
        elif file_name.endswith(('.xls', '.xlsx')):
            df = pd.read_excel(file)
        else:
            return None, "Formato de archivo no soportado. Por favor usa un archivo .csv, .xls o .xlsx."
        
        # Validamos que el archivo no esté vacío después de intentar parsearlo
        if df.empty:
            return None, "El archivo está vacío o no contiene datos válidos."
            
        # Imprimimos en la consola del servidor un resumen de los datos cargados para depuración
        print(f"\n--- Resumen de Datos: {getattr(file, 'name', 'Archivo')} ---")
        print(f"Total de filas: {df.shape[0]}")
        print(f"Total de columnas: {df.shape[1]}")
        print("\nColumnas y Tipos de Datos:")
        print(df.dtypes)
        print("-----------------------------------\n")
        
        # Retornamos el DataFrame con éxito y el mensaje de error como None
        return df, None
        
    except pd.errors.EmptyDataError:
        # Error específico: El CSV no tiene columnas ni datos
        return None, "El archivo CSV parece estar completamente vacío o corrupto."
    except pd.errors.ParserError:
        # Error específico: El CSV tiene formato incorrecto, comas desalineadas, etc.
        return None, "Error de lectura. El archivo tiene una estructura corrupta o un delimitador inesperado."
    except Exception as e:
        # Capturamos cualquier otro error inesperado (ej. Excel protegido con contraseña, archivo dañado)
        return None, f"Error inesperado al intentar leer el archivo: {e}"
