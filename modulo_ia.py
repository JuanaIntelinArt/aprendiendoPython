import sqlite3
import os
from colorama import init, Fore, Style 
from datetime import datetime

# 1. Configuración de Colores y Título (UX)
# ---
init(autoreset=True) 
AZUL_OSCURO = Fore.BLUE 
PLOMO = Fore.LIGHTBLACK_EX + Style.BRIGHT 
CIAN = Fore.CYAN 
EXITO = Fore.GREEN 
ERROR = Fore.RED 

NOMBRE_BD = "cerebro_ia.db"

def titulo_moderno(texto, autor):
    """Muestra el título principal con estilo moderno."""
    os.system('cls' if os.name == 'nt' else 'clear') # Limpia la consola
    print(AZUL_OSCURO + "--------------------------------------------------------------------------------")
    print(PLOMO + Style.BRIGHT + f"--- {texto.upper()} ---")
    print(PLOMO + f"--- {autor} ---")
    print(AZUL_OSCURO + "--------------------------------------------------------------------------------\n")

# 2. Funciones de la Base de Datos (Core del Módulo)
# ---

def conectar_bd():
    """Conecta o crea la base de datos."""
    try:
        conn = sqlite3.connect(NOMBRE_BD)
        return conn
    except sqlite3.Error as e:
        print(f"{ERROR} [ERROR] No se pudo conectar a la BD: {e}")
        return None

