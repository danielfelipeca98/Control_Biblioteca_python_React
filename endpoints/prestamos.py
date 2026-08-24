from fastapi import APIRouter, HTTPException, Depends, status
from typing import List
from models.modelsPrestamo import PrestamoCreate, PrestamoUpdate, PrestamoResponse
from database import get_db
from auth import get_current_user
from datetime import datetime

router = APIRouter()


@router.post(
    "/prestamos",
    response_model=PrestamoResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Crear un nuevo préstamo",
    description="Crea un nuevo préstamo de un libro a un usuario.",
    tags=["Préstamos"],
    responses={
        201: {"description": "Préstamo creado exitosamente"},
        400: {"description": "El libro no está disponible"},
        401: {"description": "No autenticado"},
        404: {"description": "Libro o usuario no encontrado"}
    }
)
def crear_prestamo(prestamo: PrestamoCreate, usuario: dict = Depends(get_current_user)):
    conexion, cursor = get_db()

    cursor.execute("SELECT id, disponible FROM libros WHERE id = ?", (prestamo.libro_id,))
    libro = cursor.fetchone()
    if not libro:
        raise HTTPException(status_code=404, detail="Libro no encontrado")
    
    if not libro[1]:  
        raise HTTPException(status_code=400, detail="El libro no está disponible")

    cursor.execute("SELECT id FROM usuarios WHERE id = ?", (prestamo.usuario_id,))
    if not cursor.fetchone():
        raise HTTPException(status_code=404, detail="Usuario no encontrado")

    cursor.execute("""
        INSERT INTO prestamos (libro_id, usuario_id, fecha_prestamo, fecha_devolucion, devuelto)
        VALUES (?, ?, ?, ?, ?)
    """, (
        prestamo.libro_id,
        prestamo.usuario_id,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        prestamo.fecha_devolucion,
        False
    ))

    cursor.execute("UPDATE libros SET disponible = ? WHERE id = ?", (False, prestamo.libro_id))

    conexion.commit()
    nuevo_id = cursor.lastrowid

    return {
        "id": nuevo_id,
        "libro_id": prestamo.libro_id,
        "usuario_id": prestamo.usuario_id,
        "fecha_prestamo": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "fecha_devolucion": prestamo.fecha_devolucion,
        "devuelto": False
    }


@router.get(
    "/prestamos",
    response_model=List[PrestamoResponse],
    status_code=status.HTTP_200_OK,
    summary="Listar todos los préstamos",
    description="Obtiene la lista completa de préstamos.",
    tags=["Préstamos"],
    responses={
        200: {"description": "Lista de préstamos obtenida exitosamente"},
        401: {"description": "No autenticado"}
    }
)
def listar_prestamos(usuario: dict = Depends(get_current_user)):
    conexion, cursor = get_db()

    cursor.execute("""
        SELECT id, libro_id, usuario_id, fecha_prestamo, fecha_devolucion, devuelto
        FROM prestamos
    """)
    filas = cursor.fetchall()

    return [
        {
            "id": f[0],
            "libro_id": f[1],
            "usuario_id": f[2],
            "fecha_prestamo": f[3],
            "fecha_devolucion": f[4],
            "devuelto": f[5]
        }
        for f in filas
    ]


@router.get(
    "/prestamos/usuario/{usuario_id}",
    response_model=List[PrestamoResponse],
    summary="Listar préstamos de un usuario",
    description="Obtiene todos los préstamos de un usuario específico.",
    tags=["Préstamos"],
    responses={
        200: {"description": "Préstamos del usuario obtenidos exitosamente"},
        401: {"description": "No autenticado"},
        404: {"description": "Usuario no encontrado"}
    }
)
def listar_prestamos_por_usuario(usuario_id: int, usuario: dict = Depends(get_current_user)):
    conexion, cursor = get_db()

    cursor.execute("SELECT id FROM usuarios WHERE id = ?", (usuario_id,))
    if not cursor.fetchone():
        raise HTTPException(status_code=404, detail="Usuario no encontrado")

    cursor.execute("""
        SELECT id, libro_id, usuario_id, fecha_prestamo, fecha_devolucion, devuelto
        FROM prestamos
        WHERE usuario_id = ?
    """, (usuario_id,))
    filas = cursor.fetchall()

    return [
        {
            "id": f[0],
            "libro_id": f[1],
            "usuario_id": f[2],
            "fecha_prestamo": f[3],
            "fecha_devolucion": f[4],
            "devuelto": f[5]
        }
        for f in filas
    ]


