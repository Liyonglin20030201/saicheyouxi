"""
游戏状态管理
"""
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from enum import Enum

from src.models.car import Car, AICar
from src.models.track import Track
from src.models.weather import Weather


class GameState(Enum):
    MENU = "menu"
    GARAGE = "garage"
    TRACK_SELECT = "track_select"
    PRACTICE = "practice"
    QUALIFYING = "qualifying"
    RACE = "race"
    PAUSE = "pause"
    RESULTS = "results"
    CHAMPIONSHIP_STANDINGS = "championship"


@dataclass
class Session:
    mode: str = "practice"
    current_lap: int = 0
    total_laps: int = 10
    is_finished: bool = False
    
    lap_times: Dict[int, List[float]] = field(default_factory=dict)
    best_lap_times: Dict[int, float] = field(default_factory=dict)
    positions: List[int] = field(default_factory=list)


@dataclass
class GameData:
    player_car: Car = field(default_factory=Car)
    ai_cars: List[AICar] = field(default_factory=list)
    current_track: Optional[Track] = None
    available_tracks: List[Track] = field(default_factory=list)
    current_weather: Weather = field(default_factory=Weather)
    
    current_state: GameState = GameState.MENU
    current_session: Optional[Session] = None
    
    is_championship_mode: bool = False
    current_championship_round: int = 0
    total_championship_rounds: int = 5
    
    def get_all_cars(self) -> List[Car]:
        return [self.player_car] + self.ai_cars
    
    def create_ai_opponents(self, count: int = 3) -> List[AICar]:
        ai_cars = []
        colors = [(0, 100, 255), (255, 100, 0), (0, 200, 50), (200, 50, 200)]
        names = ['闪电AI', '暴风AI', '烈焰AI', '冰霜AI']
        
        for i in range(count):
            ai = AICar(
                id=i + 2,
                name=names[i % len(names)],
                color=colors[i % len(colors)],
                ai_skill=0.6 + (i * 0.05),
                aggression=0.4 + (i * 0.1),
            )
            ai_cars.append(ai)
        
        self.ai_cars = ai_cars
        return ai_cars
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'player_car': self.player_car.to_dict(),
            'ai_cars': [car.to_dict() for car in self.ai_cars],
            'current_track': self.current_track.to_dict() if self.current_track else None,
            'available_tracks': [t.to_dict() for t in self.available_tracks],
            'current_weather': self.current_weather.to_dict(),
            'is_championship_mode': self.is_championship_mode,
            'current_championship_round': self.current_championship_round,
            'total_championship_rounds': self.total_championship_rounds,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'GameData':
        gd = cls()
        gd.player_car = Car.from_dict(data.get('player_car', {}))
        
        ai_data = data.get('ai_cars', [])
        gd.ai_cars = []
        for ai_dict in ai_data:
            ai = AICar.from_dict(ai_dict)
            ai.is_player = False
            gd.ai_cars.append(ai)
        
        track_data = data.get('current_track')
        if track_data:
            gd.current_track = Track.from_dict(track_data)
        
        tracks_data = data.get('available_tracks', [])
        gd.available_tracks = [Track.from_dict(t) for t in tracks_data]
        
        weather_data = data.get('current_weather', {})
        gd.current_weather = Weather.from_dict(weather_data)
        
        gd.is_championship_mode = data.get('is_championship_mode', False)
        gd.current_championship_round = data.get('current_championship_round', 0)
        gd.total_championship_rounds = data.get('total_championship_rounds', 5)
        
        return gd
