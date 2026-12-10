import pygame
import numpy as np


def generar_sonido_disparo():
    """Genera un sonido de disparo procedural (estéreo)"""
    sample_rate = 44100
    duration = 0.15
    t = np.linspace(0, duration, int(sample_rate * duration), endpoint=False)
    frecuencia = 800 * np.exp(-t * 20)
    onda = np.sin(2 * np.pi * frecuencia * t) * 0.3
    sonido_mono = (onda * 32767).astype(np.int16)
    # Convertir a estéreo (2 columnas idénticas)
    sonido_estereo = np.column_stack((sonido_mono, sonido_mono))
    return pygame.sndarray.make_sound(sonido_estereo)


def generar_sonido_explosion():
    """Genera un sonido de explosión procedural (estéreo)"""
    sample_rate = 44100
    duration = 0.5
    t = np.linspace(0, duration, int(sample_rate * duration), endpoint=False)
    ruido = np.random.uniform(-1, 1, len(t))
    envolvente = np.exp(-t * 5)
    onda = ruido * envolvente * 0.5
    sonido_mono = (onda * 32767).astype(np.int16)
    # Convertir a estéreo
    sonido_estereo = np.column_stack((sonido_mono, sonido_mono))
    return pygame.sndarray.make_sound(sonido_estereo)


def generar_sonido_empuje():
    """Genera un sonido de empuje continuo (estéreo)"""
    sample_rate = 44100
    duration = 0.1
    t = np.linspace(0, duration, int(sample_rate * duration), endpoint=False)
    frecuencia = 100 + 50 * np.sin(t * 30)
    onda = np.sin(2 * np.pi * frecuencia * t) * 0.2
    sonido_mono = (onda * 32767).astype(np.int16)
    # Convertir a estéreo
    sonido_estereo = np.column_stack((sonido_mono, sonido_mono))
    return pygame.sndarray.make_sound(sonido_estereo)


class GestorSonidos:
    def __init__(self):
        pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
        self.disparo = generar_sonido_disparo()
        self.explosion = generar_sonido_explosion()
        self.empuje = generar_sonido_empuje()
    
    def reproducir_disparo(self):
        self.disparo.play()
    
    def reproducir_explosion(self):
        self.explosion.play()
    
    def reproducir_empuje(self):
        self.empuje.play()