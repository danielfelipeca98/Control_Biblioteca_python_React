from pydantic import BaseModel,Field 
from typing  import Optional
from datetime import date

class AutorCreate(BaseModel):
    """Modelo para la creacion de Autores"""    
    nombre: str = Field(..., min_length =3, max_length= 100, description = "Nombre del autor", example = "Daniel Castro")
    biografia: str = Field(..., min_length =3, max_length= 500, description = "Bibliografia del autor", example = "......")
    fecha_nacimiento: date = Field(...,description="Fecha de nacimiento del autor (YYYY-MM-DD)", example="1990-05-15")

class AutorUpdate(BaseModel):
    """Modelo para la actualizaciion de Autores"""    
    nombre: Optional[str] = Field(None, min_length =3, max_length= 100, description = "Nuevo nombre del autor", example = "Daniel Castro")
    biografia: Optional[str] = Field(None, min_length =3, max_length= 500, description = "Nueva bibliografia del autor", example = "......")
    fecha_nacimiento: Optional [date] = Field(None,description="Fecha de nacimiento del autor (YYYY-MM-DD)", example="1990-05-15")

class AutorResponse(BaseModel):
    """Modelo para la respuesta de Autores"""  
    id: int = Field(..., description="ID único de la tarea", example=1)
    nombre: str = Field(..., min_length =3, max_length= 100, description = "nombre del autor", example = "Daniel Castro")
    biografia: str = Field(..., min_length =3, max_length= 500, description = "bibliografia del autor", example = "......")
    fecha_nacimiento: date = Field(...,description="Fecha de nacimiento del autor (YYYY-MM-DD)", example="1990-05-15")

