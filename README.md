#  Biblioteca Digital API

API REST para gestionar libros, autores y préstamos con autenticación JWT.

##  Características

-  Autenticación JWT
-  CRUD de autores
-  CRUD de libros
-  Gestión de préstamos
-  Documentación Swagger automática

## Estructura

```text
proyectoBiblioteca/
├── endpoints/
│   └── autores.py
├── models/
│   └── modelsUsuario.py
├── auth.py
├── database.py
├── main.py
└── ...
```

##  Endpoints

### Autenticación
- `POST /register` - Registrar usuario
- `POST /login` - Login (devuelve JWT)
- `GET /perfil` - Obtener perfil
- `PUT /perfil` - Actualizar perfil

### Autores
- `POST /autores` - Crear autor
- `GET /autores` - Listar autores
- `GET /autores/{id}` - Obtener autor
- `PUT /autores/{id}` - Actualizar autor
- `DELETE /autores/{id}` - Eliminar autor

### Libros
- `POST /libros` - Crear libro
- `GET /libros` - Listar libros
- `GET /libros/{id}` - Obtener libro
- `PUT /libros/{id}` - Actualizar libro
- `DELETE /libros/{id}` - Eliminar libro

### Préstamos
- `POST /prestamos` - Crear préstamo
- `GET /prestamos` - Listar préstamos
- `GET /prestamos/{id}` - Obtener préstamo
- `PUT /prestamos/{id}/devolver` - Devolver libro
- `DELETE /prestamos/{id}` - Eliminar préstamo

##  Cómo ejecutar

```bash
# 1. Instalar dependencias
pip install -r requirements.txt

# 2. Ejecutar
uvicorn main:app --reload