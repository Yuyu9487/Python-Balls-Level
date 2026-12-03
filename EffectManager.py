import pygame
import Effect
import json
import copy
class EffectManager:
    def __init__(self):
        self.effectsType = {}
        self.effects = []

    def readFileLoadEffect(self, path):
        with open(path, "r") as file:
            data = json.load(file)
            if "effects" in data:
                for effect in data["effects"]:
                    if "name" not in effect:
                        print(f"{path} : No name found for effect")
                        continue
                    name = effect["name"]
                    duration, effectType, value, color, text, valueGardient, colorGardient = 1.0, "text", 1.0, pygame.Color(255, 255, 255, 255) , "", "", ""
                    if "duration" in effect:
                        duration = effect["duration"]
                    else:
                        print(f"{path} : No duration found for effect")
                    if "effectType" in effect:
                        effectType = effect["effectType"]
                    else:
                        print(f"{path} : No effectType found for effect")
                    if "value" in effect:
                        value = effect["value"]
                    else:
                        print(f"{path} : No value found for effect")
                    if "color" in effect:
                        color = pygame.Color(effect["color"])
                    else:
                        print(f"{path} : No color found for effect")
                    if "text" in effect:
                        text = effect["text"]
                    else:
                        print(f"{path} : No text found for effect")
                    if "valueGardient" in effect:
                        valueGardient = effect["valueGardient"]
                    else:
                        print(f"{path} : No valueGardient found for effect")
                    if "colorGardient" in effect:
                        colorGardient = effect["colorGardient"]
                    else:
                        print(f"{path} : No colorGardient found for effect")
                    self.effectsType[name] = Effect.Effect(duration, effectType, value, color, text, valueGardient, colorGardient)
            else:
                raise ValueError("No effects found in the JSON file.")
        file.close()

    def addEffect(self, name : str, x : float = 0, y : float = 0, entity = None, other = None):
        if name in self.effectsType:
            effect = copy.copy(self.effectsType[name])
            effect.setPosition(x, y)
            effect.setEntityOther(entity, other)
            self.effects.append(effect)
        else:
            print(f"Effect {name} not found in effectsType.")

    def tick(self, modelW, modelH, screen, zoom, deltaTime):
        for effect in self.effects:
            if effect.remainingDuration > 0:
                effect.tick(modelW, modelH, screen, zoom, deltaTime)
            else:
                self.effects.remove(effect)