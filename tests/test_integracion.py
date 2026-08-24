from conftest import client

def test_flujo_completo(client):
    # 1. Registrar usuario
    register = client.post("/register", json={
        "nombre": "Ana Pérez",
        "email": "ana@email.com",
        "password": "Password123"
    })
    assert register.status_code == 201
    
    # 2. Login
    login = client.post("/login", json={
        "email": "ana@email.com",
        "password": "Password123"
    })
    assert login.status_code == 200
    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    
    # 3. Crear autor
    autor = client.post("/autores", json={
        "nombre": "Gabriel García Márquez",
        "biografia": "Escritor colombiano",
        "fecha_nacimiento": "1927-03-06"
    }, headers=headers)
    assert autor.status_code == 201
    autor_id = autor.json()["id"]
    
    # 4. Crear libro
    libro = client.post("/libros", json={
        "titulo": "Cien años de soledad",
        "descripcion": "Novela de realismo mágico",
        "genero": "Novela",
        "isbn": "978-84-376-0494-7",
        "disponible": True,
        "autor_id": autor_id
    }, headers=headers)
    assert libro.status_code == 201
    libro_id = libro.json()["id"]
    
    # 5. Crear préstamo
    prestamo = client.post("/prestamos", json={
        "libro_id": libro_id,
        "usuario_id": 1,
        "fecha_devolucion": "2025-12-31"
    }, headers=headers)
    assert prestamo.status_code == 201
    prestamo_id = prestamo.json()["id"]
    
    # 6. Devolver libro
    devolver = client.put(f"/prestamos/{prestamo_id}/devolver", headers=headers)
    assert devolver.status_code == 200
    assert devolver.json()["devuelto"] == True
    
    # 7. Verificar que el libro está disponible
    libro_response = client.get(f"/libros/{libro_id}", headers=headers)
    assert libro_response.status_code == 200
    assert libro_response.json()["disponible"] == True