"""
圈速计算模块
根据赛车当前性能参数、轮胎剩余寿命、燃油载重以及赛道天气路况的复合因子，
计算每一圈的完成时间
"""
from dataclasses import dataclass
from typing import Dict, Optional
import math

from src.models.car import Car
from src.models.track import Track
from src.models.weather import Weather
from config.settings import (
    TIRE_WEAR_THRESHOLD,
    FUEL_WEIGHT_PENALTY,
    GAME_MODE_NAMES
)


@dataclass
class LapFactors:
    performance_factor: float = 1.0
    tire_factor: float = 1.0
    fuel_factor: float = 1.0
    weather_factor: float = 1.0
    grip_factor: float = 1.0
    
    def get_total_factor(self) -> float:
        return (
            self.performance_factor *
            self.tire_factor *
            self.fuel_factor *
            self.weather_factor *
            self.grip_factor
        )


class LapTimeCalculator:
    def __init__(self, track: Track, weather: Weather):
        self.track = track
        self.weather = weather
    
    def calculate_performance_factor(self, car: Car) -> float:
        max_speed = car.get_max_speed()
        acceleration = car.get_acceleration_rate()
        cornering = car.get_cornering_stability()
        
        base_max_speed = 250.0
        base_acceleration = 10.0
        base_cornering = 1.0
        
        speed_factor = max_speed / base_max_speed
        accel_factor = base_acceleration / acceleration
        corner_factor = cornering / base_cornering
        
        factor = 1.0 / (0.4 * speed_factor + 0.3 * accel_factor + 0.3 * corner_factor)
        
        return max(0.8, min(1.2, factor))
    
    def calculate_tire_factor(self, car: Car) -> float:
        tire_wear = car.tire_wear
        
        if tire_wear >= 0.7:
            return 1.0
        elif tire_wear >= TIRE_WEAR_THRESHOLD:
            wear_ratio = (tire_wear - TIRE_WEAR_THRESHOLD) / (0.7 - TIRE_WEAR_THRESHOLD)
            return 1.0 + 0.15 * (1.0 - wear_ratio)
        else:
            return 1.15 + 0.35 * (TIRE_WEAR_THRESHOLD - tire_wear) / TIRE_WEAR_THRESHOLD
    
    def calculate_fuel_factor(self, car: Car) -> float:
        fuel_load = car.fuel
        fuel_penalty = fuel_load * FUEL_WEIGHT_PENALTY
        return 1.0 + fuel_penalty
    
    def calculate_weather_factor(self) -> float:
        wear_mult = self.weather.get_tire_wear_multiplier()
        grip_mult = self.weather.get_grip_multiplier()
        
        base_factor = 1.0 / grip_mult
        return max(0.9, min(1.5, base_factor))
    
    def calculate_lap_factors(self, car: Car) -> LapFactors:
        return LapFactors(
            performance_factor=self.calculate_performance_factor(car),
            tire_factor=self.calculate_tire_factor(car),
            fuel_factor=self.calculate_fuel_factor(car),
            weather_factor=self.calculate_weather_factor(),
            grip_factor=self.weather.get_grip_multiplier(),
        )
    
    def calculate_lap_time(self, car: Car, base_lap_time: Optional[float] = None) -> float:
        if base_lap_time is None:
            base_lap_time = self.track.base_lap_time
        
        factors = self.calculate_lap_factors(car)
        total_factor = factors.get_total_factor()
        
        lap_time = base_lap_time * total_factor
        
        lap_time += car.collision_penalty
        car.collision_penalty = 0.0
        
        return max(30.0, lap_time)
    
    def calculate_sector_times(self, car: Car) -> Dict[str, float]:
        factors = self.calculate_lap_factors(car)
        
        straight_factor = factors.performance_factor * factors.fuel_factor * factors.weather_factor
        corner_factor = factors.performance_factor * factors.tire_factor * factors.grip_factor
        
        total_lap = self.calculate_lap_time(car)
        
        straight_ratio = 0.55
        corner_ratio = 0.45
        
        sector1 = total_lap * 0.35 * (straight_ratio * straight_factor + corner_ratio * corner_factor)
        sector2 = total_lap * 0.35 * (straight_ratio * straight_factor + corner_ratio * corner_factor)
        sector3 = total_lap * 0.30 * (straight_ratio * straight_factor + corner_ratio * corner_factor)
        
        return {
            'sector1': sector1,
            'sector2': sector2,
            'sector3': sector3,
            'total': total_lap,
        }
    
    def estimate_race_pace(self, car: Car, fuel_strategy: Dict[int, float]) -> Dict[int, float]:
        lap_times = {}
        
        for lap, fuel_level in fuel_strategy.items():
            temp_car = car.copy()
            temp_car.fuel = fuel_level
            
            lap_times[lap] = self.calculate_lap_time(temp_car)
        
        return lap_times
    
    def format_lap_time(self, lap_time: float) -> str:
        minutes = int(lap_time // 60)
        seconds = int(lap_time % 60)
        milliseconds = int((lap_time * 1000) % 1000)
        
        return f"{minutes}:{seconds:02d}.{milliseconds:03d}"
    
    def get_lap_time_comparison(self, car1: Car, car2: Car) -> Dict:
        time1 = self.calculate_lap_time(car1)
        time2 = self.calculate_lap_time(car2)
        
        diff = time1 - time2
        
        factors1 = self.calculate_lap_factors(car1)
        factors2 = self.calculate_lap_factors(car2)
        
        return {
            'time1': time1,
            'time2': time2,
            'difference': diff,
            'factor_breakdown': {
                'performance': factors1.performance_factor / factors2.performance_factor,
                'tire': factors1.tire_factor / factors2.tire_factor,
                'fuel': factors1.fuel_factor / factors2.fuel_factor,
                'weather': factors1.weather_factor / factors2.weather_factor,
            }
        }
