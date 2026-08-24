from fastapi import FastAPI, HTTPException, Depends, Query, status
from typing import Optional, List
from database import get_db
from passlib.context import CryptContext
from auth import crearToken, get_current_user
from models.modelsUsuario import UsuarioResponse,UsuarioRegister,TokenResponse,UsuarioLogin,PerfilUsuario,UsuarioUpdate
from endpoints.autores import router as autores_router
from endpoints.libros import router as libros_router
from endpoints.prestamos import router as prestamos_router

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

app = FastAPI()

app.include_router(autores_router)
app.include_router(libros_router)
app.include_router(prestamos_router)

@app.post(
    "/register",
    response_model=UsuarioResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Registrar nuevo usuario",
    description="Crea una nueva cuenta de usuario con nombre, email y contraseña.",
    tags=["Autenticación"],
    responses={
        201: {"description": "Usuario registrado exitosamente"},
        400: {"description": "Email ya registrado o datos inválidos"},
        422: {"description": "Error de validación de datos"}
    }
)
def register_usuario(usuario: UsuarioRegister):
    conexion, cursor = get_db()

    cursor.execute("SELECT id FROM usuarios WHERE email = ?", (usuario.email,))
    if cursor.fetchone():
        raise HTTPException(status_code=400, detail="Email ya registrado")
    
    password_hash = pwd_context.hash(usuario.password)

    cursor.execute("""
        INSERT INTO usuarios (nombre, email, password_hash)
        VALUES (?, ?, ?)
    """, (usuario.nombre, usuario.email, password_hash))
    
    conexion.commit()
    nuevo_id = cursor.lastrowid
        
    return {
        "id": nuevo_id,
        "nombre": usuario.nombre,
        "email": usuario.email
    }

@app.post(
    "/login",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK,
    summary="Iniciar sesión",
    description="Autentica a un usuario y devuelve un token JWT.",
    tags=["Autenticación"],
    responses={
        200: {"description": "Login exitoso, devuelve token JWT"},
        400: {"description": "Usuario no encontrado"},
        401: {"description": "Contraseña incorrecta"}
    }
)
def login_usuarios(usuario: UsuarioLogin):
    conexion,cursor = get_db()

    cursor.execute("SELECT id, nombre, password_hash FROM usuarios WHERE email = ?", (usuario.email,))
    usuario_db = cursor.fetchone()
    
    if not usuario_db:
        raise HTTPException(status_code=400, detail="Usuario no encontrado")

    usuario_id = usuario_db[0]
    nombre = usuario_db[1]
    hash_guardado = usuario_db[2]

    if not pwd_context.verify(usuario.password, hash_guardado):
        raise HTTPException(status_code=401, detail="Contraseña incorrecta")

    token = crearToken({"sub": str(usuario_id), "nombre": nombre})

    return {"access_token": token, "token_type": "bearer"}

@app.get("/perfil",response_model=PerfilUsuario,
    summary="Mostrar perfil usuario",
    description="Obtiene todas los perfiles de usuarios autenticados.",
    tags=["Usuarios"]
    )
def obtener_perfil(usuario:dict= Depends(get_current_user)):
    conexio,cursor = get_db()
    cursor.execute("SELECT nombre,email FROM usuarios WHERE id = ?",(usuario["id"],))
    fila =cursor.fetchone()

    if not fila:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    
    return {
        "nombre": fila[0],
        "email": fila[1]
    }

@app.put("/perfil",response_model=UsuarioResponse,
         summary="Actualizar perfil usuario",
             description="actualizar perfil de usuario autenticado.",
             tags=["Usuarios"]
         )
def Actualizar_perfil(usuario_data:UsuarioUpdate,usuario:dict = Depends(get_current_user)):
    conexion,cursor = get_db()

    cursor.execute("SELECT id FROM usuarios WHERE id = ?", (usuario["id"],))
    if not cursor.fetchone():
        raise HTTPException(status_code=404, detail="Usuario no encontrado")

    updates = []
    values = []

    if usuario_data.nombre is not None:
        updates.append("nombre = ?")
        values.append(usuario_data.nombre)
    
    if usuario_data.email is not None:
        cursor.execute("SELECT id FROM usuarios WHERE email = ? AND id != ?", (usuario_data.email, usuario["id"]))
        if cursor.fetchone():
            raise HTTPException(status_code=400, detail="Email ya registrado")
        updates.append("email = ?")
        values.append(usuario_data.email)
    
    if usuario_data.password is not None:
        password_hash = pwd_context.hash(usuario_data.password)
        updates.append("password_hash = ?")
        values.append(password_hash)

    if updates:
        values.append(usuario["id"])
        query = f"UPDATE usuarios SET {', '.join(updates)} WHERE id = ?"
        cursor.execute(query, values)
        conexion.commit()

    cursor.execute("SELECT id, nombre, email FROM usuarios WHERE id = ?", (usuario["id"],))
    fila = cursor.fetchone()

    return {
        "id": fila[0],
        "nombre": fila[1],
        "email": fila[2]
    }
