"""
赛车改装冠军赛 - 主入口
包含赛道中心线追踪、碰撞检测、数据持久化等完整功能
"""
import pygame
import sys
import os
import math
import pickle
import random

from ui_dashboard import DashboardUI
from src.models.car import Car
from src.models.track import Track
from config.settings import (
    TIRE_WEAR_RATES,
    DATA_FILES, DEFAULT_PARTS, DEFAULT_TEAMS,
    WEATHER_TYPES, TRACK_SURFACE_TYPES
)

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (128, 128, 128)
DARK_GRAY = (64, 64, 64)
LIGHT_GRAY = (192, 192, 192)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
PURPLE = (128, 0, 128)
ORANGE = (255, 165, 0)
BROWN = (139, 69, 19)
GREEN_GRASS = (34, 139, 34)

SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 800
FPS = 60


class TrackGenerator:
    @staticmethod
    def generate_complex_track() -> list:
        points = []
        
        segments = [
            {'type': 'straight', 'start': (100, 300), 'end': (350, 300), 'points': 8},
            {'type': 'curve', 'center': (400, 250), 'radius': 50, 'start_angle': math.pi/2, 'end_angle': 0, 'points': 6},
            {'type': 'straight', 'start': (400, 200), 'end': (550, 200), 'points': 5},
            {'type': 'curve', 'center': (550, 150), 'radius': 50, 'start_angle': math.pi/2, 'end_angle': 0, 'points': 6},
            {'type': 'straight', 'start': (550, 100), 'end': (700, 100), 'points': 5},
            {'type': 'curve', 'center': (700, 150), 'radius': 50, 'start_angle': -math.pi/2, 'end_angle': 0, 'points': 6},
            {'type': 'straight', 'start': (750, 150), 'end': (750, 350), 'points': 8},
            {'type': 'curve', 'center': (700, 350), 'radius': 50, 'start_angle': 0, 'end_angle': math.pi/2, 'points': 6},
            {'type': 'straight', 'start': (700, 400), 'end': (450, 400), 'points': 8},
            {'type': 'curve', 'center': (400, 350), 'radius': 50, 'start_angle': math.pi/2, 'end_angle': math.pi, 'points': 6},
            {'type': 'straight', 'start': (350, 350), 'end': (350, 300), 'points': 3},
        ]
        
        for segment in segments:
            if segment['type'] == 'straight':
                x1, y1 = segment['start']
                x2, y2 = segment['end']
                angle = math.atan2(y2 - y1, x2 - x1)
                
                for i in range(segment['points']):
                    t = i / segment['points']
                    x = x1 + t * (x2 - x1)
                    y = y1 + t * (y2 - y1)
                    points.append({'x': x, 'y': y, 'angle': angle, 'is_corner': False})
            else:
                cx, cy = segment['center']
                r = segment['radius']
                start = segment['start_angle']
                end = segment['end_angle']
                
                diff = end - start
                if abs(diff) > math.pi:
                    if diff > 0:
                        diff -= 2 * math.pi
                    else:
                        diff += 2 * math.pi
                
                for i in range(segment['points']):
                    t = i / segment['points']
                    angle = start + t * diff
                    x = cx + r * math.cos(angle)
                    y = cy + r * math.sin(angle)
                    points.append({'x': x, 'y': y, 'angle': angle + math.pi/2, 'is_corner': True})
        
        return points


