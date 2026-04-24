"""
速度表盘和换挡指示灯
"""
import pygame
import math
from typing import Tuple, Optional

from config.settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT,
    WHITE, BLACK, GRAY, DARK_GRAY, LIGHT_GRAY,
    RED, GREEN, BLUE, YELLOW, ORANGE
)


class Speedometer:
    def __init__(self, x: int, y: int, radius: int):
        self.x = x
        self.y = y
        self.radius = radius
        
        self.max_speed = 350
        self.current_speed = 0
        
        self.max_rpm = 10000
        self.current_rpm = 0
        
        self.current_gear = 1
        self.max_gears = 6
    
    def update(self, speed: float, rpm: float, gear: int) -> None:
        self.current_speed = max(0, min(self.max_speed, speed))
        self.current_rpm = max(0, min(self.max_rpm, rpm))
        self.current_gear = max(1, min(self.max_gears, gear))
    
    def draw(self, screen: pygame.Surface, font: pygame.font.Font) -> None:
        speed_center_x = self.x - self.radius - 20
        tach_center_x = self.x + self.radius + 20
        
        self._draw_speed_gauge(screen, speed_center_x, self.y)
        
        self._draw_tachometer(screen, tach_center_x, self.y)
        
        self._draw_gear_indicator(screen, font)
    
    def _draw_speed_gauge(self, screen: pygame.Surface, cx: int, cy: int) -> None:
        pygame.draw.circle(screen, DARK_GRAY, (cx, cy), self.radius)
        pygame.draw.circle(screen, LIGHT_GRAY, (cx, cy), self.radius, 3)
        
        start_angle = math.radians(210)
        end_angle = math.radians(-30)
        
        num_marks = 12
        for i in range(num_marks + 1):
            angle = start_angle + (end_angle - start_angle) * i / num_marks
            
            outer_x = cx + (self.radius - 10) * math.cos(angle)
            outer_y = cy + (self.radius - 10) * math.sin(angle)
            
            inner_x = cx + (self.radius - 25) * math.cos(angle)
            inner_y = cy + (self.radius - 25) * math.sin(angle)
            
            pygame.draw.line(screen, WHITE, (inner_x, inner_y), (outer_x, outer_y), 2)
            
            speed_value = int(self.max_speed * i / num_marks)
            text_x = cx + (self.radius - 40) * math.cos(angle)
            text_y = cy + (self.radius - 40) * math.sin(angle)
            
            font_small = pygame.font.Font(None, 18)
            text_surface = font_small.render(str(speed_value), True, WHITE)
            text_rect = text_surface.get_rect(center=(int(text_x), int(text_y)))
            screen.blit(text_surface, text_rect)
        
        speed_ratio = self.current_speed / self.max_speed
        needle_angle = start_angle + (end_angle - start_angle) * speed_ratio
        
        needle_length = self.radius - 30
        end_x = cx + needle_length * math.cos(needle_angle)
        end_y = cy + needle_length * math.sin(needle_angle)
        
        pygame.draw.line(screen, RED, (cx, cy), (int(end_x), int(end_y)), 3)
        
        pygame.draw.circle(screen, GRAY, (cx, cy), 10)
        pygame.draw.circle(screen, BLACK, (cx, cy), 5)
        
        font_large = pygame.font.Font(None, 28)
        label_surface = font_large.render(f"{int(self.current_speed)}", True, WHITE)
        label_rect = label_surface.get_rect(center=(cx, cy + self.radius + 20))
        screen.blit(label_surface, label_rect)
        
        font_small = pygame.font.Font(None, 16)
        unit_surface = font_small.render("km/h", True, LIGHT_GRAY)
        unit_rect = unit_surface.get_rect(center=(cx, cy + self.radius + 40))
        screen.blit(unit_surface, unit_rect)
    
    def _draw_tachometer(self, screen: pygame.Surface, cx: int, cy: int) -> None:
        pygame.draw.circle(screen, DARK_GRAY, (cx, cy), self.radius)
        pygame.draw.circle(screen, LIGHT_GRAY, (cx, cy), self.radius, 3)
        
        start_angle = math.radians(210)
        end_angle = math.radians(-30)
        
        num_marks = 10
        for i in range(num_marks + 1):
            angle = start_angle + (end_angle - start_angle) * i / num_marks
            
            outer_x = cx + (self.radius - 10) * math.cos(angle)
            outer_y = cy + (self.radius - 10) * math.sin(angle)
            
            inner_x = cx + (self.radius - 25) * math.cos(angle)
            inner_y = cy + (self.radius - 25) * math.sin(angle)
            
            rpm_value = self.max_rpm * i / num_marks
            if rpm_value >= 8000:
                color = RED
            elif rpm_value >= 6000:
                color = YELLOW
            else:
                color = WHITE
            
            pygame.draw.line(screen, color, (inner_x, inner_y), (outer_x, outer_y), 2)
            
            text_x = cx + (self.radius - 40) * math.cos(angle)
            text_y = cy + (self.radius - 40) * math.sin(angle)
            
            font_small = pygame.font.Font(None, 18)
            text_surface = font_small.render(f"{int(rpm_value/1000)}", True, color)
            text_rect = text_surface.get_rect(center=(int(text_x), int(text_y)))
            screen.blit(text_surface, text_rect)
        
        rpm_ratio = self.current_rpm / self.max_rpm
        needle_angle = start_angle + (end_angle - start_angle) * rpm_ratio
        
        needle_length = self.radius - 30
        end_x = cx + needle_length * math.cos(needle_angle)
        end_y = cy + needle_length * math.sin(needle_angle)
        
        if self.current_rpm >= 8000:
            needle_color = RED
        elif self.current_rpm >= 6000:
            needle_color = YELLOW
        else:
            needle_color = BLUE
        
        pygame.draw.line(screen, needle_color, (cx, cy), (int(end_x), int(end_y)), 3)
        
        pygame.draw.circle(screen, GRAY, (cx, cy), 10)
        pygame.draw.circle(screen, BLACK, (cx, cy), 5)
        
        font_large = pygame.font.Font(None, 28)
        rpm_text = f"{int(self.current_rpm/1000)}"
        label_surface = font_large.render(rpm_text, True, WHITE)
        label_rect = label_surface.get_rect(center=(cx, cy + self.radius + 20))
        screen.blit(label_surface, label_rect)
        
        font_small = pygame.font.Font(None, 16)
        unit_surface = font_small.render("x1000 RPM", True, LIGHT_GRAY)
        unit_rect = unit_surface.get_rect(center=(cx, cy + self.radius + 40))
        screen.blit(unit_surface, unit_rect)
    
    def _draw_gear_indicator(self, screen: pygame.Surface, font: pygame.font.Font) -> None:
        gear_box_x = self.x - 40
        gear_box_y = self.y + self.radius + 60
        gear_box_width = 80
        gear_box_height = 60
        
        pygame.draw.rect(screen, DARK_GRAY, (gear_box_x, gear_box_y, gear_box_width, gear_box_height))
        pygame.draw.rect(screen, LIGHT_GRAY, (gear_box_x, gear_box_y, gear_box_width, gear_box_height), 2)
        
        gear_text = str(self.current_gear)
        font_gear = pygame.font.Font(None, 48)
        gear_surface = font_gear.render(gear_text, True, WHITE)
        gear_rect = gear_surface.get_rect(center=(gear_box_x + gear_box_width // 2, gear_box_y + gear_box_height // 2))
        screen.blit(gear_surface, gear_rect)


class ShiftIndicator:
    def __init__(self, x: int, y: int):
        self.x = x
        self.y = y
        
        self.rpm = 0
        self.max_rpm = 10000
        self.min_shift_rpm = 6000
        self.optimal_shift_rpm = 7500
        self.max_shift_rpm = 9000
    
    def update(self, rpm: float) -> None:
        self.rpm = rpm
    
    def get_light_states(self) -> Tuple[bool, bool, bool]:
        if self.rpm < self.min_shift_rpm:
            return (False, False, False)
        elif self.rpm < self.optimal_shift_rpm:
            return (True, False, False)
        elif self.rpm < self.max_shift_rpm:
            return (True, True, False)
        else:
            return (True, True, True)
    
    def draw(self, screen: pygame.Surface) -> None:
        light_radius = 12
        spacing = 30
        
        light_states = self.get_light_states()
        
        red_on, yellow_on, green_on = light_states
        
        green_x = self.x - spacing
        yellow_x = self.x
        red_x = self.x + spacing
        
        self._draw_light(screen, green_x, self.y, light_radius, GREEN, green_on)
        self._draw_light(screen, yellow_x, self.y, light_radius, YELLOW, yellow_on)
        self._draw_light(screen, red_x, self.y, light_radius, RED, red_on)
        
        font_small = pygame.font.Font(None, 16)
        label_surface = font_small.render("SHIFT", True, LIGHT_GRAY)
        label_rect = label_surface.get_rect(center=(self.x, self.y + 25))
        screen.blit(label_surface, label_rect)
    
    def _draw_light(self, screen: pygame.Surface, x: int, y: int, radius: int, 
                    color: Tuple[int, int, int], is_on: bool) -> None:
        pygame.draw.circle(screen, DARK_GRAY, (x, y), radius + 2)
        pygame.draw.circle(screen, BLACK, (x, y), radius)
        
        if is_on:
            pygame.draw.circle(screen, color, (x, y), radius - 2)
            
            if color == RED:
                glow_color = (255, 100, 100)
            elif color == YELLOW:
                glow_color = (255, 255, 150)
            else:
                glow_color = (100, 255, 100)
            
            for i in range(3):
                pygame.draw.circle(screen, glow_color, (x, y), radius - 2 - i * 2, 1)
        else:
            dim_color = (color[0] // 4, color[1] // 4, color[2] // 4)
            pygame.draw.circle(screen, dim_color, (x, y), radius - 2)


class HUD:
    def __init__(self):
        self.speedometer = Speedometer(SCREEN_WIDTH - 200, 150, 70)
        self.shift_indicator = ShiftIndicator(SCREEN_WIDTH - 100, 260)
        
        self.tire_wear = 1.0
        self.fuel_level = 100.0
        self.current_lap = 0
        self.total_laps = 0
        self.lap_time = 0.0
        self.best_lap_time = float('inf')
        self.position = 1
        
        self.weather_info = "晴天"
        self.surface_info = "沥青赛道"
    
    def update_from_car(self, car, physics, weather=None) -> None:
        display_speed = (physics.speed / physics.max_speed) * 350 if physics.max_speed > 0 else 0
        self.speedometer.update(display_speed, physics.rpm, physics.current_gear)
        self.shift_indicator.update(physics.rpm)
        
        self.tire_wear = car.tire_wear
        self.fuel_level = car.fuel
        self.current_lap = car.current_lap
        self.lap_time = car.lap_time
        self.best_lap_time = car.best_lap_time
    
    def update_session_info(self, total_laps: int, position: int, 
                             weather_name: str, surface_name: str) -> None:
        self.total_laps = total_laps
        self.position = position
        self.weather_info = weather_name
        self.surface_info = surface_name
    
    def draw(self, screen: pygame.Surface, font: pygame.font.Font) -> None:
        pygame.draw.rect(screen, DARK_GRAY, (SCREEN_WIDTH - 400, 0, 400, SCREEN_HEIGHT))
        pygame.draw.line(screen, LIGHT_GRAY, (SCREEN_WIDTH - 400, 0), (SCREEN_WIDTH - 400, SCREEN_HEIGHT), 3)
        
        self.speedometer.draw(screen, font)
        self.shift_indicator.draw(screen)
        
        self._draw_status_panel(screen, font)
        
        self._draw_lap_info(screen, font)
        
        self._draw_weather_info(screen, font)
    
    def _draw_status_panel(self, screen: pygame.Surface, font: pygame.font.Font) -> None:
        panel_x = SCREEN_WIDTH - 380
        panel_y = 320
        panel_width = 360
        panel_height = 120
        
        pygame.draw.rect(screen, GRAY, (panel_x, panel_y, panel_width, panel_height))
        pygame.draw.rect(screen, BLACK, (panel_x, panel_y, panel_width, panel_height), 2)
        
        tire_label = Label(panel_x + 10, panel_y + 10, "轮胎磨损:", WHITE, "small")
        tire_label.draw(screen, pygame.font.Font(None, 20))
        
        tire_bar_width = 200
        tire_bar_x = panel_x + 100
        tire_bar_y = panel_y + 10
        
        pygame.draw.rect(screen, DARK_GRAY, (tire_bar_x, tire_bar_y, tire_bar_width, 20))
        
        tire_fill = int(tire_bar_width * self.tire_wear)
        if self.tire_wear >= 0.7:
            tire_color = GREEN
        elif self.tire_wear >= 0.4:
            tire_color = YELLOW
        else:
            tire_color = RED
        
        pygame.draw.rect(screen, tire_color, (tire_bar_x, tire_bar_y, tire_fill, 20))
        pygame.draw.rect(screen, BLACK, (tire_bar_x, tire_bar_y, tire_bar_width, 20), 1)
        
        tire_percent = Label(
            tire_bar_x + tire_bar_width + 10, tire_bar_y + 2,
            f"{self.tire_wear*100:.0f}%", WHITE, "small"
        )
        tire_percent.draw(screen, pygame.font.Font(None, 18))
        
        fuel_label = Label(panel_x + 10, panel_y + 45, "燃油:", WHITE, "small")
        fuel_label.draw(screen, pygame.font.Font(None, 20))
        
        fuel_bar_x = panel_x + 100
        fuel_bar_y = panel_y + 45
        
        pygame.draw.rect(screen, DARK_GRAY, (fuel_bar_x, fuel_bar_y, tire_bar_width, 20))
        
        fuel_fill = int(tire_bar_width * (self.fuel_level / 100.0))
        if self.fuel_level >= 60:
            fuel_color = BLUE
        elif self.fuel_level >= 30:
            fuel_color = YELLOW
        else:
            fuel_color = RED
        
        pygame.draw.rect(screen, fuel_color, (fuel_bar_x, fuel_bar_y, fuel_fill, 20))
        pygame.draw.rect(screen, BLACK, (fuel_bar_x, fuel_bar_y, tire_bar_width, 20), 1)
        
        fuel_percent = Label(
            fuel_bar_x + tire_bar_width + 10, fuel_bar_y + 2,
            f"{self.fuel_level:.0f}L", WHITE, "small"
        )
        fuel_percent.draw(screen, pygame.font.Font(None, 18))
        
        pos_label = Label(panel_x + 10, panel_y + 80, f"当前位置: {self.position}", WHITE, "small")
        pos_label.draw(screen, pygame.font.Font(None, 20))
    
    def _draw_lap_info(self, screen: pygame.Surface, font: pygame.font.Font) -> None:
        panel_x = SCREEN_WIDTH - 380
        panel_y = 460
        panel_width = 360
        panel_height = 100
        
        pygame.draw.rect(screen, GRAY, (panel_x, panel_y, panel_width, panel_height))
        pygame.draw.rect(screen, BLACK, (panel_x, panel_y, panel_width, panel_height), 2)
        
        lap_text = f"圈数: {self.current_lap} / {self.total_laps}"
        lap_label = Label(panel_x + 10, panel_y + 10, lap_text, WHITE, "small")
        lap_label.draw(screen, pygame.font.Font(None, 20))
        
        current_lap_text = f"当前圈: {self._format_time(self.lap_time)}"
        current_label = Label(panel_x + 10, panel_y + 35, current_lap_text, YELLOW, "small")
        current_label.draw(screen, pygame.font.Font(None, 20))
        
        if self.best_lap_time < float('inf'):
            best_lap_text = f"最佳圈: {self._format_time(self.best_lap_time)}"
        else:
            best_lap_text = "最佳圈: --:--.---"
        
        best_label = Label(panel_x + 10, panel_y + 60, best_lap_text, GREEN, "small")
        best_label.draw(screen, pygame.font.Font(None, 20))
    
    def _draw_weather_info(self, screen: pygame.Surface, font: pygame.font.Font) -> None:
        panel_x = SCREEN_WIDTH - 380
        panel_y = 580
        panel_width = 360
        panel_height = 60
        
        pygame.draw.rect(screen, GRAY, (panel_x, panel_y, panel_width, panel_height))
        pygame.draw.rect(screen, BLACK, (panel_x, panel_y, panel_width, panel_height), 2)
        
        weather_label = Label(
            panel_x + 10, panel_y + 10,
            f"天气: {self.weather_info}",
            WHITE, "small"
        )
        weather_label.draw(screen, pygame.font.Font(None, 18))
        
        surface_label = Label(
            panel_x + 180, panel_y + 10,
            f"路面: {self.surface_info}",
            WHITE, "small"
        )
        surface_label.draw(screen, pygame.font.Font(None, 18))
    
    def _format_time(self, time_seconds: float) -> str:
        if time_seconds <= 0:
            return "--:--.---"
        
        minutes = int(time_seconds // 60)
        seconds = int(time_seconds % 60)
        milliseconds = int((time_seconds * 1000) % 1000)
        
        return f"{minutes}:{seconds:02d}.{milliseconds:03d}"
