import pandas as pd
from sqlalchemy import create_engine
import time

DB_USER = "diegobfcy"
DB_PASS = "root"
DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "dw_gastocovid"

FILE_PATHS = [
    '2020-Gasto-COVID-19.csv',
    '2021-Gasto-COVID-19.csv',
    '2022-Gasto-COVID-19.csv',
    '2023-Gasto-COVID-19.csv',
    '2024-Gasto-COVID-19.csv'
]

DIMENSION_MAPPING = {
    'dim_tiempo': ['ano_eje', 'mes_eje'],
    'dim_gobierno': ['nivel_gobierno', 'nivel_gobierno_nombre'],
    'dim_sector': ['sector', 'sector_nombre'],
    'dim_pliego': ['pliego', 'pliego_nombre'],
    'dim_ejecutora': ['sec_ejec', 'ejecutora', 'ejecutora_nombre'],
    'dim_ubicacion_ejecutora': ['departamento_ejecutora', 'departamento_ejecutora_nombre', 'provincia_ejecutora', 'provincia_ejecutora_nombre', 'distrito_ejecutora', 'distrito_ejecutora_nombre'],
    'dim_programa': ['programa_ppto', 'programa_ppto_nombre'],
    'dim_proyecto': ['tipo_act_proy', 'tipo_act_proy_nombre', 'producto_proyecto', 'producto_proyecto_nombre', 'actividad_accion_obra', 'actividad_accion_obra_nombre'],
    'dim_funcion': ['sec_func', 'funcion', 'funcion_nombre', 'division_funcional', 'division_funcional_nombre', 'grupo_funcional', 'grupo_funcional_nombre'],
    'dim_meta': ['meta', 'finalidad', 'meta_nombre'],
    'dim_ubicacion_meta': ['departamento_meta', 'departamento_meta_nombre'],
    'dim_fuente_financiamiento': ['fuente_financiamiento', 'fuente_financiamiento_nombre', 'rubro', 'rubro_nombre', 'tipo_recurso', 'tipo_recurso_nombre'],
    'dim_gasto': ['categoria_gasto', 'categoria_gasto_nombre'],
    'dim_transaccion': ['tipo_transaccion'],
    'dim_generica': ['generica', 'generica_nombre'],
    'dim_subgenerica': ['subgenerica', 'subgenerica_nombre', 'subgenerica_det', 'subgenerica_det_nombre'],
    'dim_especifica': ['especifica', 'especifica_nombre', 'especifica_det', 'especifica_det_nombre']
}

FACT_METRICS = [
    'monto_pia', 'monto_pim', 'monto_certificado', 'monto_comprometido_anual',
    'monto_comprometido', 'monto_devengado', 'monto_girado'
]

def get_db_engine():
    url = f"postgresql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    return create_engine(url)

def truncate_tables(engine):
    tables_to_truncate = ['hechos_financieros'] + list(DIMENSION_MAPPING.keys())
    tables_to_truncate.reverse() 
    
    with engine.connect() as connection:
        print("🧹 Vaciando tablas para una carga limpia...")
        connection.execute(f"TRUNCATE TABLE {', '.join(tables_to_truncate)} RESTART IDENTITY CASCADE;")
        print("✅ Tablas vaciadas correctamente.")

def extract_data(file_paths, numeric_cols):
    print(f"📄 Extrayendo datos de {len(file_paths)} archivos...")
    all_dfs = []
    for file in file_paths:
        try:
            df = pd.read_csv(file, dtype=str, low_memory=False)
            all_dfs.append(df)
            print(f"  -> Se leyó '{file}' con {len(df)} filas.")
        except FileNotFoundError:
            print(f"  -> ⚠️  ADVERTENCIA: No se encontró el archivo '{file}'. Será omitido.")

    if not all_dfs:
        print("❌ No se encontraron datos para procesar. Terminando el script.")
        return None
        
    full_df = pd.concat(all_dfs, ignore_index=True)
    full_df.columns = [col.lower() for col in full_df.columns]
    
    print("  -> Convirtiendo columnas de montos a tipo numérico...")
    for col in numeric_cols:
        full_df[col] = pd.to_numeric(full_df[col], errors='coerce').fillna(0)

    print(f"✅ Extracción completa. Total de filas a procesar: {len(full_df)}")
    return full_df

def transform_and_load(df, engine):
    print("\n🔄 Iniciando el proceso de Transformación y Carga...")

    print("  -> Paso 1 de 2: Procesando y cargando dimensiones...")
    dimension_keys = {}
    
    for dim_name, columns in DIMENSION_MAPPING.items():
        df_dim = df[columns].drop_duplicates().reset_index(drop=True)
        
        df_dim.to_sql(dim_name, engine, if_exists='append', index=False)
        
        df_dim_with_id = pd.read_sql(f'SELECT * FROM {dim_name}', engine)
        
        pk_name = f'id_{dim_name.replace("dim_", "")}'
        dimension_keys[dim_name] = {
            'pk': pk_name,
            'df': df_dim_with_id
        }
        print(f"    -> Dimensión '{dim_name}' cargada con {len(df_dim_with_id)} registros.")

    print("\n  -> Paso 2 de 2: Construyendo y cargando la tabla de hechos...")
    df_facts = df.copy()

    for dim_name, dim_data in dimension_keys.items():
        df_dim_with_id = dim_data['df']
        columns = DIMENSION_MAPPING[dim_name]
        pk_name = dim_data['pk']
        
        df_dim_with_id.rename(columns={pk_name: f'id_{dim_name}'}, inplace=True)
        
        for col in columns:
            df_dim_with_id[col] = df_dim_with_id[col].astype(str)
        df_facts = pd.merge(df_facts, df_dim_with_id, on=columns, how='left')
    
    print("    -> Merge de todas las dimensiones completado.")

    fact_columns = [f'id_{dim_name}' for dim_name in dimension_keys.keys()] + FACT_METRICS
    df_facts_final = df_facts[fact_columns]

    rename_dict = {f'id_{dim_name}': f'id_{dim_name.replace("dim_", "")}' for dim_name in dimension_keys.keys()}
    df_facts_final.rename(columns=rename_dict, inplace=True)

    print(f"    -> Cargando {len(df_facts_final)} registros en la tabla 'hechos_financieros'...")
    df_facts_final.to_sql('hechos_financieros', engine, if_exists='append', index=False)
    print("    -> Carga de la tabla de hechos finalizada.")

def main():

    start_time = time.time()
    print("🚀 Iniciando Proceso ETL...")
    
    engine = get_db_engine()
    

    # Extracción
    df = extract_data(FILE_PATHS, FACT_METRICS)
    
    if df is None or df.empty:
        return

    # Transformación y Carga
    transform_and_load(df, engine)
    
    end_time = time.time()
    print(f"\n🎉 ¡Proceso ETL completado en {end_time - start_time:.2f} segundos!")

if __name__ == '__main__':
    main()