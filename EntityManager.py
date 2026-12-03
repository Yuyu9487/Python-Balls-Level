import pygame
import math
import random
import copy
import json
import BehaviorNode
import Entity

class EntityManager:
    def __init__(self):
        self.entitiesType = {}
        self.entities = []
        self.playersType = {}
        self.player = None
        self.spawningEnemy = False
        self.spawnTime = 0.2
        self.currentSpawnTime = 0.2
        self.currentSpawnNum = 0
        self.currentEnemiesID = []

    def loadBehaviorNode(self, path):
        with open(path, 'r') as file:
            data = json.load(file)
            return BehaviorNode.loadBehaviorNode(data, path)

    def loadEntityType(self, path, effectManager, soundManager):
        with open(path, 'r') as file:
            data = json.load(file)
        if "enemys" in data:
            for enemy in data["enemys"]:
                Id, name, team, health, r, speed, sprintSpeedMultiple, damage, knockBack, mass, color, lastTime, canRespawn, behavior = 0, "none", -1, 1, 2, 8, 1, 1, 1, 1, pygame.Color(255,0,0,255), 5.0, False, None
                if "id" in enemy:
                    Id = enemy["id"]
                if "name" in enemy:
                    name = enemy["name"]
                if "team" in enemy:
                    team = enemy["team"]
                if "health" in enemy:
                    health = enemy["health"]
                if "r" in enemy:
                    r = enemy["r"]
                if "speed" in enemy:
                    speed = enemy["speed"]
                if "sprintSpeedMultiple" in enemy:
                    sprintSpeedMultiple = enemy["sprintSpeedMultiple"]
                if "damage" in enemy:
                    damage = enemy["damage"]
                if "knockBack" in enemy:
                    knockBack = enemy["knockBack"]
                if "mass" in enemy:
                    mass = enemy["mass"]
                if "color" in enemy:
                    color = pygame.Color(enemy["color"])
                if "lastTime" in enemy:
                    lastTime = enemy["lastTime"]
                if "canRespawn" in enemy:
                    canRespawn = enemy["canRespawn"]
                if "behaviorPath" in enemy:
                    behavior = copy.deepcopy(self.loadBehaviorNode(enemy["behaviorPath"]))
                self.entitiesType[Id] = Entity.Entity(self, effectManager, soundManager, Id, name, team, health, r, speed, sprintSpeedMultiple, damage, knockBack, mass, color, lastTime, canRespawn, behavior)
        else:
            print("!!!  --EntityManager: enemys not found--  !!!")

    def loadPlayerType(self, path, effectManager, soundManager):
        with open(path, 'r') as file:
            data = json.load(file)
        if "players" in data:
            for player in data["players"]:
                Id, name, team, health, r, speed, sprintSpeedMultiple, damage, knockBack, mass, color, lastTime = 0, "none", 0, 1, 2, 10, 12, 1, 1, 1, pygame.Color(255,255,255,255), 5.0
                if "id" in player:
                    Id = player["id"]
                if "name" in player:
                    name = player["name"]
                if "team" in player:
                    team = player["team"]
                if "health" in player:
                    health = player["health"]
                if "r" in player:
                    r = player["r"]
                if "speed" in player:
                    speed = player["speed"]
                if "sprintSpeedMultiple" in player:
                    sprintSpeedMultiple = player["sprintSpeedMultiple"]
                if "damage" in player:
                    damage = player["damage"]
                if "knockBack" in player:
                    knockBack = player["knockBack"]
                if "mass" in player:
                    mass = player["mass"]
                if "color" in player:
                    color = pygame.Color(player["color"])
                if "lastTime" in player:
                    lastTime = player["lastTime"]
                self.playersType[Id] = Entity.Player(self, effectManager, soundManager, Id, name, team, health, r, speed, sprintSpeedMultiple, damage, knockBack, mass, color, lastTime)
        else:
            print("!!!  --EntityManager: players not found--  !!!")
            
    def addPlayer(self, playerID, x, y):
        entityType = self.playersType[playerID]
        self.player = copy.copy(entityType)
        self.player.setPosition(x, y)
        self.entities.append(self.player)

    def reset(self):
        self.entities = []
        self.spawningEnemy = False

    def addEntity(self, entityID, x, y):
        entityType = self.entitiesType[entityID]
        entity = copy.copy(entityType)
        entity.behaviorNode = copy.deepcopy(entityType.behaviorNode)
        entity.setPosition(x, y)
        self.entities.append(entity)

    def remove(self, entity):
        self.entities.remove(entity)
    
    def checkEntity(self, entity, modelW, modelH):
        if entity.x > modelW:
            entity.x = modelW
            entity.vx = abs(entity.vx) * -1
        elif entity.x < 0:
            entity.x = 0
            entity.vx = abs(entity.vx) * 1
        if entity.y > modelH:
            entity.y = modelH
            entity.vy = abs(entity.vy) * -1
        elif entity.y < 0:
            entity.y = 0
            entity.vy = abs(entity.vy) * 1

    def checkEnemy(self, soundManager, levelManager):
        for entity in self.entities:
            if (entity.team != self.player.team and (entity.health > 0 or entity.canRespawn)) or self.spawningEnemy:
                break
        else:
            if not self.spawningEnemy:
                isOver = levelManager.nextWave(soundManager)
                if not isOver:
                    enemies = levelManager.getCurrentEnemies()
                    self.currentEnemiesID = []
                    self.currentSpawnNum = 0
                    for enemyInfo in enemies:
                        for i in range(0, enemyInfo["count"]):
                            self.currentEnemiesID.append(enemyInfo["id"])
                    self.spawningEnemy = True
                    self.player.heal(1)

    def spawnEnemy(self, effectManager, soundManager, levelManager, deltaTime):
        if self.currentSpawnTime > 0:
            self.currentSpawnTime -= deltaTime
        else:
            self.currentSpawnTime = self.spawnTime
            x = random.randint(0, levelManager.modelW)
            y = random.randint(0, levelManager.modelH)
            while self.player != None and self.player.x - (levelManager.modelW / 5) < x < self.player.x + (levelManager.modelW / 5):
                x = random.randint(0, levelManager.modelW)
            while self.player != None and self.player.y - (levelManager.modelH / 5) < y < self.player.y + (levelManager.modelH / 5):
                y = random.randint(0, levelManager.modelH)
            self.addEntity(self.currentEnemiesID[self.currentSpawnNum], x, y)
            if self.entities[-1].r < 4:
                effectManager.addEffect("smallSpawn", x, y)
                soundManager.playSound("smallSpawn")
            else:
                effectManager.addEffect("bigSpawn", x, y)
                soundManager.playSound("smallSpawn")
            self.currentSpawnNum += 1
            if self.currentSpawnNum >= len(self.currentEnemiesID):
                self.spawningEnemy = False

    def tick(self, effectManager, soundManager, levelManager, screen, zoom, Keys, friction, deltaTime):
        self.checkEnemy(soundManager, levelManager)
        if self.spawningEnemy:
            self.spawnEnemy(effectManager, soundManager, levelManager, deltaTime)
        #tick and check dealth
        for entity in self.entities:
            if entity.dealth():
                self.remove(entity)
            if isinstance(entity, Entity.Player):
                entity.tick(deltaTime, Keys)
            else:
                if self.player != None:
                    entity.setTarget(self.player)
                else:
                    entity.setTarget(None)
                entity.tick(deltaTime)
        #collision
        for i in range(0, len(self.entities)):
            for j in range(i + 1, len(self.entities)):
                if self.entities[i].team == self.entities[j].team:
                    self.entities[i].physicalCollision(self.entities[j], False)
                else:
                    if self.entities[i].physicalCollision(self.entities[j], True):
                        self.entities[i].damageOther(self.entities[j], 0)
                        self.entities[j].damageOther(self.entities[i], 0)
        #pysics
        for entity in self.entities:
            self.checkEntity(entity, levelManager.modelW, levelManager.modelH)
            entity.physical(friction, deltaTime)
        #draw
        for entity in self.entities:
            entity.draw(levelManager.modelW, levelManager.modelH, screen, zoom)