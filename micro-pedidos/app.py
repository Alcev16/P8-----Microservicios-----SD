import os
from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy # Importamos la herramienta de BD
import requests
import uuid

app = Flask(__name__)

# --- CONFIGURACIÓN DE BASE DE DATOS ---
# Leemos la URL que pusimos en el docker-compose
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'postgresql://usuario_clase:password_secreto@db:5432/tienda_db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Inicializamos la conexión
db = SQLAlchemy(app)

# URL del otro microservicio
PRODUCTOS_SERVICE_URL = 'http://servicio-productos:5001/productos'

# --- MODELO (TABLA) ---
# En lugar de una lista, definimos cómo se ve la tabla en la BD
class Pedido(db.Model):
    id = db.Column(db.String(36), primary_key=True)
    producto_id = db.Column(db.String(10), nullable=False)
    cantidad = db.Column(db.Integer, nullable=False)
    estado = db.Column(db.String(20), default="PENDIENTE")
    total = db.Column(db.Float, nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "producto_id": self.producto_id,
            "cantidad": self.cantidad,
            "estado": self.estado,
            "total": self.total
        }

# -----------------------------------------------------
# ENDPOINT: CREAR PEDIDO
# -----------------------------------------------------
@app.route('/pedidos', methods=['POST'])
def crear_pedido():
    datos_pedido = request.get_json()
    producto_id = datos_pedido.get('producto_id')
    cantidad = datos_pedido.get('cantidad')

    if not producto_id or not cantidad or cantidad <= 0:
        return jsonify({"mensaje": "Datos inválidos"}), 400

    # 1. Verificar Stock con el otro microservicio
    try:
        respuesta_productos = requests.get(f"{PRODUCTOS_SERVICE_URL}/{producto_id}")
        
        if respuesta_productos.status_code != 200:
            return jsonify({"mensaje": "Error o producto no encontrado"}), respuesta_productos.status_code
        
        datos_producto = respuesta_productos.json()
        if datos_producto.get('stock', 0) < cantidad:
            return jsonify({"mensaje": "Stock insuficiente"}), 409

        # 2. Guardar en Base de Datos (YA NO ES UNA LISTA)
        nuevo_pedido = Pedido(
            id=str(uuid.uuid4()),
            producto_id=producto_id,
            cantidad=cantidad,
            total=datos_producto['precio'] * cantidad
        )
        
        db.session.add(nuevo_pedido) # Agregamos a la sesión
        db.session.commit()          # Guardamos los cambios permanentemente

        return jsonify(nuevo_pedido.to_dict()), 201

    except Exception as e:
        return jsonify({"mensaje": f"Error: {str(e)}"}), 500

# -----------------------------------------------------
# ENDPOINT: VER TODOS LOS PEDIDOS 
# -----------------------------------------------------
@app.route('/pedidos', methods=['GET'])
def obtener_pedidos():
    lista_pedidos = Pedido.query.all() # Select * from pedidos
    return jsonify([p.to_dict() for p in lista_pedidos])

if __name__ == '__main__':
    # Esto crea las tablas automáticamente si no existen al arrancar
    with app.app_context():
        db.create_all()
        
    app.run(host='0.0.0.0', port=5002, debug=True)