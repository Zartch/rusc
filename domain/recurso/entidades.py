from pydantic import BaseModel, field_validator
from typing import Optional
from domain.moderacion.estados import EstadoModeracion


class Recurso(BaseModel):
    descripcion: str
    url: str
    entradilla: str
    autor_id: int
    celda_id: int
    moderacion: EstadoModeracion = EstadoModeracion.EN_TRAMITE
    adjunto_path: Optional[str] = None
    cuerpo: str = ''
    etiqueta_ids: list[int] = []
    post_debate_id: Optional[int] = None

    @field_validator('entradilla')
    @classmethod
    def entradilla_no_vacia(cls, v: str) -> str:
        if not v.strip():
            raise ValueError('La entradilla es obligatoria')
        return v
