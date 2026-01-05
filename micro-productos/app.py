# app.py

from flask import Flask, jsonify, request

app = Flask(__name__)

# Simulación de la base de datos (datos en memoria)
productos = [
    {"id": 1, "nombre": "Laptop de Desarrollo", "precio": 1200.00, "stock": 10},
    {"id": 2, "nombre": "Teclado Mecánico", "precio": 95.50, "stock": 50},
    {"id": 3, "nombre": "Monitor Ultra-Ancho", "precio": 450.00, "stock": 5}
]

# -----------------------------------------------------
# ENDPOINTS (Rutas)
# -----------------------------------------------------

@app.route('/productos', methods=['GET'])
def obtener_todos_productos():
    """
    Ruta para obtener la lista completa de productos.
    Método: GET /productos
    """
    print("Solicitud recibida para obtener todos los productos.")
    # Usamos jsonify para convertir la lista de Python en una respuesta JSON
    return jsonify(productos)

@app.route('/productos/<int:producto_id>', methods=['GET'])
def obtener_producto_por_id(producto_id):
    """
    Ruta para obtener un producto específico por su ID.
    Método: GET /productos/ID
    """
    print(f"Solicitud recibida para obtener el producto con ID: {producto_id}")
    
    # Busca el producto en la 'base de datos'
    producto_encontrado = next((p for p in productos if p['id'] == producto_id), None)
    
    if producto_encontrado:
        # Devuelve el producto encontrado con un código de estado 200 (OK)
        return jsonify(producto_encontrado), 200
    else:
        # Devuelve un mensaje de error con código 404 (No Encontrado)
        return jsonify({"mensaje": f"Producto con ID {producto_id} no encontrado."}), 404

# -----------------------------------------------------
# INICIO DE LA APLICACIÓN
# -----------------------------------------------------

if __name__ == '__main__':
    # Ejecuta el servidor Flask en el puerto 5001, distinto del predeterminado 5000 
    # para evitar conflictos si lanzamos otros microservicios después.
    app.run(host='0.0.0.0', port=5001, debug=True)