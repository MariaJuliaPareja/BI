import psycopg2

# --- CONFIGURA AQUÍ TUS DATOS DE CONEXIÓN ---
DB_NAME = "dw_gastocovid"
DB_USER = "diegobfcy"
DB_PASS = "root"
DB_HOST = "localhost" # o la IP de tu servidor
DB_PORT = "5432"
# ---------------------------------------------

def crear_esquema_dw():
    """
    Se conecta a la base de datos PostgreSQL y crea la estructura
    del Data Warehouse con un esquema de estrella.
    """
    conn = None
    try:
        # Establecer la conexión
        conn = psycopg2.connect(
            dbname=DB_NAME,
            user=DB_USER,
            password=DB_PASS,
            host=DB_HOST,
            port=DB_PORT
        )
        cur = conn.cursor()
        print("Conexión a PostgreSQL exitosa.")

        # --- LISTA DE SENTENCIAS SQL PARA CREAR LAS TABLAS ---
        
        sql_commands = [
            """
            CREATE TABLE IF NOT EXISTS dim_tiempo (
                id_tiempo SERIAL PRIMARY KEY,
                ano_eje INT,
                mes_eje INT
            );
            """,
            """
            CREATE TABLE IF NOT EXISTS dim_gobierno (
                id_gobierno SERIAL PRIMARY KEY,
                nivel_gobierno VARCHAR(1),
                nivel_gobierno_nombre VARCHAR(255)
            );
            """,
            """
            CREATE TABLE IF NOT EXISTS dim_sector (
                id_sector SERIAL PRIMARY KEY,
                sector VARCHAR(255),
                sector_nombre VARCHAR(255)
            );
            """,
            """
            CREATE TABLE IF NOT EXISTS dim_pliego (
                id_pliego SERIAL PRIMARY KEY,
                pliego VARCHAR(255),
                pliego_nombre VARCHAR(255)
            );
            """,
            """
            CREATE TABLE IF NOT EXISTS dim_ejecutora (
                id_ejecutora SERIAL PRIMARY KEY,
                sec_ejec VARCHAR(255),
                ejecutora VARCHAR(255),
                ejecutora_nombre VARCHAR(255)
            );
            """,
            """
            CREATE TABLE IF NOT EXISTS dim_ubicacion_ejecutora (
                id_ubicacion_ejecutora SERIAL PRIMARY KEY,
                departamento_ejecutora VARCHAR(255),
                departamento_ejecutora_nombre VARCHAR(255),
                provincia_ejecutora VARCHAR(255),
                provincia_ejecutora_nombre VARCHAR(255),
                distrito_ejecutora VARCHAR(255),
                distrito_ejecutora_nombre VARCHAR(255)
            );
            """,
            """
            CREATE TABLE IF NOT EXISTS dim_programa (
                id_programa SERIAL PRIMARY KEY,
                programa_ppto VARCHAR(255),
                programa_ppto_nombre VARCHAR(255)
            );
            """,
            """
            CREATE TABLE IF NOT EXISTS dim_proyecto (
                id_proyecto SERIAL PRIMARY KEY,
                tipo_act_proy VARCHAR(255),
                tipo_act_proy_nombre TEXT,
                producto_proyecto VARCHAR(255),
                producto_proyecto_nombre TEXT,
                actividad_accion_obra VARCHAR(255),
                actividad_accion_obra_nombre TEXT
            );
            """,
            """
            CREATE TABLE IF NOT EXISTS dim_funcion (
                id_funcion SERIAL PRIMARY KEY,
                sec_func VARCHAR(255),
                funcion VARCHAR(255),
                funcion_nombre VARCHAR(255),
                division_funcional VARCHAR(255),
                division_funcional_nombre VARCHAR(255),
                grupo_funcional VARCHAR(255),
                grupo_funcional_nombre VARCHAR(255)
            );
            """,
            """
            CREATE TABLE IF NOT EXISTS dim_meta (
                id_meta SERIAL PRIMARY KEY,
                meta VARCHAR(255),
                finalidad VARCHAR(255),
                meta_nombre VARCHAR(255)
            );
            """,
            """
            CREATE TABLE IF NOT EXISTS dim_ubicacion_meta (
                id_ubicacion_meta SERIAL PRIMARY KEY,
                departamento_meta VARCHAR(255),
                departamento_meta_nombre VARCHAR(255)
            );
            """,
            """
            CREATE TABLE IF NOT EXISTS dim_fuente_financiamiento (
                id_fuente_financiamiento SERIAL PRIMARY KEY,
                fuente_financiamiento VARCHAR(255),
                fuente_financiamiento_nombre VARCHAR(255),
                rubro VARCHAR(255),
                rubro_nombre VARCHAR(255),
                tipo_recurso VARCHAR(255),
                tipo_recurso_nombre VARCHAR(255)
            );
            """,
            """
            CREATE TABLE IF NOT EXISTS dim_gasto (
                id_gasto SERIAL PRIMARY KEY,
                categoria_gasto VARCHAR(255),
                categoria_gasto_nombre VARCHAR(255)
            );
            """,
            """
            CREATE TABLE IF NOT EXISTS dim_transaccion (
                id_transaccion SERIAL PRIMARY KEY,
                tipo_transaccion VARCHAR(1)
            );
            """,
            """
            CREATE TABLE IF NOT EXISTS dim_generica (
                id_generica SERIAL PRIMARY KEY,
                generica VARCHAR(255),
                generica_nombre VARCHAR(255)
            );
            """,
            """
            CREATE TABLE IF NOT EXISTS dim_subgenerica (
                id_subgenerica SERIAL PRIMARY KEY,
                subgenerica VARCHAR(255),
                subgenerica_nombre VARCHAR(255),
                subgenerica_det VARCHAR(255),
                subgenerica_det_nombre VARCHAR(255)
            );
            """,
            """
            CREATE TABLE IF NOT EXISTS dim_especifica (
                id_especifica SERIAL PRIMARY KEY,
                especifica VARCHAR(255),
                especifica_nombre VARCHAR(255),
                especifica_det VARCHAR(255),
                especifica_det_nombre VARCHAR(255)
            );
            """,
            """
            CREATE TABLE IF NOT EXISTS hechos_financieros (
                id_hecho SERIAL PRIMARY KEY,
                id_tiempo INT REFERENCES dim_tiempo(id_tiempo),
                id_gobierno INT REFERENCES dim_gobierno(id_gobierno),
                id_sector INT REFERENCES dim_sector(id_sector),
                id_pliego INT REFERENCES dim_pliego(id_pliego),
                id_ejecutora INT REFERENCES dim_ejecutora(id_ejecutora),
                id_ubicacion_ejecutora INT REFERENCES dim_ubicacion_ejecutora(id_ubicacion_ejecutora),
                id_programa INT REFERENCES dim_programa(id_programa),
                id_proyecto INT REFERENCES dim_proyecto(id_proyecto),
                id_funcion INT REFERENCES dim_funcion(id_funcion),
                id_meta INT REFERENCES dim_meta(id_meta),
                id_ubicacion_meta INT REFERENCES dim_ubicacion_meta(id_ubicacion_meta),
                id_fuente_financiamiento INT REFERENCES dim_fuente_financiamiento(id_fuente_financiamiento),
                id_gasto INT REFERENCES dim_gasto(id_gasto),
                id_transaccion INT REFERENCES dim_transaccion(id_transaccion),
                id_generica INT REFERENCES dim_generica(id_generica),
                id_subgenerica INT REFERENCES dim_subgenerica(id_subgenerica),
                id_especifica INT REFERENCES dim_especifica(id_especifica),
                monto_pia DECIMAL(18, 2),
                monto_pim DECIMAL(18, 2),
                monto_certificado DECIMAL(18, 2),
                monto_comprometido_anual DECIMAL(18, 2),
                monto_comprometido DECIMAL(18, 2),
                monto_devengado DECIMAL(18, 2),
                monto_girado DECIMAL(18, 2)
            );
            """
        ]

        # Ejecutar cada comando
        print("Creando tablas del Data Warehouse...")
        for command in sql_commands:
            cur.execute(command)
        
        # Confirmar los cambios
        conn.commit()
        print("¡Todas las tablas han sido creadas exitosamente!")

        # Cerrar el cursor
        cur.close()

    except (Exception, psycopg2.DatabaseError) as error:
        print(f"Error al conectar o crear las tablas: {error}")
    finally:
        if conn is not None:
            conn.close()
            print("Conexión a PostgreSQL cerrada.")

if __name__ == '__main__':
    crear_esquema_dw()