import pygame
import math
import copy
import EffectManager
import SoundManager
import BehaviorNode

class Buff:
    def __init__(self, type : str, value : float, duration : float):
        self.type = type
        self.value = value
        self.duration = duration

    def tick(self, entity, deltaTime : float):
        if self.duration > 0:
            self.duration -= deltaTime
            if self.type == "speed":
                entity.speedMultiple = self.value
            elif self.type == "invincible":
                entity.invincible = True
            elif self.type == "stiff":
                entity.stiff = True
        else:
            self.duration = 0
            if self.type == "speed":
                entity.speedMultiple = 1.0
            elif self.type == "invincible":
                entity.invincible = False
            elif self.type == "stiff":
                entity.stiff = False

class Buffs:
    def __init__(self):
        self.buffs : dict(str, Buff) = {}
    
    def addBuff(self, type : str, value : float, duration : float):
        if type in self.buffs:
            if self.buffs[type].value < value:
                self.buffs[type].value = value
            if self.buffs[type].duration < duration:
                self.buffs[type].duration = duration
        else:
            self.buffs[type] = Buff(type, value, duration)

    def tick(self, entity, deltaTime : float):
        for type, buff in self.buffs.items():
            buff.tick(entity, deltaTime)

class Entity:
    def __init__(self, entityManager, effectManager : EffectManager.EffectManager, soundManager : SoundManager.SoundManager, id : int, name : str, team : int, health : int, r : float,
    speed : float, sprintSpeedMultiple : float, damage : int, knockBack : float, mass : float, color, lastTime : float, canRespawn : bool = False, behaviorNode = None):
        self.entityManager = entityManager
        self.effectManager = effectManager
        self.soundManager = soundManager
        self.behaviorNode = behaviorNode
        self.buffs = Buffs()
        self.id = id
        self.name = name
        self.team = team
        self.maxHealth = health
        self.health = health
        self.x : float = 0
        self.y : float = 0
        self.r = r
        self.speed = speed
        self.sprintSpeedMultiple = sprintSpeedMultiple
        self.speedMultiple = 1.0
        self.damage = damage
        self.knockBack = knockBack
        self.mass = mass
        self.color = color
        self.originalLastTime = lastTime
        self.canRespawn = canRespawn
        
        self.invincible = False
        self.stiff = False
        
        self.target = None
        self.destination : (float, float) = None
        self.lastTime = lastTime

        self.vx = float(0)
        self.vy = float(0)
        self.ax = float(0)
        self.ay = float(0)

    def playEffect(self, effect : str, x : float, y : float, other=None):
        self.effectManager.addEffect(effect, x, y, self, other)

    def playSound(self, sound : str):
        self.soundManager.playSound(sound)

    def addBuff(self, type : str, value : float, duration : float):
        self.buffs.addBuff(type, value, duration)

    def setTarget(self, target):
        if not isinstance(target, Entity):
            raise TypeError(f"target must be an instance of Entity, got {type(target)}")
        self.target = target

    def setDestination(self, xy : (float, float)):
        self.destination = xy
    
    def setPosition(self, x : float, y : float):
        self.x = x
        self.y = y

    def getDirection(self, x, y):
        dx = x - self.x
        dy = y - self.y
        distance = math.sqrt(dx**2 + dy**2)
        if distance != 0:
            nx = dx / distance
            ny = dy / distance
            return (distance, nx, ny)
        return (0, 0, 0)

    def collision(self, other, extraR = 0):
        dx = other.x - self.x
        dy = other.y - self.y
        distance = math.sqrt(dx**2 + dy**2)
        if distance != 0 and distance < self.r + other.r + extraR:
            return True
        return False

    def physicalCollision(self, other, deltaTime, giveVelocity = True):
        if self.collision(other):
            distance, nx, ny = self.getDirection(other.x, other.y)
            overlap = self.r + other.r - distance
            self.x -= nx * overlap / 2
            self.y -= ny * overlap / 2
            other.x += (nx * overlap / 2)
            other.y += (ny * overlap / 2)
            if giveVelocity:
                newVx = (abs(self.vx) + abs(other.vx))
                newVy = (abs(self.vy) + abs(other.vy))
                self.vx = newVx * -nx * other.mass / self.mass * other.knockBack
                self.vy = newVy * -ny * other.mass / self.mass * other.knockBack
                other.vx = newVx * nx * self.mass / other.mass * self.knockBack
                other.vy = newVy * ny * self.mass / other.mass * self.knockBack
            return True
        return False

    def physical(self, friction, deltaTime):
        friction_ax = friction * math.sqrt(abs(self.vx)) * deltaTime
        if abs(self.vx) < friction_ax:
            self.vx = 0
            self.ax = 0
        elif self.vx > 0:
            self.ax -= friction_ax
            if self.ax < -friction_ax:
                self.ax = -friction_ax
        elif self.vx < 0:
            self.ax += friction_ax
            if self.ax > friction_ax:
                self.ax = friction_ax

        friction_ay = friction * math.sqrt(abs(self.vy)) * deltaTime
        if abs(self.vy) < friction_ay:
            self.vy = 0
            self.ay = 0
        elif self.vy > 0:
            self.ay -= friction_ay
            if self.ay < -friction_ay:
                self.ay = -friction_ay
        elif self.vy < 0:
            self.ay += friction_ay
            if self.ay > friction_ay:
                self.ay = friction_ay
        self.vx += self.ax
        self.vy += self.ay
        self.x += self.vx
        self.y += self.vy

    def entitiesCollision(self, deltaTime, extraR = 0):
        collisions = []
        for other in self.entityManager.entities:
            if self.collision(other, extraR):
                collisions.append(other)
        return collisions

    def moveUp(self, speed, deltaTime):
        self.ay = -speed * self.speedMultiple * deltaTime
    def moveDown(self, speed, deltaTime):
        self.ay = speed * self.speedMultiple * deltaTime
    def moveRight(self, speed, deltaTime):
        self.ax = speed * self.speedMultiple * deltaTime
    def moveLeft(self, speed, deltaTime):
        self.ax = -speed * self.speedMultiple * deltaTime

    def moveToDestination(self, deltaTime : float, multiple : float = 1.0):
        if self.destination != None:
            distance, nx, ny = self.getDirection(self.destination[0], self.destination[1])
            self.moveRight(nx * self.speed * multiple, deltaTime)
            self.moveDown(ny * self.speed * multiple, deltaTime)
    
    def damaged(self, damage, stiffTime):
        if not self.invincible:
            self.addBuff("invincible", 0, 0.2)
            self.addBuff("stiff", 0, stiffTime)
            if self.health > 0:
                self.health -= damage
            elif self.canRespawn:
                self.lastTime = self.originalLastTime
                self.canRespawn = False
            return True
        else:
            return False

    def heal(self, heal):
        if self.health < self.maxHealth:
            self.soundManager.playSound("heal")
            self.health += heal
            if self.health > self.maxHealth:
                self.health = self.maxHealth

    def damageOther(self, other, stiffTime):
        if self.health > 0 and other.team != self.team and not self.stiff and other.damaged(self.damage, stiffTime * self.mass / other.mass):
            self.soundManager.playSound("collisionHit")
            if isinstance(other, Player):
                self.playEffect("playerDamageCollision", (self.x + other.x) / 2, (self.y + other.y) / 2, None)
                self.playEffect("playerDamageText", (self.x + other.x) / 2, (self.y + other.y) / 2, None)
            else:
                self.playEffect("collision", (self.x + other.x) / 2, (self.y + other.y) / 2, None)
                self.playEffect("collisionText", (self.x + other.x) / 2, (self.y + other.y) / 2, None)

    def dealth(self):
        if self.health <= 0 and self.lastTime <= 0 and not self.canRespawn:
            return True
        return False

    def draw(self, modelW, modelH, screen, zoom):
        screen_size = screen.get_size()
        transparent_surface_size = int(self.r * 2 * zoom)
        transparent_surface = pygame.Surface((transparent_surface_size, transparent_surface_size), pygame.SRCALPHA)
        transparent_surface.fill((0, 0, 0, 0))
        color = self.color
        if self.health <= 0:
            if self.canRespawn:
                color = pygame.Color(self.color.r, self.color.g, self.color.b, 100 + int(155 * (1 - (self.lastTime / self.originalLastTime))))
            else:
                color = pygame.Color(self.color.r, self.color.g, self.color.b, 100)
        pygame.draw.circle(transparent_surface, color, (int(transparent_surface_size / 2), int(transparent_surface_size / 2)), int(self.r * zoom))
        screen.blit(transparent_surface, (int((screen_size[0] - (modelW * zoom) - transparent_surface_size) / 2 + (self.x * zoom)), int((screen_size[1] - (modelH * zoom) - transparent_surface_size) / 2 + (self.y * zoom))))

    def tick(self, deltaTime):
        self.buffs.tick(self, deltaTime)
        if self.health > 0:
            if not self.stiff and self.behaviorNode != None:
                self.behaviorNode.tick(self, deltaTime)
        else:
            self.lastTime -= deltaTime
            if self.canRespawn and self.lastTime < 0:
                self.lastTime = self.originalLastTime
                self.heal(math.ceil(self.maxHealth / 4))

