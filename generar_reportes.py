import pandas as pd
from sqlalchemy import create_engine
import matplotlib.pyplot as plt
import seaborn as sns
import os

# --- CONFIGURACIÓN ---
# 1. Credenciales de la base de datos PostgreSQL (¡Usa las tuyas!)
DB_USER = "diegobfcy"
DB_PASS = "root"
DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "dw_gastocovid"

# 2. Directorio para guardar los gráficos
OUTPUT_DIR = "reportes_graficos"
# --- FIN DE LA CONFIGURACIÓN ---


def get_db_engine():
    """Crea y retorna un motor de conexión de SQLAlchemy."""
    url = f"postgresql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    return create_engine(url)

def setup_graphics():
    """Configura el estilo visual de los gráficos."""
    sns.set_theme(style="whitegrid")
    plt.rc('figure', figsize=(12, 7))
    # Crear el directorio de salida si no existe
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)
    print(f"📂 Los gráficos se guardarán en la carpeta: '{OUTPUT_DIR}'")

def format_currency(value, pos):
    """Formatea un número como moneda en millones."""
    if value >= 1e6:
        return f'S/ {value*1e-6:,.1f}M'
    elif value >= 1e3:
        return f'S/ {value*1e-3:,.1f}K'
    return f'S/ {value:,.0f}'

def reporte_gasto_temporal(engine):
    """
    Genera un reporte sobre la evolución del gasto devengado a lo largo del tiempo.
    """
    print("\n--- 1. Generando Reporte: Evolución del Gasto Devengado por Mes ---")
    
    query = """
    SELECT
        t.ano_eje,
        t.mes_eje,
        SUM(h.monto_devengado) as total_devengado
    FROM hechos_financieros h
    JOIN dim_tiempo t ON h.id_tiempo = t.id_tiempo
    WHERE t.mes_eje != 0
    GROUP BY t.ano_eje, t.mes_eje
    ORDER BY t.ano_eje, t.mes_eje;
    """
    df = pd.read_sql(query, engine)

    if df.empty:
        print("No se encontraron datos para este reporte.")
        return

    # Crear una columna de fecha para graficar
    df['fecha'] = pd.to_datetime(df['ano_eje'].astype(str) + '-' + df['mes_eje'].astype(str) + '-01')

    # Imprimir cifras clave
    gasto_total = df['total_devengado'].sum()
    ano_mayor_gasto = df.groupby('ano_eje')['total_devengado'].sum().idxmax()
    print(f"💰 Gasto Devengado Total (todos los años): S/ {gasto_total:,.2f}")
    print(f"📈 Año con mayor gasto: {ano_mayor_gasto}")

    # Generar el gráfico
    plt.figure()
    ax = sns.lineplot(data=df, x='fecha', y='total_devengado', marker='o')
    ax.yaxis.set_major_formatter(plt.FuncFormatter(format_currency))
    plt.title('Evolución Mensual del Gasto Devengado (COVID-19)', fontsize=16)
    plt.xlabel('Fecha', fontsize=12)
    plt.ylabel('Monto Devengado', fontsize=12)
    plt.xticks(rotation=45)
    plt.tight_layout()
    
    # Guardar el gráfico
    output_path = os.path.join(OUTPUT_DIR, "1_evolucion_gasto_mensual.png")
    plt.savefig(output_path)
    print(f"✅ Gráfico guardado en: {output_path}")
    plt.close()


def reporte_top_sectores(engine):
    """
    Genera un reporte mostrando el top 10 de sectores con mayor gasto devengado.
    """
    print("\n--- 2. Generando Reporte: Top 10 Sectores por Gasto Devengado ---")

    query = """
    SELECT
        s.sector_nombre,
        SUM(h.monto_devengado) as total_devengado
    FROM hechos_financieros h
    JOIN dim_sector s ON h.id_sector = s.id_sector
    GROUP BY s.sector_nombre
    ORDER BY total_devengado DESC
    LIMIT 10;
    """
    df = pd.read_sql(query, engine)

    if df.empty:
        print("No se encontraron datos para este reporte.")
        return

    # Imprimir la tabla de resultados
    print("📋 Top 10 Sectores:")
    df_display = df.copy()
    df_display['total_devengado'] = df_display['total_devengado'].apply(lambda x: f"S/ {x:,.2f}")
    print(df_display.to_string(index=False))

    # Generar el gráfico
    plt.figure()
    ax = sns.barplot(data=df, x='total_devengado', y='sector_nombre', palette='viridis')
    ax.xaxis.set_major_formatter(plt.FuncFormatter(format_currency))
    plt.title('Top 10 Sectores por Gasto Devengado Total', fontsize=16)
    plt.xlabel('Monto Devengado Total', fontsize=12)
    plt.ylabel('Sector', fontsize=12)
    plt.tight_layout()
    
    # Guardar el gráfico
    output_path = os.path.join(OUTPUT_DIR, "2_top_10_sectores.png")
    plt.savefig(output_path)
    print(f"✅ Gráfico guardado en: {output_path}")
    plt.close()


def reporte_gasto_por_gobierno(engine):
    """
    Genera un reporte de la distribución del gasto por nivel de gobierno.
    """
    print("\n--- 3. Generando Reporte: Distribución de Gasto por Nivel de Gobierno ---")

    query = """
    SELECT
        g.nivel_gobierno_nombre,
        SUM(h.monto_devengado) as total_devengado
    FROM hechos_financieros h
    JOIN dim_gobierno g ON h.id_gobierno = g.id_gobierno
    GROUP BY g.nivel_gobierno_nombre
    ORDER BY total_devengado DESC;
    """
    df = pd.read_sql(query, engine)
    
    if df.empty:
        print("No se encontraron datos para este reporte.")
        return

    # Imprimir la tabla de resultados
    print("📊 Distribución del Gasto:")
    df['porcentaje'] = (df['total_devengado'] / df['total_devengado'].sum()) * 100
    df_display = df.copy()
    df_display['total_devengado'] = df_display['total_devengado'].apply(lambda x: f"S/ {x:,.2f}")
    df_display['porcentaje'] = df_display['porcentaje'].apply(lambda x: f"{x:.2f}%")
    print(df_display.to_string(index=False))
    
    # Generar el gráfico
    plt.figure()
    plt.pie(
        df['total_devengado'],
        labels=df['nivel_gobierno_nombre'],
        autopct='%1.1f%%',
        startangle=140,
        colors=sns.color_palette('pastel')
    )
    plt.title('Distribución del Gasto por Nivel de Gobierno', fontsize=16)
    plt.axis('equal')  # Asegura que el gráfico sea un círculo.
    plt.tight_layout()
    
    # Guardar el gráfico
    output_path = os.path.join(OUTPUT_DIR, "3_distribucion_por_gobierno.png")
    plt.savefig(output_path)
    print(f"✅ Gráfico guardado en: {output_path}")
    plt.close()


def main():
    """Función principal que orquesta la generación de reportes."""
    print("🚀 Iniciando la generación de reportes...")
    
    try:
        engine = get_db_engine()
        # Verificar la conexión
        connection = engine.connect()
        connection.close()
        print("✅ Conexión a la base de datos exitosa.")
    except Exception as e:
        print(f"❌ Error al conectar a la base de datos: {e}")
        return

    setup_graphics()
    
    # Generar cada uno de los reportes
    reporte_gasto_temporal(engine)
    reporte_top_sectores(engine)
    reporte_gasto_por_gobierno(engine)
    
    print("\n🎉 ¡Todos los reportes han sido generados exitosamente!")


if __name__ == '__main__':
    main()