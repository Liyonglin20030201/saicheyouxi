"""
天气和路况数据模型
"""
from dataclasses import dataclass, field
from typing import Dict, Any
import random

from config.settings import (
    WEATHER_TYPES, WEATHER_NAMES,
    TRACK_SURFACE_TYPES, TRACK_SURFACE_NAMES
)


@dataclass
class Weather:
    weather_type: str = "sunny"
    track_surface: str = "asphalt"
    
    temperature: float = 25.0
    humidity: float = 50.0
    wind_speed: float = 5.0
    
    def get_name(self) -> str:
        return WEATHER_NAMES.get(self.weather_type, '未知')
    
    def get_surface_name(self) -> str:
        return TRACK_SURFACE_NAMES.get(self.track_surface, '未知')
    
    def get_tire_wear_multiplier(self) -> float:
        multiplier = 1.0
        
        if self.weather_type == 'sunny':
            multiplier *= 1.2
        elif self.weather_type == 'rainy':
            multiplier *= 0.8
        elif self.weather_type == 'hot':
            multiplier *= 1.5
        
        if self.track_surface == 'wet_grass':
            multiplier *= 0.6
        elif self.track_surface == 'gravel':
            multiplier *= 1.8
        
        return multiplier
    
    def get_fuel_consumption_multiplier(self) -> float:
        multiplier = 1.0
        
        if self.weather_type == 'sunny':
            multiplier *= 1.05
        elif self.weather_type == 'rainy':
            multiplier *= 0.95
        elif self.weather_type == 'hot':
            multiplier *= 1.15
        elif self.weather_type == 'foggy':
            multiplier *= 1.0
        
        if self.track_surface == 'wet_grass':
            multiplier *= 0.85
        elif self.track_surface == 'gravel':
            multiplier *= 1.25
        
        return multiplier
    
    def get_grip_multiplier(self) -> float:
        multiplier = 1.0
        
        if self.weather_type == 'sunny':
            multiplier *= 1.05
        elif self.weather_type == 'rainy':
            multiplier *= 0.65
        elif self.weather_type == 'hot':
            multiplier *= 0.95
        elif self.weather_type == 'foggy':
            multiplier *= 0.98
        
        if self.track_surface == 'wet_grass':
            multiplier *= 0.5
        elif self.track_surface == 'gravel':
            multiplier *= 0.7
        
        return multiplier
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'weather_type': self.weather_type,
            'track_surface': self.track_surface,
            'temperature': self.temperature,
            'humidity': self.humidity,
            'wind_speed': self.wind_speed,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Weather':
        return cls(
            weather_type=data.get('weather_type', 'sunny'),
            track_surface=data.get('track_surface', 'asphalt'),
            temperature=data.get('temperature', 25.0),
            humidity=data.get('humidity', 50.0),
            wind_speed=data.get('wind_speed', 5.0),
        )
    
    @classmethod
    def generate_random(cls, is_qualifying: bool = False) -> 'Weather':
        weather_weights = [0.4, 0.25, 0.15, 0.2]
        weather_type = random.choices(WEATHER_TYPES, weights=weather_weights, k=1)[0]
        
        if weather_type == 'rainy':
            surface_weights = [0.3, 0.6, 0.1]
        elif weather_type == 'sunny':
            surface_weights = [0.8, 0.05, 0.15]
        else:
            surface_weights = [0.7, 0.15, 0.15]
        
        track_surface = random.choices(TRACK_SURFACE_TYPES, weights=surface_weights, k=1)[0]
        
        if weather_type == 'sunny':
            temperature = random.uniform(20, 30)
        elif weather_type == 'rainy':
            temperature = random.uniform(10, 18)
        elif weather_type == 'foggy':
            temperature = random.uniform(8, 15)
        else:
            temperature = random.uniform(32, 40)
        
        if weather_type == 'rainy':
            humidity = random.uniform(70, 95)
        elif weather_type == 'foggy':
            humidity = random.uniform(85, 98)
        else:
            humidity = random.uniform(30, 60)
        
        wind_speed = random.uniform(0, 20)
        
        return cls(
            weather_type=weather_type,
            track_surface=track_surface,
            temperature=temperature,
            humidity=humidity,
            wind_speed=wind_speed,
        )
