import math
from engines.physics_engine import EstadoCuerpo, obtener_pares_en_mismo_segmento


def hay_colision_radial(a: EstadoCuerpo, b: EstadoCuerpo) -> bool:
    return math.hypot(a.x - b.x, a.y - b.y) <= (a.radio + b.radio)


def resolver_colisiones_por_segmento(
    cuerpos: list[tuple[object, EstadoCuerpo]],
) -> list[tuple[object, object]]:
    """
    Filtra pares en el mismo segmento (0..7) mediante el motor de fisica
    y devuelve unicamente las parejas con colision efectiva.
    """
    choques = []
    for ent_a, est_a, ent_b, est_b in obtener_pares_en_mismo_segmento(cuerpos):
        if hay_colision_radial(est_a, est_b):
            choques.append((ent_a, ent_b))
    return choques