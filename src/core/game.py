"""
游戏核心类
管理游戏状态、UI组件和游戏循环
"""
import pygame
from typing import Dict, Optional, List
import sys

from config.settings import SCREEN_WIDTH, SCREEN_HEIGHT, FPS
from src.models.game_state import GameState, Session, GameData
from src.models.car import Car, AICar
from src.models.track import Track
from src.models.weather import Weather
from src.modules.data_manager import DataManager
from src.modules.setup_manager import SetupManager
from src.modules.lap_time_calculator import LapTimeCalculator
from src.modules.tire_wear_simulator import TireWearSimulator
from src.modules.fuel_calculator import FuelCalculator


class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("赛车改装冠军赛")
        
        self.clock = pygame.time.Clock()
        self.running = True
        
        self.game_data = GameData()
        self.game_data.available_tracks = Track.create_default_tracks()
        self.game_data.create_ai_opponents(3)
        
        self.data_manager = DataManager()
        
        self.current_state = GameState.MENU
        self.previous_state: Optional[GameState] = None
        
        self.current_session: Optional[Session] = None
        self.current_track: Optional[Track] = None
        self.current_weather: Optional[Weather] = None
        
        self.lap_calculator: Optional[LapTimeCalculator] = None
        self.tire_simulator: Optional[TireWearSimulator] = None
        self.fuel_calculator: Optional[FuelCalculator] = None
        
        self.delta_time: float = 0.0
        self.frame_count: int = 0
        
        self._init_resources()
    
    def _init_resources(self) -> None:
        self.font_large = pygame.font.Font(None, 48)
        self.font_medium = pygame.font.Font(None, 36)
        self.font_small = pygame.font.Font(None, 24)
        self.font_tiny = pygame.font.Font(None, 18)
    
    def get_font(self, size: str):
        fonts = {
            'large': self.font_large,
            'medium': self.font_medium,
            'small': self.font_small,
            'tiny': self.font_tiny,
        }
        return fonts.get(size, self.font_medium)
    
    def change_state(self, new_state: GameState) -> None:
        self.previous_state = self.current_state
        self.current_state = new_state
        self.game_data.current_state = new_state
    
    def start_session(self, mode: str, total_laps: int = 10, track: Optional[Track] = None) -> None:
        if track:
            self.current_track = track
            self.game_data.current_track = track
        
        if not self.current_track:
            if self.game_data.available_tracks:
                self.current_track = self.game_data.available_tracks[0]
                self.game_data.current_track = self.current_track
        
        self.current_weather = Weather.generate_random()
        self.game_data.current_weather = self.current_weather
        
        self.lap_calculator = LapTimeCalculator(self.current_track, self.current_weather)
        self.tire_simulator = TireWearSimulator(self.current_weather)
        self.fuel_calculator = FuelCalculator(self.current_track, self.current_weather)
        
        self.current_session = Session(
            mode=mode,
            current_lap=0,
            total_laps=total_laps,
            is_finished=False
        )
        self.game_data.current_session = self.current_session
        
        self._reset_cars_for_race()
    
    def _reset_cars_for_race(self) -> None:
        player_car = self.game_data.player_car
        player_car.current_lap = 0
        player_car.lap_time = 0.0
        player_car.best_lap_time = float('inf')
        player_car.tire_wear = 1.0
        player_car.fuel = player_car.max_fuel
        player_car.current_speed = 0.0
        player_car.rpm = 0.0
        player_car.current_gear = 1
        
        for ai_car in self.game_data.ai_cars:
            ai_car.current_lap = 0
            ai_car.lap_time = 0.0
            ai_car.best_lap_time = float('inf')
            ai_car.tire_wear = 1.0
            ai_car.fuel = ai_car.max_fuel
            ai_car.current_speed = 0.0
            ai_car.rpm = 0.0
            ai_car.current_gear = 1
    
    def get_all_cars(self) -> List[Car]:
        return self.game_data.get_all_cars()
    
    def update(self, dt: float) -> None:
        self.delta_time = dt
        self.frame_count += 1
        
        if self.current_session and not self.current_session.is_finished:
            self._update_race(dt)
    
    def _update_race(self, dt: float) -> None:
        player_car = self.game_data.player_car
        
        for ai_car in self.game_data.ai_cars:
            self._update_ai_car(ai_car, dt)
    
    def _update_ai_car(self, ai_car: AICar, dt: float) -> None:
        pass
    
    def complete_lap(self, car: Car) -> float:
        if not self.current_session or not self.lap_calculator:
            return 0.0
        
        lap_time = self.lap_calculator.calculate_lap_time(car)
        
        car.lap_time = 0.0
        car.current_lap += 1
        
        if car.current_lap > 0:
            car_id = car.id
            if car_id not in self.current_session.lap_times:
                self.current_session.lap_times[car_id] = []
            self.current_session.lap_times[car_id].append(lap_time)
            
            if lap_time < car.best_lap_time:
                car.best_lap_time = lap_time
                self.current_session.best_lap_times[car_id] = lap_time
        
        if self.tire_simulator:
            driving_style = 'aggressive' if hasattr(car, 'aggression') and car.aggression > 0.6 else 'normal'
            self.tire_simulator.update_tire_wear(car, car.current_lap, driving_style)
        
        if self.fuel_calculator:
            driving_style = 'aggressive' if hasattr(car, 'aggression') and car.aggression > 0.6 else 'normal'
            self.fuel_calculator.update_fuel(car, driving_style)
        
        if self.current_track and car.is_player:
            self.data_manager.add_lap_record(self.current_track, lap_time, "玩家")
        
        if (self.current_session.mode == 'race' and 
            car.current_lap >= self.current_session.total_laps and
            car.is_player):
            self.current_session.is_finished = True
        
        return lap_time
    
    def handle_collision(self, car: Car, penalty_seconds: float = 5.0) -> None:
        car.collision_penalty += penalty_seconds
        
        if self.tire_simulator:
            wear_penalty = 0.1
            car.tire_wear = max(0, car.tire_wear - wear_penalty)
    
    def save_game_data(self) -> bool:
        return self.data_manager.save_all_data()
    
    def quit(self) -> None:
        self.running = False
