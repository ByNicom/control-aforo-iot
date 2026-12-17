from flask import Flask, request, render_template_string
from datetime import datetime
import sqlite3
import pandas as pd

app = Flask(__name__)
DB_FILE = "tienda_inteligente.db"
DIAS = ['Lunes', 'Martes', 'Miercoles', 'Jueves', 'Viernes', 'Sabado', 'Domingo']

def init_db():
    with sqlite3.connect(DB_FILE) as conn:
        conn.execute('''CREATE TABLE IF NOT EXISTS registros (
            id INTEGER PRIMARY KEY AUTOINCREMENT, fecha_hora TEXT, dia_semana TEXT,
            tipo_movimiento TEXT, aforo INTEGER)''')

init_db()

HTML_LAYOUT = """
<!DOCTYPE html>
<html lang="es">
<head>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <style>
        body { background-color: #121212; color: #ffffff; font-family: 'Segoe UI', sans-serif; }
        .card { background-color: #1e1e1e; border: none; box-shadow: 0 4px 15px rgba(0,0,0,0.3); }
        .card h5 { color: #aaaaaa; font-size: 0.9rem; text-transform: uppercase; letter-spacing: 1px; }
        .card h2 { color: #ffffff !important; font-weight: bold; }
        .text-primary { color: #00d4ff !important; }
        .badge-AFORO { background-color: #0d6efd; color: white; }
        table { color: #ffffff !important; }
        th { color: #00d4ff !important; }
    </style>
</head>
<body class="container py-5">
    <h2 class="mb-4 text-center text-primary">Centro de Control Inteligente</h2>
    <div class="row g-4 mb-5">
        <div class="col-md-4"><div class="card p-4"><h5>Promedio Aforo</h5><h2 class="text-primary">{{ prom_semana }}</h2></div></div>
        <div class="col-md-8"><div class="card p-4"><h5>Aforo por Hora (Picos)</h5>
            <div class="d-flex gap-2 flex-wrap">{% for h, v in picos_hora.items() %}<span class="badge bg-secondary">{{h}}:00 ({{v}})</span>{% endfor %}</div>
        </div></div>
    </div>
    <div class="card p-4">
        <table class="table table-dark table-hover">
            <thead><tr><th>Hora</th><th>Día</th><th>Acción</th><th>Aforo</th><th>Tiempo (seg)</th></tr></thead>
            <tbody>
                {% for f in ultimos %}
                <tr>
                    <td>{{ f.fecha_hora.strftime('%H:%M:%S') }}</td>
                    <td>{{ f.dia_semana }}</td>
                    <td><span class="badge badge-AFORO">{{ f.tipo_movimiento }}</span></td>
                    <td>{{ f.aforo }}</td>
                    <td>{{ f.tiempo_desde_anterior }}s</td>
                </tr>
                {% endfor %}
            </tbody>
        </table>
    </div>
</body>
</html>
"""

@app.route('/update')
def update():
    aforo = request.args.get('aforo', type=int)
    if aforo is None: return "Falta aforo", 400

    ahora = datetime.now()
    with sqlite3.connect(DB_FILE) as conn:
        conn.execute("INSERT INTO registros (fecha_hora, dia_semana, tipo_movimiento, aforo) VALUES (?, ?, ?, ?)",
                     (ahora.isoformat(), DIAS[ahora.weekday()], 'AFORO', aforo))
    
    print(f"\n🚀 DATO RECIBIDO: {aforo} personas.")
    return "OK", 200

@app.route('/')
def dashboard():
    prom_semana, picos_hora, ultimos = 0, {}, []
    try:
        with sqlite3.connect(DB_FILE) as conn:
            df = pd.read_sql_query("SELECT * FROM registros ORDER BY id DESC", conn)
        
        if not df.empty:
            df['fecha_hora'] = pd.to_datetime(df['fecha_hora'])
            df['tiempo_desde_anterior'] = df['fecha_hora'].diff(-1).dt.total_seconds().fillna(0).astype(int)
            
            prom_semana = round(df['aforo'].mean(), 1)
            # Picos por hora
            picos_hora = df.groupby(df['fecha_hora'].dt.hour)['aforo'].max().to_dict()
            ultimos = df.head(15).to_dict('records')
    except Exception as e:
        print(f"Error: {e}")

    return render_template_string(HTML_LAYOUT, prom_semana=prom_semana, picos_hora=picos_hora, ultimos=ultimos)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)