"""
游戏配置参数
"""

SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 800
FPS = 60

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
GRAY = (128, 128, 128)
DARK_GRAY = (64, 64, 64)
LIGHT_GRAY = (192, 192, 192)
ORANGE = (255, 165, 0)
BROWN = (139, 69, 19)
GREEN_GRASS = (34, 139, 34)

PARAMETER_LEVELS = 5

ENGINE_HP_BASE = {1: 400, 2: 475, 3: 550, 4: 625, 5: 700}
GEAR_RATIO_EFFECT = {1: 0.85, 2: 0.92, 3: 1.0, 4: 1.08, 5: 1.15}
SUSPENSION_HARDNESS_EFFECT = {1: 0.85, 2: 0.92, 3: 1.0, 4: 1.08, 5: 1.15}
AERO_DOWNFORCE_EFFECT = {1: 0.85, 2: 0.92, 3: 1.0, 4: 1.08, 5: 1.15}
BRAKE_BALANCE_EFFECT = {1: 0.9, 2: 0.95, 3: 1.0, 4: 0.95, 5: 0.9}

WEATHER_TYPES = ['sunny', 'rainy', 'foggy', 'hot']
WEATHER_NAMES = {
    'sunny': '晴天',
    'rainy': '雨天',
    'foggy': '雾天',
    'hot': '高温'
}

TRACK_SURFACE_TYPES = ['asphalt', 'wet_grass', 'gravel']
TRACK_SURFACE_NAMES = {
    'asphalt': '沥青赛道',
    'wet_grass': '湿滑草地',
    'gravel': '沙石路面'
}

TIRE_TYPES = ['soft', 'medium', 'hard']
TIRE_NAMES = {
    'soft': '软胎',
    'medium': '中性胎',
    'hard': '硬胎'
}

TIRE_WEAR_RATES = {
    'soft': 2.5,
    'medium': 1.5,
    'hard': 0.8
}

TIRE_WEAR_THRESHOLD = 0.3

FUEL_CONSUMPTION_BASE = 2.5
FUEL_WEIGHT_PENALTY = 0.005

GAME_MODES = ['practice', 'qualifying', 'race']
GAME_MODE_NAMES = {
    'practice': '练习赛',
    'qualifying': '排位赛',
    'race': '正赛'
}

DATA_FILES = {
    'track_records': 'track_records.pkl',
    'parts_inventory': 'parts_inventory.pkl',
    'championship': 'championship.pkl'
}

DEFAULT_PARTS = [
    {'id': 'engine_1', 'name': '基础引擎', 'type': 'engine', 'hp_bonus': 0, 'durability': 100, 'max_durability': 100},
    {'id': 'engine_2', 'name': '强化引擎', 'type': 'engine', 'hp_bonus': 50, 'durability': 100, 'max_durability': 100},
    {'id': 'gearbox_1', 'name': '标准变速箱', 'type': 'gearbox', 'ratio_bonus': 1.0, 'durability': 100, 'max_durability': 100},
    {'id': 'suspension_1', 'name': '标准悬挂', 'type': 'suspension', 'handling_bonus': 1.0, 'durability': 100, 'max_durability': 100},
    {'id': 'aero_1', 'name': '基础空气动力学套件', 'type': 'aero', 'downforce_bonus': 1.0, 'durability': 100, 'max_durability': 100},
]

DEFAULT_TEAMS = [
    {'id': 1, 'name': '闪电车队', 'points': 0, 'wins': 0},
    {'id': 2, 'name': '暴风车队', 'points': 0, 'wins': 0},
    {'id': 3, 'name': '烈焰车队', 'points': 0, 'wins': 0},
    {'id': 4, 'name': '冰霜车队', 'points': 0, 'wins': 0},
]

POINTS_SYSTEM = [25, 18, 15, 12, 10, 8, 6, 4, 2, 1]