def crear_tabla(conn):
    """Crea la tabla 'tareas' si no existe."""
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tareas (
            id INTEGER PRIMARY KEY,
            descripcion TEXT NOT NULL,
            fecha_creacion TEXT NOT NULL,
            estado TEXT NOT NULL -- 'PENDIENTE' o 'COMPLETADA'
        );
    """)
    conn.commit()

def inicializar_tareas(conn):
    """Inserta tareas iniciales si la tabla está vacía (para empezar rápido)."""
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM tareas")
    
    # Solo inserta si la tabla está vacía
    if cursor.fetchone()[0] == 0:
        # Tareas de ejemplo enfocadas en el camino hacia la IA
        tareas_iniciales = [
            ("Configurar entorno (VSC, Python, Git) - Listo para el desarrollo.", "COMPLETADA"),
            ("Aprender la sintaxis básica de Python (if/for/def).", "COMPLETADA"),
            ("Dominar las operaciones CRUD con la librería 'sqlite3'.", "PENDIENTE"),
            ("Introducción a la estructura de datos DataFrame con Pandas.", "PENDIENTE"),
            ("Visualizar datos con Matplotlib/Seaborn.", "PENDIENTE"),
            ("Estudiar el concepto de Regresión Lineal (Primer modelo de IA con Scikit-learn).", "PENDIENTE"),
        ]
        
        fecha = datetime.now().strftime("%Y-%m-%d %H:%M")
        for desc, estado in tareas_iniciales:
            cursor.execute("INSERT INTO tareas (descripcion, fecha_creacion, estado) VALUES (?, ?, ?)", 
                           (desc, fecha, estado))
        conn.commit()
        print(f"{EXITO} [INFO] Se precargaron {len(tareas_iniciales)} tareas iniciales para empezar.\n")
    else:
        print(f"{CIAN} [INFO] Tareas cargadas. El 'cerebro' ya tiene información previa.\n")


def agregar_tarea(conn):
    """Crea un registro (CREATE en CRUD)."""
    descripcion = input(f"{CIAN} > Ingresa la descripción de la Tarea (Enfoque IA): {PLOMO}").strip()
    if not descripcion:
        print(f"{ERROR} La descripción no puede estar vacía.")
        return

    fecha = datetime.now().strftime("%Y-%m-%d %H:%M")
    estado = "PENDIENTE" 

    try:
        cursor = conn.cursor()
        cursor.execute("INSERT INTO tareas (descripcion, fecha_creacion, estado) VALUES (?, ?, ?)", 
                       (descripcion, fecha, estado))
        conn.commit()
        print(f"{EXITO} [ÉXITO] Tarea '{descripcion[:30]}...' agregada al 'cerebro'.")
    except sqlite3.Error as e:
        print(f"{ERROR} [ERROR] Error al agregar tarea: {e}")

def ver_tareas(conn):
    """Lee y muestra los registros (READ en CRUD)."""
    cursor = conn.cursor()
    cursor.execute("SELECT id, descripcion, fecha_creacion, estado FROM tareas ORDER BY estado ASC, id DESC")
    tareas = cursor.fetchall()

    print(PLOMO + "\n--- LISTA DE TAREAS (ESTADO DEL CEREBRO) ---\n")
    if not tareas:
        print(CIAN + "   > El 'cerebro' está limpio. ¡Hora de cargar más tareas!\n")
        return

    # Formato de tabla moderna
    print(f"{CIAN}{'ID':<4} | {'TAREA':<50} | {'CREACIÓN':<18} | {'ESTADO':<12}{Style.RESET_ALL}")
    print(AZUL_OSCURO + "--------------------------------------------------------------------------------------------------")

    for id, desc, fecha, estado in tareas:
        color_estado = EXITO if estado == 'COMPLETADA' else CIAN
        print(f"{PLOMO}{id:<4} | {desc:<50} | {fecha:<18} | {color_estado}{estado:<12}{Style.RESET_ALL}")
    print("\n")

def actualizar_tarea(conn):
    """Actualiza un registro (UPDATE en CRUD)."""
    ver_tareas(conn)
    try:
        tarea_id = int(input(f"{CIAN} > ID de la Tarea a Marcar como DOMINADA: {PLOMO}"))
    except ValueError:
        print(f"{ERROR} ID inválido. Debe ser un número.")
        return

    try:
        cursor = conn.cursor()
        cursor.execute("UPDATE tareas SET estado = 'COMPLETADA' WHERE id = ?", (tarea_id,))
        
        if cursor.rowcount > 0:
            conn.commit()
            print(f"{EXITO} [ÉXITO] Tarea ID {tarea_id} marcada como DOMINADA. ¡Avance en la IA!")
        else:
            print(f"{ERROR} No se encontró la Tarea con ID {tarea_id}.")
    except sqlite3.Error as e:
        print(f"{ERROR} [ERROR] Error al actualizar: {e}")

def eliminar_tarea(conn):
    """Elimina un registro (DELETE en CRUD)."""
    ver_tareas(conn)
    try:
        tarea_id = int(input(f"{CIAN} > ID de la Tarea a ELIMINAR del 'Cerebro': {PLOMO}"))
    except ValueError:
        print(f"{ERROR} ID inválido. Debe ser un número.")
        return

    try:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM tareas WHERE id = ?", (tarea_id,))
        
        if cursor.rowcount > 0:
            conn.commit()
            print(f"{EXITO} [ÉXITO] Tarea ID {tarea_id} eliminada. ¡Memoria liberada!")
        else:
            print(f"{ERROR} No se encontró la Tarea con ID {tarea_id}.")
    except sqlite3.Error as e:
        print(f"{ERROR} [ERROR] Error al eliminar: {e}")

# 3. Función Principal (El Motor del Módulo)
# ---

def main():
    conn = conectar_bd()
    if conn is None:
        return 

    crear_tabla(conn)
    inicializar_tareas(conn) # Llama a la función de precarga

    while True:
        titulo_moderno("ENTENDIENDO LA IA, UNA ACERCACIÓN...", "Proyecto AprendiendoPython | Juana Figueroa | Asistente Gemini")
        print(PLOMO + "Selecciona una opción para gestionar tu aprendizaje:")
        
        # Opciones Claras (UX)
        print(f"{CIAN} [1] {PLOMO} + Cargar nueva Tarea/Concepto (CREATE)")
        print(f"{CIAN} [2] {PLOMO} > Ver el Estado Actual del 'Cerebro' (READ)")
        print(f"{CIAN} [3] {PLOMO} ^ Marcar Tarea como Dominada (UPDATE)")
        print(f"{CIAN} [4] {PLOMO} - Olvidar/Eliminar Tarea (DELETE)")
        print(f"{CIAN} [5] {PLOMO} x Salir del Módulo")
        
        opcion = input(f"{AZUL_OSCURO}\n > Elige la opción (1-5): {PLOMO}")

        if opcion == '1':
            agregar_tarea(conn)
        elif opcion == '2':
            ver_tareas(conn)
        elif opcion == '3':
            actualizar_tarea(conn)
        elif opcion == '4':
            eliminar_tarea(conn)
        elif opcion == '5':
            print(f"\n{EXITO} ¡Módulo Finalizado! Los datos de tu progreso se guardaron en {NOMBRE_BD}. ¡A seguir con el aprendizaje de IA!")
            conn.close()
            break
        else:
            print(f"{ERROR} Opción inválida. Intenta de nuevo.")
        
        # Pausa para que el joven usuario pueda leer el resultado
        input(f"\n{CIAN} Presiona ENTER para continuar al menú principal...")

if __name__ == "__main__":
    main()