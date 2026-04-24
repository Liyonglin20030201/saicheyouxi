"""
比赛界面 - 核心游戏界面
"""
import pygame
import math
from typing import List, Tuple, Optional

from config.settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT, FPS,
    WHITE, BLACK, GRAY, DARK_GRAY, LIGHT_GRAY,
    RED, GREEN, BLUE, YELLOW, ORANGE,
    GAME_MODE_NAMES, TIRE_NAMES, WEATHER_NAMES, TRACK_SURFACE_NAMES
)
from src.ui.widgets import Button, Label
from src.ui.track_renderer import TrackRenderer, TrackGenerator, CarPhysics, TrackPoint
from src.ui.hud import HUD
from src.ui.collision import CollisionManager, LineSegment
from src.core.game import Game
from src.models.car import Car, AICar
from src.models.weather import Weather
from src.modules.lap_time_calculator import LapTimeCalculator
from src.modules.tire_wear_simulator import TireWearSimulator
from src.modules.fuel_calculator import FuelCalculator


class RaceScreen:
    def __init__(self, game: Game):
        self.game = game
        self.screen = game.screen
        self.running = True
        self.paused = False
        
        self.track = game.current_track
        self.weather = game.current_weather or Weather.generate_random()
        
        self.player_car = game.game_data.player_car
        self.ai_cars = game.game_data.ai_cars
        
        self.lap_calculator = LapTimeCalculator(self.track, self.weather)
        self.tire_simulator = TireWearSimulator(self.weather)
        self.fuel_calculator = FuelCalculator(self.track, self.weather)
        
        self.track_renderer = TrackRenderer(self.screen)
        self._setup_track()
        
        self.physics = CarPhysics(self.track_renderer)
        
        self.collision_manager = CollisionManager()
        self._setup_collision_boundaries()
        
        self.hud = HUD()
        
        self.total_laps = 5
        self.current_lap = 0
        self.session_mode = "race"
        
        self.lap_time = 0.0
        self.best_lap_time = float('inf')
        self.current_position = 1
        
        self.throttle = 0.0
        self.brake = 0.0
        self.steering = 0.0
        
        self.start_countdown = 3
        self.countdown_timer = 3.0
        self.race_started = False
        self.race_finished = False
        
        self.elapsed_time = 0.0
        
        self._create_widgets()
        self._position_cars_at_start()
    
    def _setup_track(self) -> None:
        track_points = TrackGenerator.generate_complex_track(60)
        self.track_renderer.set_track_points(track_points)
        self.track_renderer.track_width = 35
    
    def _setup_collision_boundaries(self) -> None:
        points = self.track_renderer.track_points
        
        if len(points) < 2:
            return
        
        inner_points = []
        outer_points = []
        track_width = self.track_renderer.track_width
        
        for i, point in enumerate(points):
            next_idx = (i + 1) % len(points)
            next_point = points[next_idx]
            
            dx = next_point.x - point.x
            dy = next_point.y - point.y
            length = math.hypot(dx, dy)
            
            if length > 0:
                nx = -dy / length
                ny = dx / length
            else:
                nx = math.cos(point.angle + math.pi/2)
                ny = math.sin(point.angle + math.pi/2)
            
            outer_x = point.x + nx * track_width / 2
            outer_y = point.y + ny * track_width / 2
            inner_x = point.x - nx * track_width / 2
            inner_y = point.y - ny * track_width / 2
            
            outer_points.append((outer_x, outer_y))
            inner_points.append((inner_x, inner_y))
        
        self.collision_manager.set_track_boundaries_from_points(inner_points, outer_points)
    
    def _position_cars_at_start(self) -> None:
        if not self.track_renderer.track_points:
            return
        
        start_point = self.track_renderer.track_points[0]
        
        spacing = 40
        num_cars = 1 + len(self.ai_cars)
        
        for i in range(num_cars):
            if i == 0:
                x = start_point.x
                y = start_point.y + spacing
                angle = start_point.angle
                
                self.physics.set_position(x, y)
                self.physics.set_angle(angle)
                self.physics.speed = 0
            else:
                ai_idx = i - 1
                if ai_idx < len(self.ai_cars):
                    ai_car = self.ai_cars[ai_idx]
                    row = ai_idx // 2
                    col = ai_idx % 2
                    
                    offset_x = -20 if col == 0 else 20
                    offset_y = spacing * (row + 1)
                    
                    ai_car.position = (start_point.x + offset_x, start_point.y + offset_y)
                    ai_car.angle = start_point.angle
                    ai_car.current_speed = 0
    
    def _create_widgets(self) -> None:
        button_width = 120
        button_height = 40
        
        self.pause_btn = Button(
            10, 10,
            button_width, button_height,
            text="暂停 (P)",
            color=GRAY,
            hover_color=LIGHT_GRAY,
            callback=self._toggle_pause
        )
        
        self.quit_btn = Button(
            10, 60,
            button_width, button_height,
            text="退出 (ESC)",
            color=RED,
            hover_color=(200, 0, 0),
            callback=self._quit_race
        )
        
        self.buttons = [self.pause_btn, self.quit_btn]
    
    def _toggle_pause(self) -> None:
        if not self.race_started:
            return
        self.paused = not self.paused
    
    def _quit_race(self) -> None:
        self.running = False
    
    def handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                self.game.quit()
            
            for button in self.buttons:
                button.handle_event(event)
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_p:
                    self._toggle_pause()
                elif event.key == pygame.K_ESCAPE:
                    if self.paused:
                        self.paused = False
                    else:
                        self._quit_race()
                
                if self.race_started and not self.paused:
                    if event.key == pygame.K_w or event.key == pygame.K_UP:
                        self.throttle = 1.0
                    if event.key == pygame.K_s or event.key == pygame.K_DOWN:
                        self.brake = 1.0
                    if event.key == pygame.K_a or event.key == pygame.K_LEFT:
                        self.steering = -1.0
                    if event.key == pygame.K_d or event.key == pygame.K_RIGHT:
                        self.steering = 1.0
                    
                    if event.key == pygame.K_q:
                        self.physics.shift_down()
                    if event.key == pygame.K_e:
                        self.physics.shift_up()
                
                if not self.race_started and self.start_countdown <= 0:
                    self.race_started = True
            
            if event.type == pygame.KEYUP:
                if event.key in (pygame.K_w, pygame.K_UP):
                    self.throttle = 0.0
                if event.key in (pygame.K_s, pygame.K_DOWN):
                    self.brake = 0.0
                if event.key in (pygame.K_a, pygame.K_LEFT):
                    if self.steering < 0:
                        self.steering = 0.0
                if event.key in (pygame.K_d, pygame.K_RIGHT):
                    if self.steering > 0:
                        self.steering = 0.0
    
    def update(self, dt: float) -> None:
        if not self.race_started:
            self.countdown_timer -= dt
            if self.countdown_timer <= 0:
                self.start_countdown -= 1
                self.countdown_timer = 1.0
                
                if self.start_countdown < 0:
                    self.race_started = True
            return
        
        if self.paused:
            return
        
        self.elapsed_time += dt
        
        self.physics.update(self.throttle, self.steering, self.brake, dt)
        
        self.collision_manager.check_and_handle_track_collision(
            self.player_car, self.physics, car_radius=8.0
        )
        
        self.lap_time += dt
        self.player_car.lap_time = self.lap_time
        
        self._check_lap_completion()
        
        self._update_ai_cars(dt)
        
        self.hud.update_from_car(self.player_car, self.physics, self.weather)
        self.hud.update_session_info(
            self.total_laps,
            self.current_position,
            WEATHER_NAMES.get(self.weather.weather_type, '未知'),
            TRACK_SURFACE_NAMES.get(self.weather.track_surface, '未知')
        )
    
    def _check_lap_completion(self) -> None:
        if not self.track_renderer.track_points:
            return
        
        start_point = self.track_renderer.track_points[0]
        dist = math.hypot(self.physics.x - start_point.x, self.physics.y - start_point.y)
        
        if dist < 20 and self.lap_time > 10.0:
            self._complete_lap()
    
    def _complete_lap(self) -> None:
        self.current_lap += 1
        self.player_car.current_lap = self.current_lap
        
        if self.current_lap > 0:
            actual_lap_time = self.lap_time
            actual_lap_time += self.player_car.collision_penalty
            self.player_car.collision_penalty = 0.0
            
            if actual_lap_time < self.best_lap_time:
                self.best_lap_time = actual_lap_time
                self.player_car.best_lap_time = actual_lap_time
            
            if self.tire_simulator:
                self.tire_simulator.update_tire_wear(self.player_car, self.current_lap)
            
            if self.fuel_calculator:
                self.fuel_calculator.update_fuel(self.player_car)
            
            if self.track:
                self.game.data_manager.add_lap_record(self.track, actual_lap_time, "玩家")
        
        self.lap_time = 0.0
        
        if self.current_lap >= self.total_laps:
            self.race_finished = True
            self.paused = True
    
    def _update_ai_cars(self, dt: float) -> None:
        pass
    
    def draw(self) -> None:
        self.screen.fill(DARK_GRAY)
        
        self.track_renderer.draw_track()
        
        if self.track_renderer.track_points:
            start_point = self.track_renderer.track_points[0]
            self.track_renderer.draw_car(
                self.physics.x, self.physics.y,
                self.physics.angle,
                self.player_car.color,
                is_player=True
            )
        
        self.hud.draw(self.screen, self.game.get_font('medium'))
        
        for button in self.buttons:
            button.draw(self.screen, self.game.get_font('small'))
        
        if not self.race_started and self.start_countdown >= 0:
            self._draw_countdown()
        
        if self.paused and self.race_started:
            self._draw_pause_overlay()
        
        if self.race_finished:
            self._draw_finish_overlay()
        
        pygame.display.flip()
    
    def _draw_countdown(self) -> None:
        overlay = pygame.Surface((SCREEN_WIDTH - 400, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 128))
        self.screen.blit(overlay, (0, 0))
        
        font_countdown = pygame.font.Font(None, 200)
        
        if self.start_countdown > 0:
            text = str(self.start_countdown)
            color = YELLOW
        else:
            text = "GO!"
            color = GREEN
        
        text_surface = font_countdown.render(text, True, color)
        text_rect = text_surface.get_rect(center=((SCREEN_WIDTH - 400) // 2, SCREEN_HEIGHT // 2))
        self.screen.blit(text_surface, text_rect)
    
    def _draw_pause_overlay(self) -> None:
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))
        
        font_large = pygame.font.Font(None, 72)
        text = "已暂停 - 按 P 继续"
        text_surface = font_large.render(text, True, WHITE)
        text_rect = text_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        self.screen.blit(text_surface, text_rect)
        
        font_small = pygame.font.Font(None, 36)
        sub_text = "按 ESC 返回菜单"
        sub_surface = font_small.render(sub_text, True, LIGHT_GRAY)
        sub_rect = sub_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 60))
        self.screen.blit(sub_surface, sub_rect)
    
    def _draw_finish_overlay(self) -> None:
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))
        
        font_large = pygame.font.Font(None, 72)
        title = "比赛结束!"
        title_surface = font_large.render(title, True, YELLOW)
        title_rect = title_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 80))
        self.screen.blit(title_surface, title_rect)
        
        font_medium = pygame.font.Font(None, 48)
        
        if self.best_lap_time < float('inf'):
            best_text = f"最佳圈速: {self._format_time(self.best_lap_time)}"
        else:
            best_text = "最佳圈速: --:--.---"
        
        best_surface = font_medium.render(best_text, True, GREEN)
        best_rect = best_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        self.screen.blit(best_surface, best_rect)
        
        total_text = f"完成圈数: {self.current_lap} / {self.total_laps}"
        total_surface = font_medium.render(total_text, True, WHITE)
        total_rect = total_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))
        self.screen.blit(total_surface, total_rect)
        
        font_small = pygame.font.Font(None, 36)
        instruction = "按 ESC 返回菜单"
        instr_surface = font_small.render(instruction, True, LIGHT_GRAY)
        instr_rect = instr_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 120))
        self.screen.blit(instr_surface, instr_rect)
    
    def _format_time(self, time_seconds: float) -> str:
        if time_seconds <= 0:
            return "--:--.---"
        
        minutes = int(time_seconds // 60)
        seconds = int(time_seconds % 60)
        milliseconds = int((time_seconds * 1000) % 1000)
        
        return f"{minutes}:{seconds:02d}.{milliseconds:03d}"
    
    def run(self) -> None:
        last_time = pygame.time.get_ticks()
        
        while self.running:
            current_time = pygame.time.get_ticks()
            dt = (current_time - last_time) / 1000.0
            last_time = current_time
            
            self.game.clock.tick(FPS)
            
            self.handle_events()
            self.update(dt)
            self.draw()
        
        self.game.data_manager.save_all_data()
