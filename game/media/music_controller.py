import pygame
import os


class MusicController:
    def __init__(self):
        self.carpeta_musica = os.path.join("media", "musica")
        if not os.path.exists(self.carpeta_musica):
            os.makedirs(self.carpeta_musica)
        self.pista_actual = None
    
    def reproducir(self, nombre_pista: str, loops: int = -1):
        """Reproduce una pista de música. loops=-1 significa infinito"""
        ruta = os.path.join(self.carpeta_musica, f"{nombre_pista}.mp3")
        
        # Si no existe el MP3, intenta con OGG
        if not os.path.exists(ruta):
            ruta = os.path.join(self.carpeta_musica, f"{nombre_pista}.ogg")
        
        if os.path.exists(ruta):
            try:
                pygame.mixer.music.load(ruta)
                pygame.mixer.music.play(loops)
                self.pista_actual = nombre_pista
            except Exception as e:
                print(f"Error al reproducir {nombre_pista}: {e}")
        else:
            print(f"No se encontró la música: {nombre_pista}")
    
    def detener(self):
        """Detiene la música actual"""
        pygame.mixer.music.stop()
        self.pista_actual = None
    
    def cambiar_volumen(self, volumen: float):
        """volumen entre 0.0 y 1.0"""
        pygame.mixer.music.set_volume(max(0.0, min(1.0, volumen)))