@router.get(
    "/prestamos/{prestamo_id}",
    response_model=PrestamoResponse,
    summary="Obtener un préstamo por ID",
    description="Obtiene los detalles de un préstamo específico.",
    tags=["Préstamos"],
    responses={
        200: {"description": "Préstamo encontrado"},
        401: {"description": "No autenticado"},
        404: {"description": "Préstamo no encontrado"}
    }
)
def obtener_prestamo(prestamo_id: int, usuario: dict = Depends(get_current_user)):
    conexion, cursor = get_db()

    cursor.execute("""
        SELECT id, libro_id, usuario_id, fecha_prestamo, fecha_devolucion, devuelto
        FROM prestamos
        WHERE id = ?
    """, (prestamo_id,))
    
    fila = cursor.fetchone()

    if not fila:
        raise HTTPException(status_code=404, detail="Préstamo no encontrado")

    return {
        "id": fila[0],
        "libro_id": fila[1],
        "usuario_id": fila[2],
        "fecha_prestamo": fila[3],
        "fecha_devolucion": fila[4],
        "devuelto": fila[5]
    }


@router.put(
    "/prestamos/{prestamo_id}/devolver",
    response_model=PrestamoResponse,
    summary="Devolver un libro",
    description="Marca un préstamo como devuelto y el libro como disponible.",
    tags=["Préstamos"],
    responses={
        200: {"description": "Libro devuelto exitosamente"},
        401: {"description": "No autenticado"},
        404: {"description": "Préstamo no encontrado"}
    }
)
def devolver_libro(prestamo_id: int, usuario: dict = Depends(get_current_user)):
    conexion, cursor = get_db()

    cursor.execute("""
        SELECT id, libro_id, devuelto FROM prestamos WHERE id = ?
    """, (prestamo_id,))
    
    prestamo = cursor.fetchone()
    if not prestamo:
        raise HTTPException(status_code=404, detail="Préstamo no encontrado")
    
    if prestamo[2]:  
        raise HTTPException(status_code=400, detail="El libro ya fue devuelto")

    libro_id = prestamo[1]

    cursor.execute("""
        UPDATE prestamos
        SET devuelto = ?
        WHERE id = ?
    """, (True, prestamo_id))

    cursor.execute("UPDATE libros SET disponible = ? WHERE id = ?", (True, libro_id))

    conexion.commit()

    cursor.execute("""
        SELECT id, libro_id, usuario_id, fecha_prestamo, fecha_devolucion, devuelto
        FROM prestamos
        WHERE id = ?
    """, (prestamo_id,))
    
    fila = cursor.fetchone()

    return {
        "id": fila[0],
        "libro_id": fila[1],
        "usuario_id": fila[2],
        "fecha_prestamo": fila[3],
        "fecha_devolucion": fila[4],
        "devuelto": fila[5]
    }


@router.delete(
    "/prestamos/{prestamo_id}",
    summary="Eliminar un préstamo",
    description="Elimina un préstamo de la biblioteca.",
    tags=["Préstamos"],
    responses={
        200: {"description": "Préstamo eliminado exitosamente"},
        401: {"description": "No autenticado"},
        404: {"description": "Préstamo no encontrado"}
    }
)
def eliminar_prestamo(prestamo_id: int, usuario: dict = Depends(get_current_user)):
    conexion, cursor = get_db()

    cursor.execute("SELECT id, libro_id, devuelto FROM prestamos WHERE id = ?", (prestamo_id,))
    fila = cursor.fetchone()

    if not fila:
        raise HTTPException(status_code=404, detail="Préstamo no encontrado")

    libro_id = fila[1]
    devuelto = fila[2]

    if not devuelto:
        cursor.execute("UPDATE libros SET disponible = ? WHERE id = ?", (True, libro_id))

    cursor.execute("DELETE FROM prestamos WHERE id = ?", (prestamo_id,))
    conexion.commit()

    return {"mensaje": f"Préstamo {prestamo_id} eliminado"}