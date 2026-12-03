import math
import copy
class BehaviorNode:
    def __init__(self):
        self.children = []

    def __repr__(self):
        return f"AINode({self.name})"

    def add_child(self, child_node):
        self.children.append(copy.deepcopy(child_node))

    def tick(self, entity, deltaTime):
        for child in self.children:
            if child.tick(entity, deltaTime):
                return True
        return False

class trueLoopNode(BehaviorNode):
    def __init__(self):
        super().__init__()

    def tick(self, entity, deltaTime):
        bool = True
        for child in self.children:
            bool = child.tick(entity, deltaTime)
        return True

class falseLoopNode(BehaviorNode):
    def __init__(self):
        super().__init__()

    def tick(self, entity, deltaTime):
        bool = False
        for child in self.children:
            bool = child.tick(entity, deltaTime)
        return False

class progressiveNode(BehaviorNode):
    def __init__(self):
        super().__init__()
        self.progress = 0

    def tick(self, entity, deltaTime):
        for i in range(self.progress, len(self.children)):
            if self.children[i].tick(entity, deltaTime):
                self.progress += 1
                if self.progress >= len(self.children):
                    self.progress = 0
                    return True
            else:
                return False
        return False

class TimeCountDownNode(BehaviorNode):
    def __init__(self):
        super().__init__()

    def setTime(self, time : float):
        self.originalTime = time
        self.time = time

    def tick(self, entity, deltaTime : float):
        if self.time > 0:
            self.time -= deltaTime
            return False
        else:
            self.time = self.originalTime
        return True

class DistanceCountDownNode(BehaviorNode):
    def __init__(self):
        super().__init__()

    def setDistance(self, distance : float):
        self.originalDistance = distance
        self.distance = distance

    def tick(self, entity, deltaTime):
        if self.distance > 0:
            self.distance -= math.sqrt(entity.vx**2 + entity.vy**2)
            return False
        else:
            self.distance = self.originalDistance
        return True

class DestinationDistanceCountDownNode(BehaviorNode):
    def __init__(self):
        super().__init__()
        self.distance = 0
        self.reseted = False

    def tick(self, entity, deltaTime):
        if not self.reseted:
            destinationDestance = math.sqrt((entity.x - entity.destination[0])**2 + (entity.y - entity.destination[1])**2)
            self.distance = destinationDestance
            self.reseted = True
        if self.distance > 0:
            self.distance -= math.sqrt(entity.vx**2 + entity.vy**2)
            return False
        else:
            self.reseted = False
        return True

class SetDestinationNode(BehaviorNode):
    def __init__(self):
        super().__init__()

    def tick(self, entity, deltaTime):
        if entity.target != None:
            entity.destination = (entity.target.x, entity.target.y)
            return True
        return False

class MoveActionNode(BehaviorNode):
    def __init__(self, multiple : float = 1.0):
        super().__init__()
        self.multiple = multiple

    def tick(self, entity, deltaTime):
        entity.moveToDestination(deltaTime, self.multiple)
        return True

class SprintActionNode(BehaviorNode):
    def __init__(self, multiple : float = 1.0):
        super().__init__()
        self.multiple = multiple

    def tick(self, entity, deltaTime):
        entity.moveToDestination(deltaTime, entity.sprintSpeedMultiple * self.multiple)
        return True

class SprintWithDistanceActionNode(BehaviorNode):
    def __init__(self):
        super().__init__()

    def tick(self, entity, deltaTime):
        destinationDestance = math.sqrt((entity.x - entity.destination[0])**2 + (entity.y - entity.destination[1])**2)
        entity.moveToDestination(deltaTime, entity.sprintSpeedMultiple * math.sqrt(destinationDestance))
        return True

class buffOtherAuraActionNode(BehaviorNode):
    def __init__(self, r : float = 0.0, buffType : str = None, value : float = 1.0, duration : float = 1.0, sameTeam : bool = True):
        super().__init__()
        self.r = r
        self.buffType = buffType
        self.value = value
        self.duration = duration
        self.sameTeam = sameTeam

    def tick(self, entity, deltaTime):
        entities = entity.entitiesCollision(deltaTime, self.r)
        for e in entities:
            if e == entity:
                continue
            if self.sameTeam:
                if entity.team == e.team:
                    e.addBuff(self.buffType, self.value, self.duration)
            else:
                if entity.team != e.team:
                    e.addBuff(self.buffType, self.value, self.duration)
        return True

class SpawnEntityActionNode(BehaviorNode):
    def __init__(self, entityID : int = 0):
        super().__init__()
        self.entityID = entityID

    def tick(self, entity, deltaTime):
        entity.entityManager.addEntity(self.entityID, entity.x, entity.y)
        return True

class playSoundActionNode(BehaviorNode):
    def __init__(self, soundName : str=None):
        super().__init__()
        self.soundName = soundName

    def tick(self, entity, deltaTime):
        if self.soundName != None:
            entity.playSound(self.soundName)
            return True
        return False

class effectActionNode(BehaviorNode):
    def __init__(self, effectName : str=None):
        super().__init__()
        self.effectName = effectName

    def tick(self, entity, deltaTime):
        if self.effectName != None:
            entity.playEffect(self.effectName, entity.x, entity.y, entity.target)
            return True
        return False

