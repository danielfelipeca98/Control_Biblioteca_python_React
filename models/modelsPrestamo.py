from pydantic import BaseModel,Field
from typing import Optional
from datetime import datetime

class PrestamoCreate(BaseModel):
    libro_id: int = Field(..., description="ID del libro", example =1)
    usuario_id: int = Field(..., description="ID del libro", example =1)
    fecha_devolucion: Optional[datetime]  = Field(None,description="Fecha de devolucion(YYYY-MM-DD)", example="1990-05-15")
    
class PrestamoUpdate(BaseModel):
    libro_id: Optional[int] = Field(None, description="NuevoID del libro", example =1)
    usuario_id: Optional[int] = Field(None, description="Nuevo ID del libro", example =1)
    fecha_devolucion: Optional[datetime] = Field(None,description="Nuevo Fecha de devolucion(YYYY-MM-DD)", example="1990-05-15")
    devuelto: Optional[bool] = Field(default=True, description="Indica si el libro fue devuelto")    

class PrestamoResponse (BaseModel):
    id: int = Field(..., description="ID único de la tarea", example=1)
    libro_id: int = Field(..., description="ID del libro", example =1)
    usuario_id: int = Field(..., description="ID del libro", example =1)
    fecha_devolucion: Optional[datetime] = Field(None,description="Fecha de devolucion(YYYY-MM-DD)", example="1990-05-15")
    devuelto: bool = Field(default=False, description="Indica si el libro fue devuelto")    

