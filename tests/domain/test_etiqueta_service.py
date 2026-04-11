from domain.etiqueta.servicios import obtener_o_crear_etiquetas


class FakeEtiquetaRepo:
    def __init__(self):
        self._etiquetas: dict[int, tuple[str, int]] = {
            1: ('Python', 10),
            2: ('Django', 10),
        }
        self._next_id = 100

    def obtener_por_id(self, etiqueta_id: int, celda_id: int) -> int | None:
        if etiqueta_id in self._etiquetas:
            nombre, cid = self._etiquetas[etiqueta_id]
            if cid == celda_id:
                return etiqueta_id
        return None

    def crear(self, nombre: str, celda_id: int) -> int:
        eid = self._next_id
        self._next_id += 1
        self._etiquetas[eid] = (nombre, celda_id)
        return eid

    def obtener_ids_por_celda(self, celda_id: int) -> dict[str, int]:
        return {n: eid for eid, (n, c) in self._etiquetas.items() if c == celda_id}


def test_obtener_existente_por_pk():
    repo = FakeEtiquetaRepo()
    ids = obtener_o_crear_etiquetas(['1'], celda_id=10, repo=repo)
    assert ids == [1]


def test_crear_nueva_por_nombre():
    repo = FakeEtiquetaRepo()
    ids = obtener_o_crear_etiquetas(['React'], celda_id=10, repo=repo)
    assert ids == [100]


def test_pk_invalido_crea_nueva():
    repo = FakeEtiquetaRepo()
    ids = obtener_o_crear_etiquetas(['999'], celda_id=10, repo=repo)
    assert ids == [100]  # 999 no existe, se crea con nombre '999'


def test_mixto_pk_y_nombre():
    repo = FakeEtiquetaRepo()
    ids = obtener_o_crear_etiquetas(['1', 'React', '2'], celda_id=10, repo=repo)
    assert ids == [1, 100, 2]