class Player(Entity):
    def __init__(self, entityManager, effectManager : EffectManager.EffectManager, soundManager : SoundManager.SoundManager, id : int, name : str, team : int, health : int, r : float,
    speed : float, sprintSpeedMultiple : float, damage : int, knockBack : float, mass : float, color, lastTime : float):
        super().__init__(entityManager, effectManager, soundManager, id, name, team, health, r, speed, sprintSpeedMultiple, damage, knockBack, mass, color, lastTime)
        self.lastKeyX = "a"
        self.lastKeyY = "w"
        self.DefaultSprintCooldown = 0.5
        self.sprintCooldown = 0.0
        self.DefaultSprintingTime = 0.3
        self.sprintingTime = 0.0
    
    def sprint(self, speed, deltaTime):
        self.soundManager.playSound("sprint")
        self.addBuff("invincible", 0, self.DefaultSprintingTime)
        self.sprintingTime = self.DefaultSprintingTime
        self.sprintCooldown = self.DefaultSprintCooldown
        v = speed * deltaTime
        if(self.lastKeyX == "a"):
            if self.vx > 0:
                self.vx = 0
            self.moveLeft(speed, deltaTime)
        elif(self.lastKeyX == "d"):
            if self.vx < 0:
                self.vx = 0
            self.moveRight(speed, deltaTime)
        if(self.lastKeyY == "w"):
            if self.vy > 0:
                self.vy = 0
            self.moveUp(speed, deltaTime)
        elif(self.lastKeyY == "s"):
            if self.vy < 0:
                self.vy = 0
            self.moveDown(speed, deltaTime)

    def keyEvent(self, Keys, deltaTime):
        self.lastKeyX = ""
        self.lastKeyY = ""
        for key, on in Keys:
            if not on:
                continue
            if key == "a":
                self.lastKeyX = "a"
                self.moveLeft(self.speed, deltaTime)
            elif key == "d":
                self.lastKeyX = "d"
                self.moveRight(self.speed, deltaTime)
            elif key == "w":
                self.lastKeyY = "w"
                self.moveUp(self.speed, deltaTime)
            elif key == "s":
                self.lastKeyY = "s"
                self.moveDown(self.speed, deltaTime)
            elif key == "space":
                if self.sprintCooldown == 0:
                    self.sprint(self.speed * self.sprintSpeedMultiple, deltaTime)

    def damageOther(self, other, stiffTime):
        if self.sprintingTime > 0:
            super().damageOther(other, 0.2)

    def tick(self, deltaTime, Keys):
        if self.health > 0 and not self.stiff:
            self.keyEvent(Keys, deltaTime)
            if self.sprintCooldown <= 0:
                self.sprintCooldown = 0
            else:
                self.sprintCooldown -= deltaTime
            if self.sprintingTime <= 0:
                self.sprintingTime = 0
            else:
                self.sprintingTime -= deltaTime
        super().tick(deltaTime)