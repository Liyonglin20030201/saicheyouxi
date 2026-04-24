"""
轮胎磨损模拟模块
针对软胎、中性胎和硬胎三种配方分别建立磨损曲线
"""
from dataclasses import dataclass
from typing import Dict, List, Optional
from enum import Enum

from src.models.car import Car
from src.models.weather import Weather
from config.settings import (
    TIRE_TYPES,
    TIRE_NAMES,
    TIRE_WEAR_RATES,
    TIRE_WEAR_THRESHOLD
)


class TireCondition(Enum):
    NEW = "new"
    GOOD = "good"
    WORN = "worn"
    DANGEROUS = "dangerous"


@dataclass
class TireWearState:
    tire_type: str = "medium"
    wear_percentage: float = 1.0
    laps_done: int = 0
    
    def get_condition(self) -> TireCondition:
        if self.wear_percentage >= 0.9:
            return TireCondition.NEW
        elif self.wear_percentage >= 0.7:
            return TireCondition.GOOD
        elif self.wear_percentage >= TIRE_WEAR_THRESHOLD:
            return TireCondition.WORN
        else:
            return TireCondition.DANGEROUS
    
    def get_condition_name(self) -> str:
        condition = self.get_condition()
        names = {
            TireCondition.NEW: "全新",
            TireCondition.GOOD: "良好",
            TireCondition.WORN: "磨损",
            TireCondition.DANGEROUS: "危险",
        }
        return names.get(condition, "未知")
    
    def get_tire_name(self) -> str:
        return TIRE_NAMES.get(self.tire_type, self.tire_type)


class TireWearSimulator:
    def __init__(self, weather: Optional[Weather] = None):
        self.weather = weather or Weather()
        self.tire_wear_curves: Dict[str, List[float]] = self._build_wear_curves()
    
    def _build_wear_curves(self) -> Dict[str, List[float]]:
        curves = {}
        
        curves['soft'] = self._generate_wear_curve(
            base_rate=TIRE_WEAR_RATES['soft'],
            peak_laps=8,
            falloff_laps=15
        )
        
        curves['medium'] = self._generate_wear_curve(
            base_rate=TIRE_WEAR_RATES['medium'],
            peak_laps=15,
            falloff_laps=25
        )
        
        curves['hard'] = self._generate_wear_curve(
            base_rate=TIRE_WEAR_RATES['hard'],
            peak_laps=25,
            falloff_laps=40
        )
        
        return curves
    
    def _generate_wear_curve(self, base_rate: float, peak_laps: int, falloff_laps: int) -> List[float]:
        curve = []
        for lap in range(50):
            if lap < peak_laps:
                rate = base_rate * (0.8 + 0.4 * (lap / peak_laps))
            elif lap < falloff_laps:
                rate = base_rate * (1.0 + 0.3 * ((lap - peak_laps) / (falloff_laps - peak_laps)))
            else:
                rate = base_rate * 1.5
            curve.append(rate)
        return curve
    
    def set_weather(self, weather: Weather) -> None:
        self.weather = weather
    
    def calculate_lap_wear(self, car: Car, lap_number: int, driving_style: str = 'normal') -> float:
        tire_type = car.tire_type
        
        base_wear_rate = TIRE_WEAR_RATES[tire_type]
        
        curve_index = min(lap_number, len(self.tire_wear_curves[tire_type]) - 1)
        curve_multiplier = self.tire_wear_curves[tire_type][curve_index] / TIRE_WEAR_RATES[tire_type]
        
        weather_multiplier = self.weather.get_tire_wear_multiplier()
        
        driving_factors = {
            'aggressive': 1.3,
            'normal': 1.0,
            'conservative': 0.75,
        }
        driving_multiplier = driving_factors.get(driving_style, 1.0)
        
        suspension = car.suspension_hardness
        suspension_multiplier = 1.0 + (suspension - 3) * 0.1
        
        brake_balance = car.brake_balance
        brake_multiplier = 1.0 + abs(brake_balance - 3) * 0.05
        
        total_wear = (
            base_wear_rate *
            curve_multiplier *
            weather_multiplier *
            driving_multiplier *
            suspension_multiplier *
            brake_multiplier
        )
        
        total_wear_percent = total_wear / 100.0
        
        return total_wear_percent
    
    def update_tire_wear(self, car: Car, lap_number: int, driving_style: str = 'normal') -> float:
        wear = self.calculate_lap_wear(car, lap_number, driving_style)
        car.tire_wear = max(0.0, car.tire_wear - wear)
        return car.tire_wear
    
    def get_tire_state(self, car: Car) -> TireWearState:
        return TireWearState(
            tire_type=car.tire_type,
            wear_percentage=car.tire_wear,
            laps_done=0
        )
    
    def get_wear_color(self, wear_percentage: float) -> tuple:
        if wear_percentage >= 0.7:
            return (0, 255, 0)
        elif wear_percentage >= 0.4:
            return (255, 200, 0)
        elif wear_percentage >= TIRE_WEAR_THRESHOLD:
            return (255, 100, 0)
        else:
            return (255, 0, 0)
    
    def predict_remaining_laps(self, car: Car, current_lap: int) -> int:
        if car.tire_wear <= TIRE_WEAR_THRESHOLD:
            return 0
        
        estimated_wear_per_lap = self.calculate_lap_wear(car, current_lap, 'normal')
        
        if estimated_wear_per_lap <= 0:
            return 99
        
        remaining = (car.tire_wear - TIRE_WEAR_THRESHOLD) / estimated_wear_per_lap
        return int(max(0, remaining))
    
    def get_tire_comparison(self) -> Dict:
        return {
            'soft': {
                'name': TIRE_NAMES['soft'],
                'base_wear_rate': TIRE_WEAR_RATES['soft'],
                'peak_laps': 8,
                'falloff_laps': 15,
                'description': '最快但磨损最快，适合短距离冲刺'
            },
            'medium': {
                'name': TIRE_NAMES['medium'],
                'base_wear_rate': TIRE_WEAR_RATES['medium'],
                'peak_laps': 15,
                'falloff_laps': 25,
                'description': '平衡型轮胎，性能和耐久性兼顾'
            },
            'hard': {
                'name': TIRE_NAMES['hard'],
                'base_wear_rate': TIRE_WEAR_RATES['hard'],
                'peak_laps': 25,
                'falloff_laps': 40,
                'description': '最耐用但性能一般，适合长距离比赛'
            }
        }
    
    def change_tires(self, car: Car, new_tire_type: str) -> bool:
        if new_tire_type not in TIRE_TYPES:
            return False
        
        car.tire_type = new_tire_type
        car.tire_wear = 1.0
        return True
