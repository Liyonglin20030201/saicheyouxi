"""
燃油消耗计算模块
依据当前引擎马力等级和每圈平均油门开度时间计算每圈燃油消耗量
"""
from dataclasses import dataclass
from typing import Dict, List, Optional
from enum import Enum

from src.models.car import Car
from src.models.track import Track
from src.models.weather import Weather
from config.settings import (
    FUEL_CONSUMPTION_BASE,
    FUEL_WEIGHT_PENALTY
)


class FuelStrategy(Enum):
    AGGRESSIVE = "aggressive"
    NORMAL = "normal"
    CONSERVATIVE = "conservative"


@dataclass
class FuelState:
    current_fuel: float = 100.0
    max_fuel: float = 100.0
    laps_remaining: int = 0
    consumption_per_lap: float = 2.5
    need_pitstop: bool = False
    recommended_pit_lap: Optional[int] = None
    
    def get_fuel_percentage(self) -> float:
        if self.max_fuel <= 0:
            return 0.0
        return self.current_fuel / self.max_fuel


class FuelCalculator:
    def __init__(self, track: Track, weather: Optional[Weather] = None):
        self.track = track
        self.weather = weather or Weather()
    
    def set_weather(self, weather: Weather) -> None:
        self.weather = weather
    
    def calculate_base_consumption(self, car: Car) -> float:
        hp = car.get_effective_hp()
        
        base_hp = 400.0
        hp_factor = hp / base_hp
        
        base_consumption = FUEL_CONSUMPTION_BASE * hp_factor
        
        return base_consumption
    
    def calculate_throttle_factor(self, driving_style: str = 'normal') -> float:
        style_factors = {
            'aggressive': 1.25,
            'normal': 1.0,
            'conservative': 0.8,
        }
        return style_factors.get(driving_style, 1.0)
    
    def calculate_track_factor(self) -> float:
        track_length = self.track.length_km
        
        length_factor = track_length / 5.0
        
        return length_factor
    
    def calculate_weather_factor(self) -> float:
        return self.weather.get_fuel_consumption_multiplier()
    
    def calculate_lap_consumption(self, car: Car, driving_style: str = 'normal') -> float:
        base_consumption = self.calculate_base_consumption(car)
        
        throttle_factor = self.calculate_throttle_factor(driving_style)
        track_factor = self.calculate_track_factor()
        weather_factor = self.calculate_weather_factor()
        
        total_consumption = (
            base_consumption *
            throttle_factor *
            track_factor *
            weather_factor
        )
        
        return total_consumption
    
    def update_fuel(self, car: Car, driving_style: str = 'normal') -> float:
        consumption = self.calculate_lap_consumption(car, driving_style)
        car.fuel = max(0.0, car.fuel - consumption)
        return car.fuel
    
    def calculate_race_fuel_strategy(
        self,
        car: Car,
        total_laps: int,
        driving_style: str = 'normal'
    ) -> Dict:
        lap_consumption = self.calculate_lap_consumption(car, driving_style)
        
        max_fuel = car.max_fuel
        
        laps_per_tank = int(max_fuel / lap_consumption)
        
        pit_stops_needed = max(0, (total_laps + laps_per_tank - 1) // laps_per_tank - 1)
        
        initial_fuel = min(max_fuel, lap_consumption * laps_per_tank)
        
        pit_laps = []
        if pit_stops_needed > 0:
            for i in range(1, pit_stops_needed + 1):
                pit_lap = i * laps_per_tank
                if pit_lap < total_laps:
                    pit_laps.append(pit_lap)
        
        fuel_per_lap = []
        current_fuel = initial_fuel
        for lap in range(total_laps):
            if lap in pit_laps:
                current_fuel = min(max_fuel, lap_consumption * (total_laps - lap))
            fuel_per_lap.append({
                'lap': lap + 1,
                'start_fuel': current_fuel,
                'consumption': lap_consumption,
                'end_fuel': max(0, current_fuel - lap_consumption),
                'pit_stop': lap in pit_laps
            })
            current_fuel = max(0, current_fuel - lap_consumption)
        
        return {
            'lap_consumption': lap_consumption,
            'total_laps': total_laps,
            'max_fuel': max_fuel,
            'laps_per_tank': laps_per_tank,
            'pit_stops_needed': pit_stops_needed,
            'pit_laps': pit_laps,
            'initial_fuel_load': initial_fuel,
            'fuel_per_lap': fuel_per_lap,
        }
    
    def get_fuel_state(self, car: Car, remaining_laps: int, driving_style: str = 'normal') -> FuelState:
        consumption = self.calculate_lap_consumption(car, driving_style)
        
        if consumption <= 0:
            laps_remaining = 999
        else:
            laps_remaining = int(car.fuel / consumption)
        
        need_pitstop = laps_remaining < remaining_laps
        
        recommended_pit_lap = None
        if need_pitstop:
            recommended_pit_lap = max(1, laps_remaining - 2)
        
        return FuelState(
            current_fuel=car.fuel,
            max_fuel=car.max_fuel,
            laps_remaining=laps_remaining,
            consumption_per_lap=consumption,
            need_pitstop=need_pitstop,
            recommended_pit_lap=recommended_pit_lap
        )
    
    def add_fuel(self, car: Car, fuel_amount: float) -> float:
        car.fuel = min(car.max_fuel, car.fuel + fuel_amount)
        return car.fuel
    
    def fill_tank(self, car: Car) -> float:
        car.fuel = car.max_fuel
        return car.fuel
    
    def get_fuel_weight_penalty(self, fuel_amount: float) -> float:
        return fuel_amount * FUEL_WEIGHT_PENALTY
    
    def get_fuel_color(self, fuel_percentage: float) -> tuple:
        if fuel_percentage >= 0.7:
            return (0, 255, 0)
        elif fuel_percentage >= 0.4:
            return (255, 200, 0)
        elif fuel_percentage >= 0.2:
            return (255, 100, 0)
        else:
            return (255, 0, 0)
