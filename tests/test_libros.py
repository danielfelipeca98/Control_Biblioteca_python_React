from conftest import client

def get_token_and_autor_id(client):
    # Registrar y login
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
    
    return token, headers, autor_id

def test_crear_libro(client):
    token, headers, autor_id = get_token_and_autor_id(client)
    
    response = client.post("/libros", json={
        "titulo": "Cien años de soledad",
        "descripcion": "Novela de realismo mágico",
        "genero": "Novela",
        "isbn": "978-84-376-0494-7",
        "disponible": True,
        "autor_id": autor_id
    }, headers=headers)
    
    assert response.status_code == 201
    assert response.json()["titulo"] == "Cien años de soledad"
    assert "id" in response.json()

def test_crear_libro_isbn_duplicado(client):
    token, headers, autor_id = get_token_and_autor_id(client)
    
    # Primer libro
    client.post("/libros", json={
        "titulo": "Cien años de soledad",
        "descripcion": "Novela de realismo mágico",
        "genero": "Novela",
        "isbn": "978-84-376-0494-7",
        "disponible": True,
        "autor_id": autor_id
    }, headers=headers)
    
    # Segundo libro con mismo ISBN
    response = client.post("/libros", json={
        "titulo": "El amor en los tiempos del cólera",
        "descripcion": "Novela de amor",
        "genero": "Novela",
        "isbn": "978-84-376-0494-7",
        "disponible": True,
        "autor_id": autor_id
    }, headers=headers)
    
    assert response.status_code == 400
    assert "Ya existe un libro con ese ISBN" in response.text

def test_listar_libros(client):
    token, headers, autor_id = get_token_and_autor_id(client)
    
    # Crear libro
    client.post("/libros", json={
        "titulo": "Cien años de soledad",
        "descripcion": "Novela de realismo mágico",
        "genero": "Novela",
        "isbn": "978-84-376-0494-7",
        "disponible": True,
        "autor_id": autor_id
    }, headers=headers)
    
    response = client.get("/libros", headers=headers)
    assert response.status_code == 200
    assert len(response.json()) > 0

def test_filtrar_libros_por_genero(client):
    token, headers, autor_id = get_token_and_autor_id(client)
    
    # Crear libro
    client.post("/libros", json={
        "titulo": "Cien años de soledad",
        "descripcion": "Novela de realismo mágico",
        "genero": "Novela",
        "isbn": "978-84-376-0494-7",
        "disponible": True,
        "autor_id": autor_id
    }, headers=headers)
    
    response = client.get("/libros?genero=Novela", headers=headers)
    assert response.status_code == 200
    assert len(response.json()) > 0