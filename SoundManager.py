import pygame
import json
class SoundManager:
    def __init__(self):
        self.sounds = {}
        self.musics = {}

    def loadSound(self, name, path, volume=1.0):
        try:
            self.sounds[name] = pygame.mixer.Sound(path)
            self.sounds[name].set_volume(volume)
        except:
            raise FileNotFoundError(f" SoundManager.py : {name} of {path} not found.")

    def playSound(self, name):
        if name in self.sounds:
            self.sounds[name].play()

    def loadMusic(self, name, path):
        try:
            self.musics[name] = path
        except:
            raise FileNotFoundError(f" SoundManager.py : {name} of {path} not found.")

    def playMusic(self, name):
        if name in self.musics:
            print(f"Playing music: {self.musics[name]}")
            pygame.mixer.music.load(self.musics[name])
            pygame.mixer.music.play(-1)  # Loop indefinitely

    def setMusicVolume(self, volume):
        pygame.mixer.music.set_volume(volume)

    def setSoundVolume(self, name, volume):
        if name in self.sounds:
            self.sounds[name].set_volume(volume)
    
    def stopMusic(self):
        pygame.mixer.music.stop()
    
    def stopSound(self, name):
        if name in self.sounds:
            self.sounds[name].stop()

    def readFileLoadSounds(self, path):
        with open(path, 'r') as file:
            data = json.load(file)
        # try to load sound in data["sounds"]
        if "sounds" in data:
            for sound in data["sounds"]:
                self.loadSound(sound["name"], sound["path"], sound["volume"])
        # try to load music in data["music"]
        if "musics" in data:
            for music in data["musics"]:
                self.loadMusic(music["name"], music["path"])
        file.close()