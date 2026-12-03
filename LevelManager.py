import json
import EntityManager

class Wave:
    def __init__(self, id, name, enemies):
        self.id = id
        self.name = name
        self.enemies = enemies

class Level:
    def __init__(self, name, description, background, width, height, walls, waves):
        self.name = name
        self.description = description
        self.background = background
        self.width = width
        self.height = height
        self.walls = walls
        self.waves = waves

class LevelManager:
    def __init__(self):
        self.levels = []
        self.currentLevel = 0
        self.currentWave = -1
        self.modelW, self.modelH = 100, 100

    def reset(self):
        self.currentLevel = 0
        self.currentWave = -1

    def loadLevels(self, path = "level/levels.json"):
        levelsPath = []
        with open(path, 'r') as file:
            data = json.load(file)
            for level in data["levels"]:
                levelPath = level["path"]
                levelsPath.append(levelPath)
        file.close()
        for levelPath in levelsPath:
            with open(levelPath, 'r') as file:
                data = json.load(file)
                if "name" in data:
                    name = data.get("name", "none")
                if "description" in data:
                    description = data.get("description", "none")
                if "background" in data:
                    background = data.get("background", "none")
                if "width" in data:
                    width = data.get("width", 100)
                if "height" in data:
                    height = data.get("height", 100)
                if "walls" in data:
                    walls = data.get("walls", [])
                if "waves" in data:
                    waves = data.get("waves", None)
                    waves = [Wave(wave["id"], wave["name"], wave["enemies"]) for wave in waves]
                self.levels.append(Level(name, description, background, width, height, walls, waves))
            file.close()

    def nextWave(self, soundManager):
        soundManager.playSound("nextLevel")
        if self.currentWave < len(self.levels[self.currentLevel].waves) - 1:
            self.currentWave += 1
        else:
            self.currentWave = 0
            if self.currentLevel < len(self.levels) - 1:
                self.currentLevel += 1
                self.modelH = self.getCurrentLevel().height
                self.modelW = self.getCurrentLevel().width
            else:
                return True
        return False

    def getCurrentEnemies(self):
        return self.levels[self.currentLevel].waves[self.currentWave].enemies

    def getCurrentLevel(self):
        return self.levels[self.currentLevel]

    def getCurrentWave(self):
        return self.levels[self.currentLevel].waves[self.currentWave]
