"""
赛车性能参数调整模块
允许玩家在比赛前修改引擎马力、变速箱齿比、悬挂硬度、空气动力学下压力和刹车平衡
"""
from dataclasses import dataclass
from typing import Dict, List, Optional
from enum import Enum

from src.models.car import Car
from config.settings import (
    PARAMETER_LEVELS,
    ENGINE_HP_BASE,
    GEAR_RATIO_EFFECT,
    SUSPENSION_HARDNESS_EFFECT,
    AERO_DOWNFORCE_EFFECT,
    BRAKE_BALANCE_EFFECT,
    TIRE_TYPES, TIRE_NAMES
)


class ParameterType(Enum):
    ENGINE_HP = "engine_hp"
    GEAR_RATIO = "gear_ratio"
    SUSPENSION_HARDNESS = "suspension_hardness"
    AERO_DOWNFORCE = "aero_downforce"
    BRAKE_BALANCE = "brake_balance"


PARAMETER_NAMES = {
    ParameterType.ENGINE_HP: "引擎马力",
    ParameterType.GEAR_RATIO: "变速箱齿比",
    ParameterType.SUSPENSION_HARDNESS: "悬挂硬度",
    ParameterType.AERO_DOWNFORCE: "空气动力学下压力",
    ParameterType.BRAKE_BALANCE: "刹车平衡",
}

PARAMETER_DESCRIPTIONS = {
    ParameterType.ENGINE_HP: "等级越高，马力越大，极速越高，但燃油消耗增加",
    ParameterType.GEAR_RATIO: "低等级偏向加速，高等级偏向极速",
    ParameterType.SUSPENSION_HARDNESS: "硬悬挂适合平滑赛道，软悬挂适合颠簸路面",
    ParameterType.AERO_DOWNFORCE: "高下压力提升弯道稳定性，但增加空气阻力",
    ParameterType.BRAKE_BALANCE: "调节前后刹车力分配，影响入弯稳定性",
}


@dataclass
class ParameterInfo:
    param_type: ParameterType
    current_level: int
    min_level: int = 1
    max_level: int = PARAMETER_LEVELS
    
    def get_level_name(self, level: int) -> str:
        names = {
            1: "1级 (最低)",
            2: "2级",
            3: "3级 (标准)",
            4: "4级",
            5: "5级 (最高)",
        }
        return names.get(level, f"{level}级")
    
    def can_increase(self) -> bool:
        return self.current_level < self.max_level
    
    def can_decrease(self) -> bool:
        return self.current_level > self.min_level
    
    def increase(self) -> bool:
        if self.can_increase():
            self.current_level += 1
            return True
        return False
    
    def decrease(self) -> bool:
        if self.can_decrease():
            self.current_level -= 1
            return True
        return False


