from domain.etiqueta.repositorio import IEtiquetaRepository


def obtener_o_crear_etiquetas(
    nombres_o_ids: list[str],
    celda_id: int,
    repo: IEtiquetaRepository,
) -> list[int]:
    """
    Recibe una lista mixta de PKs (strings numéricas) o nombres de etiqueta.
    Para cada elemento:
      - Si es un PK válido que existe en la celda, lo usa.
      - Si no, crea la etiqueta con ese nombre.
    Retorna lista de IDs.
    """
    resultado = []
    for item in nombres_o_ids:
        etiqueta_id = None
        try:
            pk = int(item)
            etiqueta_id = repo.obtener_por_id(pk, celda_id)
        except (ValueError, TypeError):
            pass

        if etiqueta_id is None:
            etiqueta_id = repo.crear(item, celda_id)

        resultado.append(etiqueta_id)
    return resultado
