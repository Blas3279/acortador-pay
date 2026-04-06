import sqlite3
import string
import random
from flask import Flask, request, render_template_string

app = Flask(__name__)

# Base de datos: Crea la tabla si no existe
def init_db():
    with sqlite3.connect('database.db') as conn:
        conn.execute('CREATE TABLE IF NOT EXISTS urls (id TEXT PRIMARY KEY, long_url TEXT)')

# Generador de ID corto
def generar_id():
    return ''.join(random.choices(string.ascii_letters + string.digits, k=5))

@app.route('/', methods=['GET', 'POST'])
def home():
    if request.method == 'POST':
        url_larga = request.form.get('url')
        if not url_larga: return "Falta URL", 400
        
        short_id = generar_id()
        with sqlite3.connect('database.db') as conn:
            conn.execute('INSERT INTO urls (id, long_url) VALUES (?, ?)', (short_id, url_larga))
        
        link_final = f"{request.host_url}{short_id}"
        return f'<h1>Tu link limpio:</h1><input type="text" value="{link_final}" readonly style="width:300px;"><br><a href="/">Crear otro</a>'

    return '''
        <h2>Generador de Links Limpios</h2>
        <form method="post">
            <input type="text" name="url" placeholder="Pega el link de Avisos Pay aquí" required style="width:300px;">
            <button type="submit">Generar</button>
        </form>
    '''

@app.route('/<short_id>')
def redirect_to(short_id):
    with sqlite3.connect('database.db') as conn:
        res = conn.execute('SELECT long_url FROM urls WHERE id = ?', (short_id,)).fetchone()
    
    if res:
        url_destino = res[0]
        return f'''
        <html>
            <head><meta http-equiv="refresh" content="0;url={url_destino}"></head>
            <body>
                <p>Redireccionando...</p>
                <script>window.location.href = "{url_destino}";</script>
            </body>
        </html>
        '''
    return "Enlace no encontrado", 404

if __name__ == '__main__':
    init_db()
    app.run(debug=True)