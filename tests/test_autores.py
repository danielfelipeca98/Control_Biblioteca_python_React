from conftest import client

def get_token(client):
    client.post("/register", json={
        "nombre": "Test User",
        "email": "test@email.com",
        "password": "Password123"
    })
    login = client.post("/login", json={
        "email": "test@email.com",
        "password": "Password123"
    })
    return login.json()["access_token"]

def test_crear_autor(client):
    token = get_token(client)
    headers = {"Authorization": f"Bearer {token}"}
    
    response = client.post("/autores", json={
        "nombre": "Gabriel García Márquez",
        "biografia": "Escritor colombiano",
        "fecha_nacimiento": "1927-03-06"
    }, headers=headers)
    
    assert response.status_code == 201
    assert response.json()["nombre"] == "Gabriel García Márquez"
    assert "id" in response.json()

def test_crear_autor_duplicado(client):
    token = get_token(client)
    headers = {"Authorization": f"Bearer {token}"}
    
    client.post("/autores", json={
        "nombre": "Gabriel García Márquez",
        "biografia": "Escritor colombiano",
        "fecha_nacimiento": "1927-03-06"
    }, headers=headers)
    
    response = client.post("/autores", json={
        "nombre": "Gabriel García Márquez",
        "biografia": "Escritor colombiano",
        "fecha_nacimiento": "1927-03-06"
    }, headers=headers)
    
    assert response.status_code == 400
    assert "Ya existe un autor con ese nombre" in response.text

def test_listar_autores(client):
    token = get_token(client)
    headers = {"Authorization": f"Bearer {token}"}
    
    # Crear un autor
    client.post("/autores", json={
        "nombre": "Gabriel García Márquez",
        "biografia": "Escritor colombiano",
        "fecha_nacimiento": "1927-03-06"
    }, headers=headers)
    
    response = client.get("/autores", headers=headers)
    assert response.status_code == 200
    assert len(response.json()) > 0

def test_obtener_autor(client):
    token = get_token(client)
    headers = {"Authorization": f"Bearer {token}"}
    
    # Crear autor
    crear = client.post("/autores", json={
        "nombre": "Gabriel García Márquez",
        "biografia": "Escritor colombiano",
        "fecha_nacimiento": "1927-03-06"
    }, headers=headers)
    autor_id = crear.json()["id"]
    
    # Obtener autor
    response = client.get(f"/autores/{autor_id}", headers=headers)
    assert response.status_code == 200
    assert response.json()["nombre"] == "Gabriel García Márquez"

def test_eliminar_autor(client):
    token = get_token(client)
    headers = {"Authorization": f"Bearer {token}"}
    
    # Crear autor
    crear = client.post("/autores", json={
        "nombre": "Gabriel García Márquez",
        "biografia": "Escritor colombiano",
        "fecha_nacimiento": "1927-03-06"
    }, headers=headers)
    autor_id = crear.json()["id"]
    
    # Eliminar autor
    response = client.delete(f"/autores/{autor_id}", headers=headers)
    assert response.status_code == 200
    assert "eliminado" in response.text