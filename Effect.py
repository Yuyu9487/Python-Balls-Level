import pygame
import math

class Effect:
    def __init__(self, duration : float, effectType : str, value : float = 0.0, color = pygame.Color(255,255,255,255), text = "", valueGardient : str = "", colorGardient : str = ""):
        self.x = 0
        self.y = 0
        self.entity = None
        self.other = None
        self.duration = duration
        self.effectType = effectType
        self.originalValue = value
        self.originalColor = color
        self.text = text
        self.valueGardient = valueGardient
        self.colorGardient = colorGardient

        self.remainingDuration = duration
        self.value = value
        self.color = color
        self.defaultSurface = pygame.Surface((0, 0))

    def setPosition(self, x, y):
        self.x = x
        self.y = y

    def setEntityOther(self, entity, other):
        self.entity = entity
        self.other = other
    
    def drawRipple(self, zoom, deltaTime):
        value = int(self.value * zoom)
        originalValue = int(self.originalValue * zoom)
        x, y = self.x * zoom - value, self.y * zoom - value
        transparent_surface = pygame.Surface((value * 2, value * 2), pygame.SRCALPHA)
        pygame.draw.circle(transparent_surface, self.color, (value, value), value, (originalValue - value))
        return transparent_surface, x, y

    def drawText(self, zoom, deltaTime):
        value = int(self.value * zoom)
        x, y = self.x * zoom - value, self.y * zoom - value
        myFont = pygame.font.SysFont("rogfonts", value)
        textSurface = myFont.render(self.text, True, self.color)
        return textSurface, x, y

    def drawShield(self, zoom, deltaTime):
        value = int(self.value * zoom)
        x, y = self.x * zoom - value, self.y * zoom - value
        return textSurface, x, y

    def drawOutwardArrow(self, zoom, deltaTime):
        if self.entity != None:
            start_x, start_y = self.entity.x * zoom, self.entity.y * zoom
            if self.other != None:
                if isinstance(self.other, tuple):
                    end_x, end_y = self.other[0] * zoom, self.other[1] * zoom
                else:
                    end_x, end_y = self.other.x * zoom, self.other.y * zoom
            else:
                end_x, end_y = self.x * zoom, self.y * zoom

            dx = end_x - start_x
            dy = end_y - start_y
            distance = math.sqrt(dx**2 + dy**2)

            if distance < 10:
                return
            nx = dx / distance
            ny = dy / distance
            duration = (1 - (self.remainingDuration / self.duration))
            arrow_length = distance / 4 * duration
            start_x = start_x + self.entity.r * nx * 1.5 * zoom
            start_y = start_y + self.entity.r * ny * 1.5 * zoom

            # 计算箭头的终点
            end_x = start_x + nx * arrow_length
            end_y = start_y + ny * arrow_length
            
            value = self.value * zoom
            originalValue = self.originalValue * zoom
            arrow_head_length = (originalValue + value) * 2  # 箭头头部的长度
            off_position = arrow_head_length / 1.5
            transparent_surface_size = [0, 0]

            # 求绘制的坐标
            x, y = 0, 0
            if start_x < end_x:
                x = start_x - off_position
            else:
                x = end_x - off_position
            if start_y < end_y:
                y = start_y - off_position
            else:
                y = end_y - off_position

            if start_x < end_x:
                end_x = end_x - start_x + off_position
                start_x = off_position
                transparent_surface_size[0] = int(end_x + off_position)
            else:
                start_x = start_x - end_x + off_position
                end_x = off_position
                transparent_surface_size[0] = int(start_x + off_position)
            if start_y < end_y:
                end_y = end_y - start_y + off_position
                start_y = off_position
                transparent_surface_size[1] = int(end_y + off_position)
            else:
                start_y = start_y - end_y + off_position
                end_y = off_position
                transparent_surface_size[1] = int(start_y + off_position)

            # 绘制箭头的两侧（小三角形）
            arrow_head_angle = math.radians(30)  # 箭头头部的角度
            arrow_end_x = end_x + (nx * arrow_head_length / 1.5)
            arrow_end_y = end_y + (ny * arrow_head_length / 1.5)

            # 计算箭头左侧点
            left_angle = math.atan2(dy, dx) + arrow_head_angle
            left_x = arrow_end_x - arrow_head_length * math.cos(left_angle)
            left_y = arrow_end_y - arrow_head_length * math.sin(left_angle)

            # 计算箭头右侧点
            right_angle = math.atan2(dy, dx) - arrow_head_angle
            right_x = arrow_end_x - arrow_head_length * math.cos(right_angle)
            right_y = arrow_end_y - arrow_head_length * math.sin(right_angle)

            # 绘制
            transparent_surface = pygame.Surface(transparent_surface_size, pygame.SRCALPHA)
            # transparent_surface.fill((255, 0, 255, 200))
            pygame.draw.line(transparent_surface, self.color, (start_x, start_y), (end_x, end_y), int(originalValue + value))
            pygame.draw.polygon(transparent_surface, self.color, [(arrow_end_x, arrow_end_y), (left_x, left_y), (right_x, right_y)])
            return transparent_surface, x, y
        return self.defaultSurface, 0, 0
    
    def tick(self, modelW, modelH, screen, zoom, deltaTime):
        if self.remainingDuration > 0:
            self.remainingDuration -= deltaTime
            match self.valueGardient:
                case "lower":
                    self.value = self.originalValue * (self.remainingDuration / self.duration)
                case "upper":
                    self.value = self.originalValue * (1 - (self.remainingDuration / self.duration))
                case _:
                    self.value = self.originalValue
            match self.colorGardient:
                case "lower":
                    self.color = pygame.Color(self.originalColor.r, self.originalColor.g, self.originalColor.b, int(self.originalColor.a * (self.remainingDuration / self.duration)))
                case "upper":
                    self.color = pygame.Color(self.originalColor.r, self.originalColor.g, self.originalColor.b, int(self.originalColor.a * (1 - (self.remainingDuration / self.duration))))
                case _:
                    self.color = self.originalColor
            screen_size = screen.get_size()
            transparent_surface, x, y = self.defaultSurface, 0, 0
            match self.effectType:
                case "ripple": 
                    transparent_surface, x, y = self.drawRipple(zoom, deltaTime)
                case "text":
                    transparent_surface, x, y = self.drawText(zoom, deltaTime)
                case "outwardArrow":
                    transparent_surface, x, y = self.drawOutwardArrow(zoom, deltaTime)
            screen.blit(transparent_surface, (int((screen_size[0] - (modelW * zoom)) / 2 + x), int((screen_size[1] - (modelH * zoom)) / 2 + y)))
            