from conftest import client

def test_register_exitoso(client):
    response = client.post("/register", json={
        "nombre": "Ana Pérez",
        "email": "ana@email.com",
        "password": "Password123"
    })
    assert response.status_code == 201
    assert response.json()["email"] == "ana@email.com"
    assert "id" in response.json()

def test_register_email_duplicado(client):
    # Registrar primero
    client.post("/register", json={
        "nombre": "Ana Pérez",
        "email": "ana@email.com",
        "password": "Password123"
    })
    
    # Intentar registrar con mismo email
    response = client.post("/register", json={
        "nombre": "Ana Pérez",
        "email": "ana@email.com",
        "password": "Password123"
    })
    assert response.status_code == 400
    assert "Email ya registrado" in response.text

def test_login_exitoso(client):
    # Registrar
    client.post("/register", json={
        "nombre": "Ana Pérez",
        "email": "ana@email.com",
        "password": "Password123"
    })
    
    # Login
    response = client.post("/login", json={
        "email": "ana@email.com",
        "password": "Password123"
    })
    assert response.status_code == 200
    assert "access_token" in response.json()

def test_login_incorrecto(client):
    # Registrar
    client.post("/register", json={
        "nombre": "Ana Pérez",
        "email": "ana@email.com",
        "password": "Password123"
    })
    
    # Login con contraseña incorrecta
    response = client.post("/login", json={
        "email": "ana@email.com",
        "password": "WrongPassword"
    })
    assert response.status_code == 401
    assert "Contraseña incorrecta" in response.text

def test_perfil_autenticado(client):
    # Registrar
    client.post("/register", json={
        "nombre": "Ana Pérez",
        "email": "ana@email.com",
        "password": "Password123"
    })
    
    # Login
    login = client.post("/login", json={
        "email": "ana@email.com",
        "password": "Password123"
    })
    token = login.json()["access_token"]
    
    # Obtener perfil
    response = client.get("/perfil", headers={
        "Authorization": f"Bearer {token}"
    })
    assert response.status_code == 200
    assert response.json()["email"] == "ana@email.com"