class SetupManager:
    def __init__(self, car: Car):
        self.car = car
        self.parameters: Dict[ParameterType, ParameterInfo] = {}
        self._init_parameters()
        self.original_setup: Optional[Dict] = None
    
    def _init_parameters(self) -> None:
        self.parameters[ParameterType.ENGINE_HP] = ParameterInfo(
            param_type=ParameterType.ENGINE_HP,
            current_level=self.car.engine_hp
        )
        self.parameters[ParameterType.GEAR_RATIO] = ParameterInfo(
            param_type=ParameterType.GEAR_RATIO,
            current_level=self.car.gear_ratio
        )
        self.parameters[ParameterType.SUSPENSION_HARDNESS] = ParameterInfo(
            param_type=ParameterType.SUSPENSION_HARDNESS,
            current_level=self.car.suspension_hardness
        )
        self.parameters[ParameterType.AERO_DOWNFORCE] = ParameterInfo(
            param_type=ParameterType.AERO_DOWNFORCE,
            current_level=self.car.aero_downforce
        )
        self.parameters[ParameterType.BRAKE_BALANCE] = ParameterInfo(
            param_type=ParameterType.BRAKE_BALANCE,
            current_level=self.car.brake_balance
        )
    
    def save_current_setup(self) -> None:
        self.original_setup = {
            'engine_hp': self.car.engine_hp,
            'gear_ratio': self.car.gear_ratio,
            'suspension_hardness': self.car.suspension_hardness,
            'aero_downforce': self.car.aero_downforce,
            'brake_balance': self.car.brake_balance,
        }
    
    def restore_setup(self) -> None:
        if self.original_setup is None:
            return
        
        self.set_parameter(ParameterType.ENGINE_HP, self.original_setup['engine_hp'])
        self.set_parameter(ParameterType.GEAR_RATIO, self.original_setup['gear_ratio'])
        self.set_parameter(ParameterType.SUSPENSION_HARDNESS, self.original_setup['suspension_hardness'])
        self.set_parameter(ParameterType.AERO_DOWNFORCE, self.original_setup['aero_downforce'])
        self.set_parameter(ParameterType.BRAKE_BALANCE, self.original_setup['brake_balance'])
    
    def get_parameter(self, param_type: ParameterType) -> ParameterInfo:
        return self.parameters[param_type]
    
    def set_parameter(self, param_type: ParameterType, level: int) -> bool:
        param = self.parameters.get(param_type)
        if param is None:
            return False
        
        if param.min_level <= level <= param.max_level:
            param.current_level = level
            self._apply_to_car(param_type, level)
            return True
        return False
    
    def _apply_to_car(self, param_type: ParameterType, level: int) -> None:
        if param_type == ParameterType.ENGINE_HP:
            self.car.engine_hp = level
        elif param_type == ParameterType.GEAR_RATIO:
            self.car.gear_ratio = level
        elif param_type == ParameterType.SUSPENSION_HARDNESS:
            self.car.suspension_hardness = level
        elif param_type == ParameterType.AERO_DOWNFORCE:
            self.car.aero_downforce = level
        elif param_type == ParameterType.BRAKE_BALANCE:
            self.car.brake_balance = level
    
    def increase_parameter(self, param_type: ParameterType) -> bool:
        param = self.parameters.get(param_type)
        if param and param.increase():
            self._apply_to_car(param_type, param.current_level)
            return True
        return False
    
    def decrease_parameter(self, param_type: ParameterType) -> bool:
        param = self.parameters.get(param_type)
        if param and param.decrease():
            self._apply_to_car(param_type, param.current_level)
            return True
        return False
    
    def get_effective_stats(self) -> Dict[str, float]:
        return {
            'effective_hp': self.car.get_effective_hp(),
            'max_speed': self.car.get_max_speed(),
            'acceleration': self.car.get_acceleration_rate(),
            'cornering_stability': self.car.get_cornering_stability(),
        }
    
    def get_tire_options(self) -> List[str]:
        return TIRE_TYPES
    
    def get_current_tire_name(self) -> str:
        return TIRE_NAMES.get(self.car.tire_type, self.car.tire_type)
    
    def set_tire_type(self, tire_type: str) -> bool:
        if tire_type in TIRE_TYPES:
            self.car.tire_type = tire_type
            self.car.tire_wear = 1.0
            return True
        return False
    
    def get_fuel_options(self) -> List[int]:
        return [20, 40, 60, 80, 100]
    
    def set_fuel_load(self, fuel_amount: float) -> bool:
        if 0 <= fuel_amount <= self.car.max_fuel:
            self.car.fuel = fuel_amount
            return True
        return False
    
    def get_setup_summary(self) -> str:
        stats = self.get_effective_stats()
        summary = "=== 当前调校设置 ===\n"
        
        for param_type, param in self.parameters.items():
            name = PARAMETER_NAMES[param_type]
            summary += f"{name}: {param.get_level_name(param.current_level)}\n"
        
        summary += f"\n轮胎类型: {self.get_current_tire_name()}\n"
        summary += f"载油量: {self.car.fuel:.1f} 升\n"
        
        summary += "\n=== 性能预估 ===\n"
        summary += f"有效马力: {stats['effective_hp']:.0f} HP\n"
        summary += f"最高速度: {stats['max_speed']:.1f} km/h\n"
        summary += f"加速性能: {stats['acceleration']:.2f} m/s²\n"
        summary += f"弯道稳定性: {stats['cornering_stability']:.2f}\n"
        
        return summary
