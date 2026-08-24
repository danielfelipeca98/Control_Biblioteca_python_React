import pytest
from fastapi.testclient import TestClient
from main import app
import sqlite3
import os

# Base de datos de prueba
TEST_DB = "test_biblioteca.db"

@pytest.fixture
def client():
    # Crear base de datos de prueba
    conexion = sqlite3.connect(TEST_DB)
    cursor = conexion.cursor()
    
    # Crear tablas
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS autores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            biografia TEXT,
            fecha_nacimiento TEXT
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS libros (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            titulo TEXT NOT NULL,
            descripcion TEXT,
            genero TEXT,
            isbn TEXT UNIQUE NOT NULL,
            disponible BOOLEAN DEFAULT 1,
            autor_id INTEGER,
            FOREIGN KEY (autor_id) REFERENCES autores(id)
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS prestamos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            libro_id INTEGER,
            usuario_id INTEGER,
            fecha_prestamo TEXT,
            fecha_devolucion TEXT,
            devuelto BOOLEAN DEFAULT 0,
            FOREIGN KEY (libro_id) REFERENCES libros(id),
            FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
        )
    """)
    
    conexion.commit()
    conexion.close()
    
    # Usar la base de datos de prueba
    import database
    database.DB_PATH = TEST_DB
    
    yield TestClient(app)
    
    # Limpiar después de las pruebas
    os.remove(TEST_DB) if os.path.exists(TEST_DB) else None