import pygame
import os


def cargar_y_escalar(nombre_archivo: str, ancho: int, alto: int) -> pygame.Surface:
    ruta = os.path.join("media", nombre_archivo)
    imagen = pygame.image.load(ruta).convert()
    imagen.set_colorkey((0, 0, 0))
    imagen = pygame.transform.scale(imagen, (ancho, alto))
    imagen.set_colorkey((0, 0, 0))
    return imagen


def cargar_y_escalar_tolerante(nombre_archivo: str, ancho: int, alto: int) -> pygame.Surface:
    ruta = os.path.join("media", nombre_archivo)
    imagen = pygame.image.load(ruta).convert()
    imagen.lock()
    w, h = imagen.get_size()
    for x in range(w):
        for y in range(h):
            r, g, b, _ = imagen.get_at((x, y))
            if r < 40 and g < 40 and b < 40:
                imagen.set_at((x, y), (0, 0, 0, 255))
    imagen.unlock()
    imagen.set_colorkey((0, 0, 0))
    imagen = pygame.transform.scale(imagen, (ancho, alto))
    imagen.set_colorkey((0, 0, 0))
    return imagen


def cargar_fondo(nombre_archivo: str) -> pygame.Surface:
    ruta = os.path.join("media", nombre_archivo)
    return pygame.image.load(ruta).convert()


def crear_sprite_circulo(radio: int, color: tuple[int, int, int]) -> pygame.Surface:
    diametro = radio * 2
    surf = pygame.Surface((diametro, diametro), pygame.SRCALPHA)
    pygame.draw.circle(surf, color, (radio, radio), radio)
    return surf


def crear_sprite_nave(color: tuple[int, int, int]) -> pygame.Surface:
    surf = pygame.Surface((36, 36), pygame.SRCALPHA)
    puntos = [(18, 2), (32, 32), (18, 24), (4, 32)]
    pygame.draw.polygon(surf, color, puntos)
    return surf