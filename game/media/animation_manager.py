import pygame


def cargar_cuadros(
    rutas_o_hoja,
    cantidad_cuadros: int | None = None,
    tamano_cuadro: tuple[int, int] | None = None,
    escala: tuple[int, int] | None = None,
    etiquetas: list[str] | None = None,
) -> dict[str, pygame.Surface]:
    """
    Carga y devuelve un diccionario {identificador: Surface} con los cuadros de animación.
    """
    cuadros_raw: list[pygame.Surface] = []

    if isinstance(rutas_o_hoja, (list, tuple)):
        for ruta in rutas_o_hoja:
            img = pygame.image.load(ruta).convert_alpha()
            if escala is not None:
                img = pygame.transform.smoothscale(img, escala)
            cuadros_raw.append(img)
    else:
        if tamano_cuadro is None or cantidad_cuadros is None:
            raise ValueError("Para una hoja de sprites indica `tamano_cuadro` y `cantidad_cuadros`.")
        hoja = pygame.image.load(rutas_o_hoja).convert_alpha()
        ancho_c, alto_c = tamano_cuadro
        for i in range(cantidad_cuadros):
            rect = pygame.Rect(i * ancho_c, 0, ancho_c, alto_c)
            cuadro = hoja.subsurface(rect).copy()
            if escala is not None:
                cuadro = pygame.transform.smoothscale(cuadro, escala)
            cuadros_raw.append(cuadro)

    total = len(cuadros_raw)
    if etiquetas is not None and len(etiquetas) == total:
        nombres = etiquetas
    else:
        nombres = [f"cuadro_{i}" for i in range(total)]

    return dict(zip(nombres, cuadros_raw))