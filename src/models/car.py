"""
赛车数据模型
"""
from dataclasses import dataclass, field
from typing import Dict, Any
import copy

from config.settings import (
    ENGINE_HP_BASE, GEAR_RATIO_EFFECT, 
    SUSPENSION_HARDNESS_EFFECT, AERO_DOWNFORCE_EFFECT,
    BRAKE_BALANCE_EFFECT, TIRE_TYPES, TIRE_WEAR_RATES
)


@dataclass
class Car:
    id: int = 1
    name: str = "玩家赛车"
    color: tuple = (255, 0, 0)
    
    engine_hp: int = 3
    gear_ratio: int = 3
    suspension_hardness: int = 3
    aero_downforce: int = 3
    brake_balance: int = 3
    
    tire_type: str = "medium"
    tire_wear: float = 1.0
    
    fuel: float = 100.0
    max_fuel: float = 100.0
    
    current_speed: float = 0.0
    max_speed: float = 300.0
    acceleration: float = 0.0
    current_gear: int = 1
    max_gears: int = 6
    rpm: float = 0.0
    max_rpm: float = 10000.0
    
    position: tuple = (0.0, 0.0)
    angle: float = 0.0
    velocity: tuple = (0.0, 0.0)
    
    lap_time: float = 0.0
    best_lap_time: float = float('inf')
    current_lap: int = 0
    total_laps: int = 0
    
    collision_penalty: float = 0.0
    
    is_player: bool = True
    
    def get_effective_hp(self) -> float:
        base_hp = ENGINE_HP_BASE[self.engine_hp]
        return base_hp
    
    def get_max_speed(self) -> float:
        hp = self.get_effective_hp()
        gear_effect = GEAR_RATIO_EFFECT[self.gear_ratio]
        base_speed = 200 + (hp - 400) * 0.2
        return base_speed * gear_effect
    
    def get_acceleration_rate(self) -> float:
        hp = self.get_effective_hp()
        gear_effect = GEAR_RATIO_EFFECT[self.gear_ratio]
        base_accel = 8.0 + (hp - 400) * 0.02
        return base_accel / gear_effect
    
    def get_cornering_stability(self) -> float:
        suspension = SUSPENSION_HARDNESS_EFFECT[self.suspension_hardness]
        aero = AERO_DOWNFORCE_EFFECT[self.aero_downforce]
        brake = BRAKE_BALANCE_EFFECT[self.brake_balance]
        return (suspension * 0.35 + aero * 0.45 + brake * 0.2)
    
    def get_tire_wear_rate(self) -> float:
        base_rate = TIRE_WEAR_RATES[self.tire_type]
        suspension = self.suspension_hardness
        return base_rate * (1.0 + (suspension - 3) * 0.1)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'name': self.name,
            'color': self.color,
            'engine_hp': self.engine_hp,
            'gear_ratio': self.gear_ratio,
            'suspension_hardness': self.suspension_hardness,
            'aero_downforce': self.aero_downforce,
            'brake_balance': self.brake_balance,
            'tire_type': self.tire_type,
            'tire_wear': self.tire_wear,
            'fuel': self.fuel,
            'max_fuel': self.max_fuel,
            'is_player': self.is_player,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Car':
        return cls(
            id=data.get('id', 1),
            name=data.get('name', '赛车'),
            color=data.get('color', (255, 0, 0)),
            engine_hp=data.get('engine_hp', 3),
            gear_ratio=data.get('gear_ratio', 3),
            suspension_hardness=data.get('suspension_hardness', 3),
            aero_downforce=data.get('aero_downforce', 3),
            brake_balance=data.get('brake_balance', 3),
            tire_type=data.get('tire_type', 'medium'),
            tire_wear=data.get('tire_wear', 1.0),
            fuel=data.get('fuel', 100.0),
            max_fuel=data.get('max_fuel', 100.0),
            is_player=data.get('is_player', True),
        )
    
    def copy(self) -> 'Car':
        return Car.from_dict(self.to_dict())


@dataclass
class AICar(Car):
    ai_skill: float = 0.7
    aggression: float = 0.5
    
    def __post_init__(self):
        self.is_player = False
