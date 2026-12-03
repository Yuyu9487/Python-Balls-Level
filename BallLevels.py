import pygame
import time
import EffectManager
import SoundManager
import Entity
import EntityManager
import LevelManager

pygame.init()

lastTime = 0
screenW = 1500
screenH = 800
zoom = 5
tick = 0.01
done = False
friction = 15.0
Keys = [["a", False], ["w", False], ["s", False], ["d", False], ["space", False]]

screen = pygame.display.set_mode((screenW, screenH), pygame.RESIZABLE)
pygame.display.set_caption("PONG PONG!")

soundManager = SoundManager.SoundManager()
soundManager.readFileLoadSounds("sound/sounds.json")
soundManager.setMusicVolume(0.15)
soundManager.playMusic("music1")
effectManager = EffectManager.EffectManager()
effectManager.readFileLoadEffect("effect/effects.json")
levelManager = LevelManager.LevelManager()
levelManager.loadLevels("level/levels.json")
entityManager = EntityManager.EntityManager()
entityManager.loadEntityType("entity/entities.json", effectManager, soundManager)
entityManager.loadPlayerType("entity/players.json", effectManager, soundManager)
entityManager.addPlayer(0, levelManager.modelW/2, levelManager.modelH/2)
 
def runTick():
    global screen, transparent_surface, level
    screen.fill((100, 100, 100, 255))
    pygame.draw.rect(screen, (0,0,0,255), (int((screenW - (levelManager.modelW * zoom)) / 2), int((screenH - (levelManager.modelH * zoom)) / 2), int(levelManager.modelW * zoom), int(levelManager.modelH * zoom)))
    effectManager.tick(levelManager.modelW, levelManager.modelH, screen, zoom, tick)
    entityManager.tick(effectManager, soundManager, levelManager, screen, zoom, Keys, friction, tick)
    # draw level text
    textSize = 24
    myFont = pygame.font.SysFont("rogfonts", textSize)
    level = levelManager.getCurrentLevel()
    wave = levelManager.getCurrentWave()
    levelName, levelDescription, waveName = level.name, level.description, wave.name
    levelNameSurface = myFont.render(levelName, True, (0, 0, 0, 255))
    screen.blit(levelNameSurface, (screenW - screenW/4, screenH/5))
    levelDescriptionSurface = myFont.render(levelDescription, True, (0, 0, 0, 255))
    screen.blit(levelDescriptionSurface, (screenW - screenW/4, screenH/5 + (textSize * 2)))
    waveNameSurface = myFont.render(waveName, True, (0, 0, 0, 255))
    screen.blit(waveNameSurface, (screenW - screenW/4, screenH/5 + (textSize * 2) * 2))
    # draw player health
    myFont = pygame.font.SysFont("Segoe UI Emoji", 24)
    healthText = ""
    for i in range(0, entityManager.player.health):
        healthText = healthText + " ❤️"
    healthTextSurface = myFont.render(healthText, True, (0, 0, 0, 255))
    screen.blit(healthTextSurface, (screenW - screenW/4, screenH/5 + (textSize * 2) * 3))
    pygame.display.update()

while not done:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            done = True
            pygame.quit()
        if event.type == pygame.KEYDOWN:
            key = pygame.key.name(event.key)
            if key == "escape":
                entityManager.reset()
                levelManager.reset()
                entityManager.addPlayer(0, levelManager.modelW/2, levelManager.modelH/2)
            elif key == "return":
                entityManager.reset()
                entityManager.addPlayer(0, levelManager.modelW/2, levelManager.modelH/2)
            elif key == "]":
                zoom += 0.1
            elif key == "[":
                zoom -= 0.1
            else:
                for i in range(0, len(Keys)):
                    if Keys[i][0] == key:
                        Keys[i][1] = True
                        break
        if event.type == pygame.KEYUP:
            key = pygame.key.name(event.key)
            for i in range(0, len(Keys)):
                if Keys[i][0] == key:
                    Keys[i][1] = False
                    break
    nowTime = time.time()
    if nowTime - lastTime >= tick:
        lastTime = nowTime
        runTick()