def loadBehaviorNode(data, path):
    if "type" in data:
        match data["type"]:
            case "base":
                node = BehaviorNode()
                if "children" in data:
                    for child in data["children"]:
                        node.add_child(loadBehaviorNode(child, path))
                return node
            case "trueLoop":
                node = trueLoopNode()
                if "children" in data:
                    for child in data["children"]:
                        node.add_child(loadBehaviorNode(child, path))
                return node
            case "falseLoop":
                node = falseLoopNode()
                if "children" in data:
                    for child in data["children"]:
                        node.add_child(loadBehaviorNode(child, path))
                return node
            case "progressive":
                node = progressiveNode()
                if "children" in data:
                    for child in data["children"]:
                        node.add_child(loadBehaviorNode(child, path))
                return node
            case "timeCountDown":
                node = TimeCountDownNode()
                try:
                    node.setTime(data["time"])
                except:
                    print(f"!!!  --loadBehaviorNode: In {path} Time CountDown Node time not found--  !!!")
                if "children" in data:
                    for child in data["children"]:
                        node.add_child(loadBehaviorNode(child, path))
                return node
            case "distanceCountDown":
                node = DistanceCountDownNode()
                try:
                    node.setDistance(data["distance"])
                except:
                    print(f"!!!  --loadBehaviorNode: In {path} Distance CountDown Node distance not found--  !!!")
                if "children" in data:
                    for child in data["children"]:
                        node.add_child(loadBehaviorNode(child, path))
                return node
            case "destinationDistanceCountDown":
                node = DestinationDistanceCountDownNode()
                if "children" in data:
                    for child in data["children"]:
                        node.add_child(loadBehaviorNode(child, path))
                return node
            case "setDestination":
                node = SetDestinationNode()
                if "children" in data:
                    for child in data["children"]:
                        node.add_child(loadBehaviorNode(child, path))
                return node
            case "moveAction":
                node = MoveActionNode()
                try:
                    node.multiple = data["multiple"]
                except:
                    print(f"!!!  --loadBehaviorNode: In {path} MoveAction Node multiple not found--  !!!")
                if "children" in data:
                    for child in data["children"]:
                        node.add_child(loadBehaviorNode(child, path))
                return node
            case "sprintAction":
                node = SprintActionNode()
                try:
                    node.multiple = data["multiple"]
                except:
                    print(f"!!!  --loadBehaviorNode: In {path} SprintAction Node multiple not found--  !!!")
                if "children" in data:
                    for child in data["children"]:
                        node.add_child(loadBehaviorNode(child, path))
                return node
            case "sprintWithDistanceAction":
                node = SprintWithDistanceActionNode()
                if "children" in data:
                    for child in data["children"]:
                        node.add_child(loadBehaviorNode(child, path))
                return node
            case "buffOtherAuraAction":
                node = buffOtherAuraActionNode()
                try:
                    node.r = data["r"]
                except:
                    print(f"!!!  --loadBehaviorNode: In {path} BuffOtherAuraAction Node r not found--  !!!")
                try:
                    node.buffType = data["buffType"]
                except:
                    print(f"!!!  --loadBehaviorNode: In {path} BuffOtherAuraAction Node buffType not found--  !!!")
                try:
                    node.value = data["value"]
                except:
                    print(f"!!!  --loadBehaviorNode: In {path} BuffOtherAuraAction Node value not found--  !!!")
                try:
                    node.duration = data["duration"]
                except:
                    print(f"!!!  --loadBehaviorNode: In {path} BuffOtherAuraAction Node duration not found--  !!!")
                try:
                    node.sameTeam = data["sameTeam"]
                except:
                    print(f"!!!  --loadBehaviorNode: In {path} BuffOtherAuraAction Node sameTeam not found--  !!!")
                if "children" in data:
                    for child in data["children"]:
                        node.add_child(loadBehaviorNode(child, path))
                return node
            case "spawnEntityActionNode":
                node = SpawnEntityActionNode()
                try:
                    node.entityID = data["EntityID"]
                except:
                    print(f"!!!  --loadBehaviorNode: In {path} SpawnEntityAction Node entityID not found--  !!!")
                if "children" in data:
                    for child in data["children"]:
                        node.add_child(loadBehaviorNode(child, path))
                return node
            case "playSoundAction":
                node = playSoundActionNode()
                try:
                    node.soundName = data["soundName"]
                except:
                    print(f"!!!  --loadBehaviorNode: In {path} PlaySoundAction Node soundName not found--  !!!")
                if "children" in data:
                    for child in data["children"]:
                        node.add_child(loadBehaviorNode(child, path))
                return node
            case "effectAction":
                node = effectActionNode()
                try:
                    node.effectName = data["effectName"]
                except:
                    print(f"!!!  --loadBehaviorNode: In {path} EffectAction Node effectName not found--  !!!")
                if "children" in data:
                    for child in data["children"]:
                        node.add_child(loadBehaviorNode(child, path))
                return node
    else:
        print(f"!!!  --loadBehaviorNode: In {path} Node type not found-- !!!")
    return None