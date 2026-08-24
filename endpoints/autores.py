from fastapi import APIRouter, HTTPException,Depends,Query,status
from typing import Optional,List
from models.modelsAutor import AutorCreate, AutorUpdate, AutorResponse
from database import get_db
from auth import crearToken, get_current_user

router = APIRouter()

@router.post("/autores",response_model=AutorResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Crear un nuevo autor",
    description="Crea un nuevo autor en la biblioteca.",
    tags=["Autores"],
    responses={
        201: {"description": "Autor creado exitosamente"},
        400: {"description": "Ya existe un autor con ese nombre"},
        401: {"description": "No autenticado"}
    })
def crear_autor(autor:AutorCreate, usuario: dict = Depends(get_current_user)):
    conexion,cursor = get_db()

    cursor.execute("SELECT id FROM autores WHERE nombre= ?", (autor.nombre,))
    if cursor.fetchone():
        raise HTTPException(status_code=400, detail="Ya existe un autor con ese nombre")

    cursor.execute("""
        INSERT INTO autores (nombre, biografia, fecha_nacimiento)
        VALUES (?, ?, ?)
    """, (autor.nombre, autor.biografia, autor.fecha_nacimiento))

    conexion.commit()
    nuevo_id = cursor.lastrowid

    return {
        "id": nuevo_id,
        "nombre": autor.nombre,
        "biografia": autor.biografia,
        "fecha_nacimiento": autor.fecha_nacimiento
    }

@router.get("/autores",response_model=List[AutorResponse],
    status_code=status.HTTP_200_OK,
    summary="mostrar autores",
    description="Mostrar autores en la biblioteca.",
    tags=["Autores"],
    responses={
        200: {"description": "Autores mostrados exitosamente"},
        400: {"description": "Autores no encontrados"},
        401: {"description": "No autenticado"}
    })
def listar_autores(usuario:dict = Depends(get_current_user)):
    conexion,cursor = get_db()
    cursor.execute("SELECT id,nombre,biografia,fecha_nacimiento FROM autores")
    filas = cursor.fetchall()

    return [
        {
            "id": f[0],
            "nombre": f[1],
            "biografia": f[2],
            "fecha_nacimiento": f[3]
        }
        for f in filas
    ]

@router.get("/autores/{autor_id}",
            response_model=AutorResponse,
                summary="Obtener un autor por ID",
                description="Obtiene los detalles de un autor específica.",
                tags=["Autores"],
                responses={
                    200: {"description": "autor obtenido exitosamente"},
                    401: {"description": "Token inválido o no proporcionado"},
                    404: {"description": "Autor no encontrado"}
                })
def mostrar_autor(autor_id:int,usuario:dict =Depends(get_current_user)):
    conexion,cursor = get_db()
    cursor.execute("""SELECT id, nombre,biografia, fecha_nacimiento FROM autores WHERE id = ? """,(autor_id,))
    fila  = cursor.fetchone()

    if not fila:
        raise HTTPException(status_code=404, detail="Autor no encontrado")
    return {
            "id": fila[0],
            "nombre": fila[1],
            "biografia": fila[2],
            "fecha_nacimiento": fila[3]
        }

@router.put("/autores/{autor_id}",
            response_model=AutorResponse,
                summary="Actualizar autores",
                description="Actualiza los campos de un autor existente.",
                tags=["Autores"],
                responses={
                    200: {"description": "Autor actualizado exitosamente"},
                    401: {"description": "No autenticado"},
                    404: {"description": "Autor no encontrado"}
                })
def actualizar_autor(autor_id: int, autor: AutorUpdate, usuario: dict = Depends(get_current_user)):
    conexion, cursor = get_db()

    # Verificar que el autor existe
    cursor.execute("SELECT id FROM autores WHERE id = ?", (autor_id,))
    if not cursor.fetchone():
        raise HTTPException(status_code=404, detail="Autor no encontrado")

    updates = []
    values = []

    if autor.nombre is not None:
        updates.append("nombre = ?")
        values.append(autor.nombre)
    if autor.biografia is not None:
        updates.append("biografia = ?")
        values.append(autor.biografia)
    if autor.fecha_nacimiento is not None:
        updates.append("fecha_nacimiento = ?")
        values.append(autor.fecha_nacimiento)

    if updates:
        values.append(autor_id)
        query = f"UPDATE autores SET {', '.join(updates)} WHERE id = ?"
        cursor.execute(query, values)
        conexion.commit()

    # Obtener el autor actualizado
    cursor.execute("SELECT id, nombre, biografia, fecha_nacimiento FROM autores WHERE id = ?", (autor_id,))
    fila = cursor.fetchone()

    return {
        "id": fila[0],
        "nombre": fila[1],
        "biografia": fila[2],
        "fecha_nacimiento": fila[3]
    }


@router.delete(
    "/autores/{autor_id}",
    summary="Eliminar un autor",
    description="Elimina un autor de la biblioteca.",
    tags=["Autores"],
    responses={
        200: {"description": "Autor eliminado exitosamente"},
        401: {"description": "No autenticado"},
        404: {"description": "Autor no encontrado"}
    }
)
def eliminar_autor(autor_id: int, usuario: dict = Depends(get_current_user)):
    conexion, cursor = get_db()

    cursor.execute("SELECT nombre FROM autores WHERE id = ?", (autor_id,))
    fila = cursor.fetchone()

    if not fila:
        raise HTTPException(status_code=404, detail="Autor no encontrado")

    nombre = fila[0]

    cursor.execute("DELETE FROM autores WHERE id = ?", (autor_id,))
    conexion.commit()

    return {"mensaje": f"Autor '{nombre}' eliminado"}