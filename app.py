import os
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import base64
from io import BytesIO
from flask import Flask

app = Flask(__name__)

def fig_to_base64(fig):
    buf = BytesIO()
    fig.savefig(buf, format='png', bbox_inches='tight')
    buf.seek(0)
    return base64.b64encode(buf.read()).decode('utf-8')

def generar_html():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    ruta_csv = os.path.join(base_dir, 'datos.csv')

    df = pd.read_csv(ruta_csv)
    df['color'] = df['color'].fillna('NA')

    resultados_html = ""

    for columna in df.columns:
        es_numerica = pd.api.types.is_numeric_dtype(df[columna])
        serie = df[columna].dropna() if es_numerica else df[columna]

        frec_abs  = serie.value_counts().sort_index()
        frec_rel  = serie.value_counts(normalize=True).sort_index()
        frec_acum = frec_abs.cumsum()

        moda    = serie.mode()[0]
        media   = round(float(serie.mean()), 4)   if es_numerica else "N/A"
        mediana = round(float(serie.median()), 4) if es_numerica else "N/A"

        # grafica de barras
        fig_bar, ax_bar = plt.subplots(figsize=(5, 3))
        frec_abs.plot(kind='bar', ax=ax_bar, color='skyblue', edgecolor='black')
        ax_bar.set_title(f'Frecuencia Absoluta - {columna}')
        ax_bar.set_ylabel('Frecuencia')
        plt.xticks(rotation=45, ha='right', fontsize=7)
        plt.tight_layout()
        img_bar = fig_to_base64(fig_bar)
        plt.close(fig_bar)

        # grafica pastel
        fig_pie, ax_pie = plt.subplots(figsize=(5, 3))
        frec_rel.plot(kind='pie', ax=ax_pie, autopct='%1.1f%%',
                      startangle=90, cmap='Pastel1')
        ax_pie.set_ylabel('')
        ax_pie.set_title(f'Frecuencia Relativa - {columna}')
        plt.tight_layout()
        img_pie = fig_to_base64(fig_pie)
        plt.close(fig_pie)

        # poligono de frecuencias
        img_poly = ""
        if es_numerica:
            fig_poly, ax_poly = plt.subplots(figsize=(5, 3))
            ax_poly.plot(frec_abs.index.astype(str), frec_abs.values,
                         marker='o', linestyle='-', color='orange')
            ax_poly.set_title(f'Polígono de Frecuencias - {columna}')
            ax_poly.set_ylabel('Frecuencia')
            ax_poly.grid(True, linestyle='--', alpha=0.6)
            plt.xticks(rotation=45, ha='right', fontsize=7)
            plt.tight_layout()
            img_poly = fig_to_base64(fig_poly)
            plt.close(fig_poly)

        tabla_html = pd.DataFrame({
            'Valor': frec_abs.index,
            'Frecuencia Absoluta': frec_abs.values,
            'Frecuencia Relativa': frec_rel.values.round(4),
            'Frecuencia Acumulada': frec_acum.values
        }).to_html(index=False, classes='table table-striped', justify='center')

        resultados_html += f"""
        <div class="variable-section">
            <h2>Análisis de: {columna}</h2>
            <div class="stats">
                <p><strong>Media:</strong> {media}</p>
                <p><strong>Mediana:</strong> {mediana}</p>
                <p><strong>Moda:</strong> {moda}</p>
            </div>
            <div class="table-container">
                {tabla_html}
            </div>
            <div class="charts">
                <img src="data:image/png;base64,{img_bar}" alt="Gráfico de Barras">
                <img src="data:image/png;base64,{img_pie}" alt="Gráfico de Pastel">
                {f'<img src="data:image/png;base64,{img_poly}" alt="Polígono de Frecuencias">' if es_numerica else ''}
            </div>
        </div>
        <hr>
        """

    return f"""
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Dashboard Estadístico</title>
<style>
    body {{ 
        font-family: sans-serif; 
        line-height: 1.6; 
        color: #333; 
        max-width: 800px; 
        margin: auto; 
        padding: 20px; 
    }}
    h1, h2 {{ border-bottom: 1px solid #ccc; padding-bottom: 5px; }}
    
    /* Contenedores simples */
    .container, .variable-section {{ margin-bottom: 30px; }}
    
    /* Estadísticas y tablas */
    .stats {{ background: #eee; padding: 10px; margin-bottom: 20px; }}
    table {{ width: 100%; border-collapse: collapse; margin-top: 10px; }}
    th, td {{ border: 1px solid #ccc; padding: 8px; text-align: left; }}
    th {{ background: #ddd; }}

    /* Imágenes/Gráficos */
    .charts img {{ max-width: 100%; height: auto; display: block; margin: 10px 0; }}
</style>
</head>
<body>
    <div class="container">
        <h1>Reporte Estadístico de Datos</h1>
        {resultados_html}
    </div>
</body>
</html>
"""


@app.route('/')
def index():
    return generar_html()


if __name__ == '__main__':
    app.run(debug=True)