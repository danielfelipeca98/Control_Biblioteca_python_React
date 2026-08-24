from fastapi import APIRouter,status,Depends,HTTPException
from models.modelsLibro import LibroCreate,LibroUpdate,LibroResponse
from auth import crearToken,get_current_user
from database import get_db
from typing import List,Optional


router = APIRouter()

@router.post("/libros",response_model=LibroResponse,
             status_code=status.HTTP_201_CREATED,
                 summary="Crear un nuevo libro",
                 description="Crea un nuevo libro en la biblioteca.",
                 tags=["Libros"],
                 responses={
                    201: {"description": "Libro creado exitosamente"},
                    400: {"description": "Ya existe un libro con ese ISBN"},
                    401: {"description": "No autenticado"},
                    404: {"description": "Autor no encontrado"}
                 }
                 )

def crear_libro(libro:LibroCreate, usuario:dict = Depends(get_current_user)):
    conexion,cursor = get_db()

    cursor.execute("SELECT id FROM autores WHERE id = ?",(libro.autor_id,))
    if not cursor.fetchone():
        raise HTTPException(status_code=404, detail="Autor no encontrado")

    cursor.execute("SELECT id FROM libros WHERE isbn = ?", (libro.isbn,))
    if cursor.fetchone():
        raise HTTPException(status_code=400, detail="Ya existe un libro con ese ISBN")

    cursor.execute("""
        INSERT INTO libros (titulo,descripcion, genero, isbn,disponible, autor_id)
        VALUES(?,?,?,?,?,?)
        """,(libro.titulo,libro.descripcion, libro.genero, libro.isbn,libro.disponible, libro.autor_id))

    conexion.commit()
    nuevo_id = cursor.lastrowid
    
    return {
        "id": nuevo_id,
        "titulo":libro.titulo,
        "descripcion":libro.descripcion,
        "genero":libro.genero,
        "isbn":libro.isbn,
        "disponible":libro.disponible,
        "autor_id":libro.autor_id
    }
    
@router.get(
    "/libros",
    response_model=List[LibroResponse],
    status_code=status.HTTP_200_OK,
    summary="Listar todos los libros",
    description="Obtiene la lista completa de libros.",
    tags=["Libros"],
    responses={
        200: {"description": "Lista de libros obtenida exitosamente"},
        401: {"description": "No autenticado"}
    }
)
def listar_libros(
    autor_id: Optional[int] = None,
    genero: Optional[str] = None,
    disponible: Optional[bool] = None,
    usuario: dict = Depends(get_current_user)
):
    conexion, cursor = get_db()

    query = "SELECT id, titulo, descripcion, genero, isbn, disponible, autor_id FROM libros WHERE 1=1"
    params = []

    if autor_id is not None:
        query += " AND autor_id = ?"
        params.append(autor_id)

    if genero is not None:
        query += " AND genero = ?"
        params.append(genero)

    if disponible is not None:
        query += " AND disponible = ?"
        params.append(disponible)

    cursor.execute(query, params)
    filas = cursor.fetchall()

    return [
        {
            "id": f[0],
            "titulo": f[1],
            "descripcion": f[2],
            "genero": f[3],
            "isbn": f[4],
            "disponible": f[5],
            "autor_id": f[6]
        }
        for f in filas
    ]

@router.get(
    "/libros/{libro_id}",
    response_model=LibroResponse,
    summary="Obtener un libro por ID",
    description="Obtiene los detalles de un libro específico.",
    tags=["Libros"],
    responses={
        200: {"description": "Libro encontrado"},
        401: {"description": "No autenticado"},
        404: {"description": "Libro no encontrado"}
    }
)
def obtener_libro(libro_id: int, usuario: dict = Depends(get_current_user)):
    conexion, cursor = get_db()

    cursor.execute("""
        SELECT id, titulo, descripcion, genero, isbn, disponible, autor_id
        FROM libros WHERE id = ?
    """, (libro_id,))
    
    fila = cursor.fetchone()

    if not fila:
        raise HTTPException(status_code=404, detail="Libro no encontrado")

    return {
        "id": fila[0],
        "titulo": fila[1],
        "descripcion": fila[2],
        "genero": fila[3],
        "isbn": fila[4],
        "disponible": fila[5],
        "autor_id": fila[6]
    }

@router.put(
    "/libros/{libro_id}",
    response_model=LibroResponse,
    summary="Actualizar un libro",
    description="Actualiza los datos de un libro existente.",
    tags=["Libros"],
    responses={
        200: {"description": "Libro actualizado exitosamente"},
        401: {"description": "No autenticado"},
        404: {"description": "Libro no encontrado"}
    }
)
def actualizar_libro(
    libro_id: int,
    libro: LibroUpdate,
    usuario: dict = Depends(get_current_user)
):
    conexion, cursor = get_db()

    cursor.execute("SELECT id FROM libros WHERE id = ?", (libro_id,))
    if not cursor.fetchone():
        raise HTTPException(status_code=404, detail="Libro no encontrado")

    if libro.autor_id is not None:
        cursor.execute("SELECT id FROM autores WHERE id = ?", (libro.autor_id,))
        if not cursor.fetchone():
            raise HTTPException(status_code=404, detail="Autor no encontrado")

    updates = []
    values = []

    if libro.titulo is not None:
        updates.append("titulo = ?")
        values.append(libro.titulo)
    if libro.descripcion is not None:
        updates.append("descripcion = ?")
        values.append(libro.descripcion)
    if libro.genero is not None:
        updates.append("genero = ?")
        values.append(libro.genero)
    if libro.isbn is not None:
        cursor.execute("SELECT id FROM libros WHERE isbn = ? AND id != ?", (libro.isbn, libro_id))
        if cursor.fetchone():
            raise HTTPException(status_code=400, detail="Ya existe otro libro con ese ISBN")
        updates.append("isbn = ?")
        values.append(libro.isbn)
    if libro.disponible is not None:
        updates.append("disponible = ?")
        values.append(libro.disponible)
    if libro.autor_id is not None:
        updates.append("autor_id = ?")
        values.append(libro.autor_id)

    if updates:
        values.append(libro_id)
        query = f"UPDATE libros SET {', '.join(updates)} WHERE id = ?"
        cursor.execute(query, values)
        conexion.commit()

    cursor.execute("""
        SELECT id, titulo, descripcion, genero, isbn, disponible, autor_id
        FROM libros WHERE id = ?
    """, (libro_id,))
    
    fila = cursor.fetchone()

    return {
        "id": fila[0],
        "titulo": fila[1],
        "descripcion": fila[2],
        "genero": fila[3],
        "isbn": fila[4],
        "disponible": fila[5],
        "autor_id": fila[6]
    }


@router.delete(
    "/libros/{libro_id}",
    summary="Eliminar un libro",
    description="Elimina un libro de la biblioteca.",
    tags=["Libros"],
    responses={
        200: {"description": "Libro eliminado exitosamente"},
        401: {"description": "No autenticado"},
        404: {"description": "Libro no encontrado"}
    }
)
def eliminar_libro(libro_id: int, usuario: dict = Depends(get_current_user)):
    conexion, cursor = get_db()

    cursor.execute("SELECT titulo FROM libros WHERE id = ?", (libro_id,))
    fila = cursor.fetchone()

    if not fila:
        raise HTTPException(status_code=404, detail="Libro no encontrado")

    titulo = fila[0]

    cursor.execute("DELETE FROM libros WHERE id = ?", (libro_id,))
    conexion.commit()

    return {"mensaje": f"Libro '{titulo}' eliminado"}