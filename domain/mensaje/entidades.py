from pydantic import BaseModel, field_validator
from typing import Optional
from domain.moderacion.estados import EstadoModeracion


class Mensaje(BaseModel):
    titulo: str
    texto: str
    autor_id: int
    celda_id: int
    padre_id: Optional[int] = None
    moderacion: EstadoModeracion = EstadoModeracion.EN_TRAMITE
    etiqueta_ids: list[int] = []
    recurso_ids: list[int] = []

    @field_validator('titulo')
    @classmethod
    def titulo_no_vacio(cls, v: str) -> str:
        if not v.strip():
            raise ValueError('El título no puede estar vacío')
        if len(v) > 40:
            raise ValueError('El título no puede superar 40 caracteres')
        return v
