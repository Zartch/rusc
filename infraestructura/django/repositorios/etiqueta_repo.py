from xarxa.etiqueta.models import Etiqueta


class DjangoEtiquetaRepository:
    def obtener_por_id(self, etiqueta_id: int, celda_id: int) -> int | None:
        if Etiqueta.objects.filter(pk=etiqueta_id, cela_id=celda_id).exists():
            return etiqueta_id
        return None

    def crear(self, nombre: str, celda_id: int) -> int:
        etq = Etiqueta.objects.create(nom=nombre, cela_id=celda_id)
        return etq.pk

    def obtener_ids_por_celda(self, celda_id: int) -> dict[str, int]:
        return dict(
            Etiqueta.objects.filter(cela_id=celda_id).values_list('nom', 'pk')
        )
