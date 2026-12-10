import pygame

ANCHO_VENTANA = 800
ALTO_VENTANA = 600
FPS = 60
COLOR_FONDO = (10, 10, 18)

def crear_ventana(ancho: int = ANCHO_VENTANA, alto: int = ALTO_VENTANA, titulo: str = "Asteroids GAMJ") -> pygame.Surface:
    """Inicializa y devuelve la superficie principal de la ventana."""
    ventana = pygame.display.set_mode((ancho, alto))
    pygame.display.set_caption(titulo)
    return ventana