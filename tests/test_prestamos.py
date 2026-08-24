from conftest import client

def get_token_autor_libro(client):
    # Registrar usuario
    client.post("/register", json={
        "nombre": "Test User",
        "email": "test@email.com",
        "password": "Password123"
    })
    login = client.post("/login", json={
        "email": "test@email.com",
        "password": "Password123"
    })
    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    
    # Crear autor
    autor = client.post("/autores", json={
        "nombre": "Gabriel García Márquez",
        "biografia": "Escritor colombiano",
        "fecha_nacimiento": "1927-03-06"
    }, headers=headers)
    autor_id = autor.json()["id"]
    
    # Crear libro
    libro = client.post("/libros", json={
        "titulo": "Cien años de soledad",
        "descripcion": "Novela de realismo mágico",
        "genero": "Novela",
        "isbn": "978-84-376-0494-7",
        "disponible": True,
        "autor_id": autor_id
    }, headers=headers)
    libro_id = libro.json()["id"]
    
    return token, headers, libro_id

def test_crear_prestamo(client):
    token, headers, libro_id = get_token_autor_libro(client)
    
    response = client.post("/prestamos", json={
        "libro_id": libro_id,
        "usuario_id": 1,
        "fecha_devolucion": "2025-12-31"
    }, headers=headers)
    
    assert response.status_code == 201
    assert response.json()["libro_id"] == libro_id
    assert response.json()["devuelto"] == False

def test_crear_prestamo_libro_no_disponible(client):
    token, headers, libro_id = get_token_autor_libro(client)
    
    # Primero prestar el libro
    client.post("/prestamos", json={
        "libro_id": libro_id,
        "usuario_id": 1,
        "fecha_devolucion": "2025-12-31"
    }, headers=headers)
    
    # Intentar prestar el mismo libro
    response = client.post("/prestamos", json={
        "libro_id": libro_id,
        "usuario_id": 1,
        "fecha_devolucion": "2025-12-31"
    }, headers=headers)
    
    assert response.status_code == 400
    assert "no está disponible" in response.text

def test_devolver_libro(client):
    token, headers, libro_id = get_token_autor_libro(client)
    
    # Crear préstamo
    prestamo = client.post("/prestamos", json={
        "libro_id": libro_id,
        "usuario_id": 1,
        "fecha_devolucion": "2025-12-31"
    }, headers=headers)
    prestamo_id = prestamo.json()["id"]
    
    # Devolver libro
    response = client.put(f"/prestamos/{prestamo_id}/devolver", headers=headers)
    assert response.status_code == 200
    assert response.json()["devuelto"] == True

def test_listar_prestamos(client):
    token, headers, libro_id = get_token_autor_libro(client)
    
    # Crear préstamo
    client.post("/prestamos", json={
        "libro_id": libro_id,
        "usuario_id": 1,
        "fecha_devolucion": "2025-12-31"
    }, headers=headers)
    
    response = client.get("/prestamos", headers=headers)
    assert response.status_code == 200
    assert len(response.json()) > 0