class TrackRenderer:
    def __init__(self, screen: pygame.Surface):
        self.screen = screen
        self.track_points = TrackGenerator.generate_complex_track()
        self.track_width = 40
        self.offset_x = 0
        self.offset_y = 0
        self.scale = 1.0
        self._calculate_viewport()
    
    def _calculate_viewport(self) -> None:
        if not self.track_points:
            return
        
        xs = [p['x'] for p in self.track_points]
        ys = [p['y'] for p in self.track_points]
        
        min_x, max_x = min(xs), max(xs)
        min_y, max_y = min(ys), max(ys)
        
        track_width = max_x - min_x + self.track_width * 2
        track_height = max_y - min_y + self.track_width * 2
        
        view_width = 750
        view_height = SCREEN_HEIGHT
        
        scale_x = (view_width - 40) / track_width
        scale_y = (view_height - 40) / track_height
        self.scale = min(scale_x, scale_y, 1.0)
        
        scaled_width = track_width * self.scale
        scaled_height = track_height * self.scale
        
        self.offset_x = (view_width - scaled_width) / 2 - min_x * self.scale
        self.offset_y = (view_height - scaled_height) / 2 - min_y * self.scale
    
    def transform_point(self, x: float, y: float) -> tuple:
        return (x * self.scale + self.offset_x, y * self.scale + self.offset_y)
    
    def get_closest_track_point(self, player_x: float, player_y: float) -> tuple:
        if not self.track_points:
            return 0, {'x': 0, 'y': 0, 'angle': 0}
        
        closest_idx = 0
        min_dist = float('inf')
        
        for i, point in enumerate(self.track_points):
            dist = math.hypot(point['x'] - player_x, point['y'] - player_y)
            if dist < min_dist:
                min_dist = dist
                closest_idx = i
        
        return closest_idx, self.track_points[closest_idx]
    
    def get_distance_from_center(self, player_x: float, player_y: float, 
                                  closest_point: dict) -> float:
        next_idx = (self.track_points.index(closest_point) + 1) % len(self.track_points)
        next_point = self.track_points[next_idx]
        
        dx = next_point['x'] - closest_point['x']
        dy = next_point['y'] - closest_point['y']
        length = math.hypot(dx, dy)
        
        if length > 0:
            nx = -dy / length
            ny = dx / length
        else:
            nx = math.cos(closest_point['angle'] + math.pi/2)
            ny = math.sin(closest_point['angle'] + math.pi/2)
        
        offset_x = player_x - closest_point['x']
        offset_y = player_y - closest_point['y']
        
        distance = abs(offset_x * nx + offset_y * ny)
        return distance
    
    def draw_track(self) -> None:
        if len(self.track_points) < 2:
            return
        
        pygame.draw.rect(self.screen, GREEN_GRASS, (0, 0, 800, SCREEN_HEIGHT))
        
        outer_points = []
        inner_points = []
        
        for i, point in enumerate(self.track_points):
            next_idx = (i + 1) % len(self.track_points)
            next_point = self.track_points[next_idx]
            
            dx = next_point['x'] - point['x']
            dy = next_point['y'] - point['y']
            length = math.hypot(dx, dy)
            
            if length > 0:
                nx = -dy / length
                ny = dx / length
            else:
                nx = math.cos(point['angle'] + math.pi/2)
                ny = math.sin(point['angle'] + math.pi/2)
            
            outer_x = point['x'] + nx * self.track_width / 2
            outer_y = point['y'] + ny * self.track_width / 2
            inner_x = point['x'] - nx * self.track_width / 2
            inner_y = point['y'] - ny * self.track_width / 2
            
            outer_points.append(self.transform_point(outer_x, outer_y))
            inner_points.append(self.transform_point(inner_x, inner_y))
        
        all_points = outer_points + list(reversed(inner_points))
        
        if len(all_points) >= 3:
            pygame.draw.polygon(self.screen, DARK_GRAY, all_points)
            pygame.draw.lines(self.screen, BLACK, True, outer_points, 3)
            pygame.draw.lines(self.screen, BLACK, True, inner_points, 3)
        
        for i in range(0, len(self.track_points), 4):
            point = self.track_points[i]
            next_idx = (i + 1) % len(self.track_points)
            next_point = self.track_points[next_idx]
            
            dx = next_point['x'] - point['x']
            dy = next_point['y'] - point['y']
            length = math.hypot(dx, dy)
            
            if length > 0:
                nx = -dy / length
                ny = dx / length
            else:
                nx = math.cos(point['angle'] + math.pi/2)
                ny = math.sin(point['angle'] + math.pi/2)
            
            for side in [-1, 1]:
                for curb_i in range(3):
                    if (i // 4 + curb_i) % 2 == 0:
                        color = RED
                    else:
                        color = WHITE
                    
                    x = point['x'] + nx * self.track_width / 2 * side
                    y = point['y'] + ny * self.track_width / 2 * side
                    
                    dx_dir = dx / length if length > 0 else 0
                    dy_dir = dy / length if length > 0 else 0
                    
                    x1 = x + dx_dir * 8 * side
                    y1 = y + dy_dir * 8 * side
                    x2 = x - dx_dir * 8 * side
                    y2 = y - dy_dir * 8 * side
                    
                    tx1, ty1 = self.transform_point(x1, y1)
                    tx2, ty2 = self.transform_point(x2, y2)
                    
                    pygame.draw.line(self.screen, color, (tx1, ty1), (tx2, ty2), 4)
        
        if self.track_points:
            start_point = self.track_points[0]
            next_point = self.track_points[1]
            
            dx = next_point['x'] - start_point['x']
            dy = next_point['y'] - start_point['y']
            length = math.hypot(dx, dy)
            
            if length > 0:
                nx = -dy / length
                ny = dx / length
            else:
                nx = math.cos(start_point['angle'] + math.pi/2)
                ny = math.sin(start_point['angle'] + math.pi/2)
            
            line_start = (
                start_point['x'] + nx * self.track_width / 2,
                start_point['y'] + ny * self.track_width / 2
            )
            line_end = (
                start_point['x'] - nx * self.track_width / 2,
                start_point['y'] - ny * self.track_width / 2
            )
            
            ts1 = self.transform_point(*line_start)
            te1 = self.transform_point(*line_end)
            
            pygame.draw.line(self.screen, WHITE, ts1, te1, 5)
            
            stripe_width = 10 / self.scale
            num_stripes = int(self.track_width / stripe_width)
            
            for i in range(num_stripes):
                if i % 2 == 0:
                    t = i / num_stripes
                    x = line_start[0] + t * (line_end[0] - line_start[0])
                    y = line_start[1] + t * (line_end[1] - line_start[1])
                    
                    ts = self.transform_point(x, y)
                    next_t = (i + 1) / num_stripes
                    next_x = line_start[0] + next_t * (line_end[0] - line_start[0])
                    next_y = line_start[1] + next_t * (line_end[1] - line_start[1])
                    te = self.transform_point(next_x, next_y)
                    
                    pygame.draw.line(self.screen, BLACK, ts, te, 5)
    
    def draw_car(self, x: float, y: float, angle: float, color: tuple, 
                  is_player: bool = True) -> None:
        tx, ty = self.transform_point(x, y)
        
        car_length = 20 * self.scale
        car_width = 10 * self.scale
        
        cos_a = math.cos(angle)
        sin_a = math.sin(angle)
        
        points = [
            (car_length/2 * cos_a - car_width/2 * sin_a,
             car_length/2 * sin_a + car_width/2 * cos_a),
            (car_length/2 * cos_a + car_width/2 * sin_a,
             car_length/2 * sin_a - car_width/2 * cos_a),
            (-car_length/2 * cos_a + car_width/2 * sin_a,
             -car_length/2 * sin_a - car_width/2 * cos_a),
            (-car_length/2 * cos_a - car_width/2 * sin_a,
             -car_length/2 * sin_a + car_width/2 * cos_a),
        ]
        
        transformed_points = [(tx + px, ty + py) for px, py in points]
        
        pygame.draw.polygon(self.screen, color, transformed_points)
        pygame.draw.polygon(self.screen, BLACK, transformed_points, 1)
        
        if is_player:
            indicator_radius = 4 * self.scale
            pygame.draw.circle(self.screen, YELLOW, (int(tx), int(ty)), int(indicator_radius))


class Speedometer:
    def __init__(self, x: int, y: int, radius: int):
        self.x = x
        self.y = y
        self.radius = radius
        self.current_speed = 0.0
        self.max_speed = 350.0
    
    def update(self, speed: float) -> None:
        self.current_speed = max(0, min(self.max_speed, speed))
    
    def draw(self, screen: pygame.Surface, font_large: pygame.font.Font, 
             font_medium: pygame.font.Font, font_small: pygame.font.Font) -> None:
        speed_x = self.x - self.radius - 15
        tach_x = self.x + self.radius + 15
        
        self._draw_speed_gauge(screen, speed_x, self.y, font_large, font_small)
        self._draw_tachometer(screen, tach_x, self.y, font_large, font_small)
    
    def _draw_speed_gauge(self, screen: pygame.Surface, cx: int, cy: int,
                           font_large: pygame.font.Font, font_small: pygame.font.Font) -> None:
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
            text_x = cx + (self.radius - 42) * math.cos(angle)
            text_y = cy + (self.radius - 42) * math.sin(angle)
            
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
        
        label_surface = font_large.render(f"{int(self.current_speed)}", True, WHITE)
        label_rect = label_surface.get_rect(center=(cx, cy + self.radius + 20))
        screen.blit(label_surface, label_rect)
        
        unit_surface = font_small.render("km/h", True, LIGHT_GRAY)
        unit_rect = unit_surface.get_rect(center=(cx, cy + self.radius + 42))
        screen.blit(unit_surface, unit_rect)
    
    def _draw_tachometer(self, screen: pygame.Surface, cx: int, cy: int,
                          font_large: pygame.font.Font, font_small: pygame.font.Font) -> None:
        pygame.draw.circle(screen, DARK_GRAY, (cx, cy), self.radius)
        pygame.draw.circle(screen, LIGHT_GRAY, (cx, cy), self.radius, 3)
        
        start_angle = math.radians(210)
        end_angle = math.radians(-30)
        max_rpm = 10000
        
        num_marks = 10
        for i in range(num_marks + 1):
            angle = start_angle + (end_angle - start_angle) * i / num_marks
            
            outer_x = cx + (self.radius - 10) * math.cos(angle)
            outer_y = cy + (self.radius - 10) * math.sin(angle)
            inner_x = cx + (self.radius - 25) * math.cos(angle)
            inner_y = cy + (self.radius - 25) * math.sin(angle)
            
            rpm_value = max_rpm * i / num_marks
            if rpm_value >= 8000:
                color = RED
            elif rpm_value >= 6000:
                color = YELLOW
            else:
                color = WHITE
            
            pygame.draw.line(screen, color, (inner_x, inner_y), (outer_x, outer_y), 2)
            
            text_x = cx + (self.radius - 42) * math.cos(angle)
            text_y = cy + (self.radius - 42) * math.sin(angle)
            
            text_surface = font_small.render(f"{int(rpm_value/1000)}", True, color)
            text_rect = text_surface.get_rect(center=(int(text_x), int(text_y)))
            screen.blit(text_surface, text_rect)
        
        rpm_ratio = 0.0
        rpm = 0.0
        if self.current_speed > 0:
            rpm = 2000 + (self.current_speed / self.max_speed) * 8000
            rpm_ratio = rpm / max_rpm
        
        needle_angle = start_angle + (end_angle - start_angle) * rpm_ratio
        
        needle_length = self.radius - 30
        end_x = cx + needle_length * math.cos(needle_angle)
        end_y = cy + needle_length * math.sin(needle_angle)
        
        if rpm >= 8000:
            needle_color = RED
        elif rpm >= 6000:
            needle_color = YELLOW
        else:
            needle_color = BLUE
        
        pygame.draw.line(screen, needle_color, (cx, cy), (int(end_x), int(end_y)), 3)
        
        pygame.draw.circle(screen, GRAY, (cx, cy), 10)
        pygame.draw.circle(screen, BLACK, (cx, cy), 5)
        
        label_surface = font_large.render(f"{int(rpm/1000)}" if rpm > 0 else "0", True, WHITE)
        label_rect = label_surface.get_rect(center=(cx, cy + self.radius + 20))
        screen.blit(label_surface, label_rect)
        
        unit_surface = font_small.render("x1000 RPM", True, LIGHT_GRAY)
        unit_rect = unit_surface.get_rect(center=(cx, cy + self.radius + 42))
        screen.blit(unit_surface, unit_rect)


class ShiftIndicator:
    def __init__(self, x: int, y: int):
        self.x = x
        self.y = y
        self.rpm = 0.0
        self.max_rpm = 10000
        self.min_shift = 6000
        self.optimal_shift = 7500
        self.max_shift = 9000
    
    def update(self, rpm: float) -> None:
        self.rpm = rpm
    
    def get_light_states(self) -> tuple:
        if self.rpm < self.min_shift:
            return (False, False, False)
        elif self.rpm < self.optimal_shift:
            return (True, False, False)
        elif self.rpm < self.max_shift:
            return (True, True, False)
        else:
            return (True, True, True)
    
    def draw(self, screen: pygame.Surface, font_small: pygame.font.Font) -> None:
        light_radius = 14
        spacing = 35
        
        light_states = self.get_light_states()
        red_on, yellow_on, green_on = light_states
        
        green_x = self.x - spacing
        yellow_x = self.x
        red_x = self.x + spacing
        
        self._draw_light(screen, green_x, self.y, light_radius, GREEN, green_on)
        self._draw_light(screen, yellow_x, self.y, light_radius, YELLOW, yellow_on)
        self._draw_light(screen, red_x, self.y, light_radius, RED, red_on)
        
        label_surface = font_small.render("SHIFT", True, LIGHT_GRAY)
        label_rect = label_surface.get_rect(center=(self.x, self.y + 28))
        screen.blit(label_surface, label_rect)
    
    def _draw_light(self, screen: pygame.Surface, x: int, y: int, 
                     radius: int, color: tuple, is_on: bool) -> None:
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


class ProgressBarWidget:
    def __init__(self, x: int, y: int, width: int, height: int, 
                 label: str, min_val: float = 0.0, max_val: float = 100.0):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.label = label
        self.min_val = min_val
        self.max_val = max_val
        self.value = max_val
    
    def update(self, value: float) -> None:
        self.value = max(self.min_val, min(self.max_val, value))
    
    def get_color(self) -> tuple:
        ratio = (self.value - self.min_val) / (self.max_val - self.min_val)
        if ratio >= 0.7:
            return GREEN
        elif ratio >= 0.4:
            return YELLOW
        else:
            return RED
    
    def draw(self, screen: pygame.Surface, font_small: pygame.font.Font,
             show_percentage: bool = True) -> None:
        pygame.draw.rect(screen, DARK_GRAY, (self.x, self.y, self.width, self.height))
        pygame.draw.rect(screen, BLACK, (self.x, self.y, self.width, self.height), 2)
        
        ratio = (self.value - self.min_val) / (self.max_val - self.min_val)
        fill_width = int((self.width - 4) * ratio)
        
        if fill_width > 0:
            fill_rect = pygame.Rect(
                self.x + 2, self.y + 2, fill_width, self.height - 4
            )
            pygame.draw.rect(screen, self.get_color(), fill_rect)
        
        label_surface = font_small.render(self.label, True, WHITE)
        label_x = self.x + 5
        label_y = self.y - 18
        screen.blit(label_surface, (label_x, label_y))
        
        if show_percentage:
            percentage = int(ratio * 100)
            value_surface = font_small.render(f"{percentage}%", True, WHITE)
            value_x = self.x + self.width - 40
            value_y = self.y - 18
            screen.blit(value_surface, (value_x, value_y))


class TireProgressBar(ProgressBarWidget):
    def __init__(self, x: int, y: int, width: int, height: int, label: str):
        super().__init__(x, y, width, height, label, 0.0, 1.0)
        self.tire_type = "medium"
    
    def draw(self, screen: pygame.Surface, font_small: pygame.font.Font) -> None:
        super().draw(screen, font_small, show_percentage=True)
        
        icon_size = 16
        icon_y = self.y - 20
        
        tire_types = [("soft", "软", RED), ("medium", "中", YELLOW), ("hard", "硬", BLUE)]
        start_x = self.x + 80
        spacing = 40
        
        for i, (tire_id, label, color) in enumerate(tire_types):
            icon_x = start_x + i * spacing
            icon_rect = pygame.Rect(icon_x, icon_y, icon_size, icon_size)
            
            if self.tire_type == tire_id:
                pygame.draw.rect(screen, color, icon_rect)
                pygame.draw.rect(screen, WHITE, icon_rect, 2)
            else:
                pygame.draw.rect(screen, DARK_GRAY, icon_rect)
                pygame.draw.rect(screen, GRAY, icon_rect, 1)
            
            text_surface = font_small.render(label, True, WHITE if self.tire_type == tire_id else LIGHT_GRAY)
            text_rect = text_surface.get_rect(center=(icon_x + icon_size // 2, icon_y + icon_size // 2))
            screen.blit(text_surface, text_rect)


class FuelProgressBar(ProgressBarWidget):
    def __init__(self, x: int, y: int, width: int, height: int, label: str, max_fuel: float = 100.0):
        super().__init__(x, y, width, height, label, 0.0, max_fuel)
        self.max_fuel = max_fuel
    
    def draw(self, screen: pygame.Surface, font_small: pygame.font.Font) -> None:
        pygame.draw.rect(screen, DARK_GRAY, (self.x, self.y, self.width, self.height))
        pygame.draw.rect(screen, BLACK, (self.x, self.y, self.width, self.height), 2)
        
        ratio = (self.value - self.min_val) / (self.max_val - self.min_val)
        fill_width = int((self.width - 4) * ratio)
        
        if fill_width > 0:
            fill_rect = pygame.Rect(
                self.x + 2, self.y + 2, fill_width, self.height - 4
            )
            
            if ratio >= 0.6:
                color = BLUE
            elif ratio >= 0.3:
                color = YELLOW
            else:
                color = RED
            
            pygame.draw.rect(screen, color, fill_rect)
        
        label_surface = font_small.render(self.label, True, WHITE)
        label_x = self.x + 5
        label_y = self.y - 18
        screen.blit(label_surface, (label_x, label_y))
        
        value_surface = font_small.render(f"{self.value:.0f}L", True, WHITE)
        value_x = self.x + self.width - 45
        value_y = self.y - 18
        screen.blit(value_surface, (value_x, value_y))


class GameState:
    def __init__(self):
        self.player_x = 150
        self.player_y = 300
        self.player_angle = 0.0
        self.speed = 0.0
        self.max_speed = 200.0
        self.rpm = 0.0
        
        self.throttle = 0.0
        self.brake = 0.0
        self.steering = 0.0
        
        self.tire_wear = 1.0
        self.fuel_level = 100.0
        self.tire_type = "medium"
        
        self.current_lap = 0
        self.lap_time = 0.0
        self.best_lap = float('inf')
        
        self.is_racing = False
        self.paused = False
        
        self.has_collision = False
        self.collision_penalty_time = 0.0
        
        self.current_track_point_idx = 0
        self.passed_track_points = set()
        
        self.weather_type = random.choice(WEATHER_TYPES)
        self.surface_type = random.choice(TRACK_SURFACE_TYPES)


def get_weather_wear_factor(weather_type: str) -> float:
    if weather_type == 'sunny':
        return 1.2
    elif weather_type == 'rainy':
        return 0.8
    elif weather_type == 'hot':
        return 1.5
    return 1.0


def get_surface_wear_factor(surface_type: str) -> float:
    if surface_type == 'gravel':
        return 1.8
    elif surface_type == 'wet_grass':
        return 0.6
    return 1.0


def load_data(data_dir: str = "data") -> dict:
    if not os.path.exists(data_dir):
        os.makedirs(data_dir)
    
    data = {
        'track_records': {},
        'parts_inventory': {},
        'championship': {}
    }
    
    for key, filename in DATA_FILES.items():
        filepath = os.path.join(data_dir, filename)
        if os.path.exists(filepath):
            try:
                with open(filepath, 'rb') as f:
                    data[key] = pickle.load(f)
            except (EOFError, pickle.PickleError):
                data[key] = {}
    
    if not data['parts_inventory']:
        data['parts_inventory'] = {p['id']: p for p in DEFAULT_PARTS}
    
    if not data['championship']:
        data['championship'] = {t['id']: t for t in DEFAULT_TEAMS}
    
    return data


def save_data(data: dict, data_dir: str = "data") -> bool:
    if not os.path.exists(data_dir):
        os.makedirs(data_dir)
    
    try:
        for key, filename in DATA_FILES.items():
            filepath = os.path.join(data_dir, filename)
            with open(filepath, 'wb') as f:
                pickle.dump(data[key], f)
        return True
    except Exception:
        return False


def format_lap_time(lap_time: float) -> str:
    if lap_time <= 0:
        return "--:--.---"
    minutes = int(lap_time // 60)
    seconds = int(lap_time % 60)
    milliseconds = int((lap_time * 1000) % 1000)
    return f"{minutes}:{seconds:02d}.{milliseconds:03d}"


def main():
    pygame.init()
    pygame.mixer.init()
    
    os.environ['SDL_VIDEO_CENTERED'] = '1'
    
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("赛车改装冠军赛")
    
    clock = pygame.time.Clock()
    
    font_large = pygame.font.Font(None, 48)
    font_medium = pygame.font.Font(None, 36)
    font_small = pygame.font.Font(None, 24)
    font_tiny = pygame.font.Font(None, 18)
    
    game_state = GameState()
    track_renderer = TrackRenderer(screen)
    speedometer = Speedometer(1000, 120, 65)
    shift_indicator = ShiftIndicator(1000, 265)
    
    tire_bar = TireProgressBar(810, 330, 350, 25, "轮胎磨损")
    tire_bar.tire_type = game_state.tire_type
    
    fuel_bar = FuelProgressBar(810, 400, 350, 25, "燃油量", 100.0)
    
    dashboard = DashboardUI(screen)
    
    player_car = Car()
    
    game_data = load_data()
    
    running = True
    show_dashboard = False
    race_finished = False
    
    while running:
        dt = clock.tick(FPS) / 1000.0
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                save_data(game_data)
                running = False
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if show_dashboard:
                        show_dashboard = False
                    else:
                        save_data(game_data)
                        running = False
                
                if event.key == pygame.K_TAB:
                    show_dashboard = not show_dashboard
                
                if event.key == pygame.K_SPACE:
                    game_state.is_racing = not game_state.is_racing
                    if not game_state.is_racing:
                        save_data(game_data)
                
                if event.key in (pygame.K_w, pygame.K_UP):
                    game_state.throttle = 1.0
                if event.key in (pygame.K_s, pygame.K_DOWN):
                    game_state.brake = 1.0
                if event.key in (pygame.K_a, pygame.K_LEFT):
                    game_state.steering = -1.0
                if event.key in (pygame.K_d, pygame.K_RIGHT):
                    game_state.steering = 1.0
                
                if event.key == pygame.K_p:
                    game_state.paused = not game_state.paused
            
            if event.type == pygame.KEYUP:
                if event.key in (pygame.K_w, pygame.K_UP):
                    game_state.throttle = 0.0
                if event.key in (pygame.K_s, pygame.K_DOWN):
                    game_state.brake = 0.0
                if event.key in (pygame.K_a, pygame.K_LEFT):
                    if game_state.steering < 0:
                        game_state.steering = 0.0
                if event.key in (pygame.K_d, pygame.K_RIGHT):
                    if game_state.steering > 0:
                        game_state.steering = 0.0
            
            if show_dashboard:
                action = dashboard.handle_event(event)
                if action == "reset":
                    dashboard.reset_tuning()
                    player_car.engine_hp = 3
                    player_car.gear_ratio = 3
                    player_car.suspension_hardness = 3
                    player_car.aero_downforce = 3
                    player_car.brake_balance = 3
                elif action == "practice":
                    show_dashboard = False
                    game_state.is_racing = True
                    game_state.current_lap = 0
                    game_state.lap_time = 0.0
                    game_state.passed_track_points = set()
                    game_state.current_track_point_idx = 0
                    race_finished = False
                elif action == "qualify":
                    show_dashboard = False
                    game_state.is_racing = True
                    game_state.current_lap = 0
                    game_state.lap_time = 0.0
                    game_state.passed_track_points = set()
                    game_state.current_track_point_idx = 0
                    race_finished = False
        
        player_car.engine_hp = dashboard.engine_slider.value
        player_car.gear_ratio = dashboard.gear_slider.value
        player_car.suspension_hardness = dashboard.suspension_slider.value
        player_car.aero_downforce = dashboard.aero_slider.value
        player_car.brake_balance = dashboard.brake_slider.value
        
        effective_max_speed = player_car.get_max_speed()
        effective_acceleration = player_car.get_acceleration_rate()
        cornering_stability = player_car.get_cornering_stability()
        
        if not game_state.paused and game_state.is_racing and not race_finished:
            max_speed_factor = effective_max_speed / 230.0
            accel_factor = 8.0 / effective_acceleration
            
            if game_state.throttle > 0:
                game_state.speed += (150.0 * max_speed_factor / accel_factor) * dt
            else:
                game_state.speed *= 0.98
            
            if game_state.brake > 0:
                game_state.speed *= (1.0 - game_state.brake * 0.4)
            
            game_state.speed = max(0, min(effective_max_speed, game_state.speed))
            
            if abs(game_state.speed) > 5:
                turn_factor = cornering_stability
                turn_amount = 3.0 * (game_state.speed / effective_max_speed) * turn_factor
                game_state.player_angle += game_state.steering * turn_amount * dt
            
            game_state.player_x += math.cos(game_state.player_angle) * game_state.speed * 0.15 * dt
            game_state.player_y += math.sin(game_state.player_angle) * game_state.speed * 0.15 * dt
            
            closest_idx, closest_point = track_renderer.get_closest_track_point(
                game_state.player_x, game_state.player_y
            )
            
            dist_from_center = track_renderer.get_distance_from_center(
                game_state.player_x, game_state.player_y, closest_point
            )
            
            if dist_from_center > track_renderer.track_width / 2:
                if not game_state.has_collision:
                    game_state.has_collision = True
                    game_state.collision_penalty_time = 3.0
                    game_state.lap_time += 3.0
                    game_state.speed *= 0.7
            else:
                game_state.has_collision = False
            
            if game_state.collision_penalty_time > 0:
                game_state.collision_penalty_time -= dt
                if game_state.collision_penalty_time < 0:
                    game_state.collision_penalty_time = 0
            
            if closest_idx not in game_state.passed_track_points:
                prev_passed = len(game_state.passed_track_points)
                game_state.passed_track_points.add(closest_idx)
                
                num_points = len(track_renderer.track_points)
                if (len(game_state.passed_track_points) > num_points * 0.5 and 
                    closest_idx == 0 and 
                    prev_passed >= num_points - 5):
                    
                    game_state.current_lap += 1
                    
                    if game_state.lap_time < game_state.best_lap:
                        game_state.best_lap = game_state.lap_time
                    
                    track_id = "custom_track"
                    if track_id not in game_data['track_records']:
                        game_data['track_records'][track_id] = {
                            'best_lap': float('inf'),
                            'history': []
                        }
                    
                    if game_state.lap_time < game_data['track_records'][track_id]['best_lap']:
                        game_data['track_records'][track_id]['best_lap'] = game_state.lap_time
                    
                    game_data['track_records'][track_id]['history'].append(game_state.lap_time)
                    if len(game_data['track_records'][track_id]['history']) > 5:
                        game_data['track_records'][track_id]['history'] = \
                            game_data['track_records'][track_id]['history'][-5:]
                    
                    save_data(game_data)
                    
                    game_state.lap_time = 0.0
                    game_state.passed_track_points = set()
                    game_state.passed_track_points.add(0)
            
            if game_state.speed > 0:
                game_state.rpm = 2000 + (game_state.speed / effective_max_speed) * 8000
            else:
                game_state.rpm = 1000
            
            if game_state.speed > 10:
                tire_wear_rate = TIRE_WEAR_RATES[player_car.tire_type]
                weather_factor = get_weather_wear_factor(game_state.weather_type)
                surface_factor = get_surface_wear_factor(game_state.surface_type)
                
                suspension_factor = 1.0 + (player_car.suspension_hardness - 3) * 0.1
                
                total_wear_rate = tire_wear_rate * weather_factor * surface_factor * suspension_factor
                wear_per_frame = (total_wear_rate / 100.0) * (game_state.speed / 100.0) * dt
                
                game_state.tire_wear = max(0.0, game_state.tire_wear - wear_per_frame)
                
                fuel_consumption = 0.01 * (player_car.get_effective_hp() / 550.0) * (game_state.speed / 100.0)
                game_state.fuel_level = max(0.0, game_state.fuel_level - fuel_consumption * dt)
            
            game_state.lap_time += dt
            
            if game_state.fuel_level <= 0 or game_state.tire_wear <= 0:
                game_state.is_racing = False
                race_finished = True
        
        screen.fill(DARK_GRAY)
        
        if show_dashboard:
            dashboard.draw(font_large, font_medium, font_small)
        else:
            track_renderer.draw_track()
            
            track_renderer.draw_car(
                game_state.player_x, 
                game_state.player_y, 
                game_state.player_angle,
                player_car.color,
                is_player=True
            )
            
            pygame.draw.rect(screen, (40, 40, 60), (800, 0, 400, SCREEN_HEIGHT))
            pygame.draw.line(screen, LIGHT_GRAY, (800, 0), (800, SCREEN_HEIGHT), 3)
            
            title_surface = font_large.render("赛车状态", True, WHITE)
            title_rect = title_surface.get_rect(center=(1000, 30))
            screen.blit(title_surface, title_rect)
            
            speedometer.update(game_state.speed)
            speedometer.draw(screen, font_large, font_medium, font_small)
            
            shift_indicator.update(game_state.rpm)
            shift_indicator.draw(screen, font_tiny)
            
            tire_bar.update(game_state.tire_wear)
            tire_bar.tire_type = player_car.tire_type
            tire_bar.draw(screen, font_small)
            
            fuel_bar.update(game_state.fuel_level)
            fuel_bar.draw(screen, font_small)
            
            lap_info_y = 460
            
            lap_label = font_small.render(f"当前圈数: {game_state.current_lap}", True, WHITE)
            screen.blit(lap_label, (810, lap_info_y))
            
            current_time_str = format_lap_time(game_state.lap_time)
            time_label = font_small.render(f"当前圈时: {current_time_str}", True, YELLOW)
            screen.blit(time_label, (810, lap_info_y + 30))
            
            best_time_str = format_lap_time(game_state.best_lap)
            best_label = font_small.render(f"最佳圈时: {best_time_str}", True, GREEN)
            screen.blit(best_label, (810, lap_info_y + 60))
            
            if game_state.has_collision:
                collision_label = font_small.render("碰撞中!", True, RED)
                screen.blit(collision_label, (810, lap_info_y + 90))
            
            weather_label = font_tiny.render(
                f"天气: {game_state.weather_type}  路面: {game_state.surface_type}",
                True, LIGHT_GRAY
            )
            screen.blit(weather_label, (810, lap_info_y + 120))
            
            hint_y = 620
            hint_label = font_tiny.render("控制方式:", True, LIGHT_GRAY)
            screen.blit(hint_label, (810, hint_y))
            
            controls = [
                "W/↑: 加速    S/↓: 刹车",
                "A/←: 左转    D/→: 右转",
                "空格: 开始/停止    P: 暂停",
                "TAB: 切换到调校界面"
            ]
            
            for i, ctrl in enumerate(controls):
                ctrl_label = font_tiny.render(ctrl, True, GRAY)
                screen.blit(ctrl_label, (810, hint_y + 20 + i * 18))
            
            if race_finished:
                overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
                overlay.fill((0, 0, 0, 180))
                screen.blit(overlay, (0, 0))
                
                finish_label = font_large.render("比赛结束!", True, YELLOW)
                finish_rect = finish_label.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 40))
                screen.blit(finish_label, finish_rect)
                
                if game_state.fuel_level <= 0:
                    reason = "燃油耗尽!"
                else:
                    reason = "轮胎磨损过度!"
                reason_label = font_medium.render(reason, True, RED)
                reason_rect = reason_label.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 20))
                screen.blit(reason_label, reason_rect)
        
        pygame.display.flip()
    
    pygame.quit()
    sys.exit()


if __name__ == '__main__':
    main()
