from pydantic import BaseModel,Field
from typing import Optional

class LibroCreate(BaseModel):
    "modelo para crear un nuevo libro"
    titulo: str = Field(...,min_length = 3, max_length = 100, description = "Titulo de la libreo",example="Estudiar FastApi")
    descripcion: str = Field(..., min_length=1, max_length=500,description="Descripción detallada del libro",example="Aprender a documentar APIs con FastAPI")
    genero: str = Field(..., description="Genero del libro", example="Terror")
    isbn: str = Field(..., description="Número ISBN", example="978-3-16-148410-0")
    disponible: bool = Field(default=True, description="Indica si el libro está disponible")    
    autor_id: int = Field(..., description="ID del autor", example =1)
    
class LibroUpdate(BaseModel):
    "modelo para crear un nuevo libro"
    titulo: Optional[str] = Field(None,min_length = 3, max_length = 100, description = "Nuevo titulo de la libreo",example="Estudiar FastApi")
    descripcion: Optional[str] = Field(None, min_length=1, max_length=500,description="Nueva descripción detallada del libro",example="Aprender a documentar APIs con FastAPI")
    genero: Optional[str] = Field(None, description="Nuevo genero del libro", example="Terror")
    isbn: Optional[str] = Field(None, description="Nuevo número ISBN", example="978-3-16-148410-0")
    disponible: Optional[bool] = Field(default=True, description="Indica si el libro está disponible")    
    autor_id: Optional[int] = Field(None, description="Nuevo ID del autor", example =1)

class LibroResponse(BaseModel):
    "modelo para crear un nuevo libro"
    id: int = Field(..., description="ID único de la tarea", example=1)
    titulo: str = Field(...,min_length = 3, max_length = 100, description = "Titulo de la libreo",example="Estudiar FastApi")
    descripcion: str = Field(..., min_length=1, max_length=500,description="Descripción detallada del libro",example="Aprender a documentar APIs con FastAPI")
    genero: str = Field(..., description="Genero del libro", example="Terror")
    isbn: str = Field(..., description="Número ISBN", example="978-3-16-148410-0")
    disponible: bool = Field(default=True, description="Indica si el libro está disponible")    
    autor_id: int = Field(..., description="ID del autor", example =1)
