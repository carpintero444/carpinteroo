from flask import Flask, render_template, request, session, redirect, url_for
import sqlite3

app = Flask(__name__)
app.secret_key = '018000_clave_maestra'

def conectar_db():
    conexion = sqlite3.connect('ceroochomil.db')
    conexion.row_factory = sqlite3.Row
    return conexion

@app.context_processor
def inject_cart_count():
    if 'carrito' not in session: session['carrito'] = []
    count = sum(item['cantidad'] for item in session.get('carrito', []))
    return dict(cart_count=count)

@app.route('/')
def index():
    db = conectar_db()
    productos = db.execute('SELECT * FROM PRODUCTOS WHERE stock > 0').fetchall()
    db.close()
    return render_template('index.html', lista=productos)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        correo = request.form.get('correo')
        password = request.form.get('password')
        if correo == 'admin@081000.com' and password == '081000_':
            session.update({'usuario': 'ADMIN', 'es_admin': True})
            return redirect(url_for('admin_panel'))
        db = conectar_db()
        user = db.execute('SELECT * FROM USUARIO WHERE correo = ? AND password = ?', (correo, password)).fetchone()
        db.close()
        if user:
            session.update({'usuario': user['nombre_completo'], 'es_admin': False})
            return redirect(url_for('index'))
    return render_template('login.html')

@app.route('/admin')
def admin_panel():
    if not session.get('es_admin'): return redirect(url_for('index'))
    db = conectar_db()
    pedidos = db.execute('SELECT * FROM PEDIDOS ORDER BY id DESC').fetchall()
    productos = db.execute('SELECT * FROM PRODUCTOS').fetchall()
    ganancias = sum(int(str(p['precio']).replace('.', '').replace(',', '')) * p['cantidad'] for p in pedidos)
    db.close()
    return render_template('admin.html', pedidos=pedidos, productos=productos, ganancias=ganancias)

@app.route('/admin/agregar', methods=['POST'])
def admin_agregar():
    nombre = request.form['nombre'].upper().strip()
    precio = request.form['precio']
    img = request.form['img']
    stock = int(request.form['stock'])
    db = conectar_db()
    existe = db.execute('SELECT id FROM PRODUCTOS WHERE nombre = ?', (nombre,)).fetchone()
    if existe:
        db.execute('UPDATE PRODUCTOS SET stock = stock + ?, precio = ?, img = ? WHERE id = ?', (stock, precio, img, existe['id']))
    else:
        db.execute('INSERT INTO PRODUCTOS (nombre, precio, img, stock) VALUES (?, ?, ?, ?)', (nombre, precio, img, stock))
    db.commit()
    db.close()
    return redirect(url_for('admin_panel'))

@app.route('/admin/eliminar/<int:id>')
def admin_eliminar(id):
    db = conectar_db()
    db.execute('DELETE FROM PRODUCTOS WHERE id = ?', (id,))
    db.commit()
    db.close()
    return redirect(url_for('admin_panel'))

@app.route('/salir')
def salir():
    session.clear()
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)