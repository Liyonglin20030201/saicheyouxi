"""
赛道生成和渲染
"""
import pygame
import math
from typing import List, Tuple, Optional, Dict
from dataclasses import dataclass

from config.settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT,
    WHITE, BLACK, GRAY, DARK_GRAY, LIGHT_GRAY,
    RED, GREEN, BLUE, YELLOW, BROWN, GREEN_GRASS, ORANGE
)


@dataclass
class TrackPoint:
    x: float
    y: float
    width: float = 20.0
    is_corner: bool = False
    corner_radius: float = 0.0
    angle: float = 0.0


class TrackGenerator:
    @staticmethod
    def generate_circular_track(center_x: float, center_y: float, radius: float, 
                                 num_points: int = 36) -> List[TrackPoint]:
        points = []
        for i in range(num_points):
            angle = 2 * math.pi * i / num_points
            x = center_x + radius * math.cos(angle)
            y = center_y + radius * math.sin(angle)
            
            next_angle = 2 * math.pi * (i + 1) / num_points
            dx = math.cos(next_angle) - math.cos(angle)
            dy = math.sin(next_angle) - math.sin(angle)
            point_angle = math.atan2(dy, dx)
            
            points.append(TrackPoint(x=x, y=y, angle=point_angle, is_corner=True))
        
        return points
    
    @staticmethod
    def generate_oval_track(center_x: float, center_y: float, 
                             width: float, height: float,
                             num_points: int = 40) -> List[TrackPoint]:
        points = []
        
        straight_length = width - height
        corner_radius = height / 2
        
        num_straight = num_points // 4
        num_corner = num_points // 4
        
        for i in range(num_straight):
            t = i / num_straight
            x = center_x - straight_length/2 + t * straight_length
            y = center_y - height/2
            points.append(TrackPoint(x=x, y=y, angle=0, is_corner=False))
        
        for i in range(num_corner):
            angle = -math.pi/2 + math.pi/2 * i / num_corner
            x = center_x + straight_length/2 + corner_radius * math.cos(angle)
            y = center_y + corner_radius * math.sin(angle)
            points.append(TrackPoint(x=x, y=y, angle=angle + math.pi/2, is_corner=True, corner_radius=corner_radius))
        
        for i in range(num_straight):
            t = i / num_straight
            x = center_x + straight_length/2 - t * straight_length
            y = center_y + height/2
            points.append(TrackPoint(x=x, y=y, angle=math.pi, is_corner=False))
        
        for i in range(num_corner):
            angle = math.pi/2 + math.pi/2 * i / num_corner
            x = center_x - straight_length/2 + corner_radius * math.cos(angle)
            y = center_y + corner_radius * math.sin(angle)
            points.append(TrackPoint(x=x, y=y, angle=angle + math.pi/2, is_corner=True, corner_radius=corner_radius))
        
        return points
    
    @staticmethod
    def generate_complex_track(num_points: int = 50) -> List[TrackPoint]:
        points = []
        
        segments = [
            {'type': 'straight', 'start': (100, 300), 'end': (400, 300)},
            {'type': 'curve', 'center': (400, 200), 'radius': 100, 'start_angle': math.pi/2, 'end_angle': 0},
            {'type': 'straight', 'start': (400, 100), 'end': (700, 100)},
            {'type': 'curve', 'center': (700, 200), 'radius': 100, 'start_angle': -math.pi/2, 'end_angle': 0},
            {'type': 'straight', 'start': (800, 200), 'end': (800, 500)},
            {'type': 'curve', 'center': (700, 500), 'radius': 100, 'start_angle': 0, 'end_angle': math.pi/2},
            {'type': 'straight', 'start': (700, 600), 'end': (400, 600)},
            {'type': 'curve', 'center': (400, 500), 'radius': 100, 'start_angle': math.pi/2, 'end_angle': math.pi},
            {'type': 'straight', 'start': (300, 500), 'end': (300, 400)},
            {'type': 'curve', 'center': (400, 400), 'radius': 100, 'start_angle': math.pi, 'end_angle': 3*math.pi/2},
        ]
        
        for segment in segments:
            if segment['type'] == 'straight':
                x1, y1 = segment['start']
                x2, y2 = segment['end']
                angle = math.atan2(y2 - y1, x2 - x1)
                
                for i in range(5):
                    t = i / 5
                    x = x1 + t * (x2 - x1)
                    y = y1 + t * (y2 - y1)
                    points.append(TrackPoint(x=x, y=y, angle=angle, is_corner=False))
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
                
                for i in range(8):
                    t = i / 8
                    angle = start + t * diff
                    x = cx + r * math.cos(angle)
                    y = cy + r * math.sin(angle)
                    points.append(TrackPoint(x=x, y=y, angle=angle + math.pi/2, is_corner=True, corner_radius=r))
        
        return points


class TrackRenderer:
    def __init__(self, screen: pygame.Surface):
        self.screen = screen
        self.track_points: List[TrackPoint] = []
        self.track_width = 30
        self.surface: Optional[pygame.Surface] = None
        
        self.offset_x = 0
        self.offset_y = 0
        self.scale = 1.0
    
    def set_track_points(self, points: List[TrackPoint]) -> None:
        self.track_points = points
    
    def _get_track_bounds(self) -> Tuple[float, float, float, float]:
        if not self.track_points:
            return (0, 0, SCREEN_WIDTH, SCREEN_HEIGHT)
        
        xs = [p.x for p in self.track_points]
        ys = [p.y for p in self.track_points]
        
        return (min(xs), min(ys), max(xs), max(ys))
    
    def calculate_viewport(self) -> None:
        if not self.track_points:
            return
        
        min_x, min_y, max_x, max_y = self._get_track_bounds()
        
        track_width = max_x - min_x + self.track_width * 2
        track_height = max_y - min_y + self.track_width * 2
        
        scale_x = (SCREEN_WIDTH - 400) / track_width
        scale_y = SCREEN_HEIGHT / track_height
        self.scale = min(scale_x, scale_y, 1.0)
        
        scaled_width = track_width * self.scale
        scaled_height = track_height * self.scale
        
        self.offset_x = (SCREEN_WIDTH - 400 - scaled_width) / 2 - min_x * self.scale
        self.offset_y = (SCREEN_HEIGHT - scaled_height) / 2 - min_y * self.scale
    
    def transform_point(self, x: float, y: float) -> Tuple[float, float]:
        return (x * self.scale + self.offset_x, y * self.scale + self.offset_y)
    
    def transform_radius(self, radius: float) -> float:
        return radius * self.scale
    
    def draw_track(self) -> None:
        if len(self.track_points) < 2:
            return
        
        self.calculate_viewport()
        
        pygame.draw.rect(self.screen, GREEN_GRASS, (0, 0, SCREEN_WIDTH - 395, SCREEN_HEIGHT))
        
        outer_points = []
        inner_points = []
        
        for i, point in enumerate(self.track_points):
            next_idx = (i + 1) % len(self.track_points)
            next_point = self.track_points[next_idx]
            
            dx = next_point.x - point.x
            dy = next_point.y - point.y
            length = math.hypot(dx, dy)
            
            if length > 0:
                nx = -dy / length
                ny = dx / length
            else:
                nx = math.cos(point.angle + math.pi/2)
                ny = math.sin(point.angle + math.pi/2)
            
            outer_x = point.x + nx * self.track_width / 2
            outer_y = point.y + ny * self.track_width / 2
            inner_x = point.x - nx * self.track_width / 2
            inner_y = point.y - ny * self.track_width / 2
            
            outer_points.append(self.transform_point(outer_x, outer_y))
            inner_points.append(self.transform_point(inner_x, inner_y))
        
        all_points = outer_points + list(reversed(inner_points))
        
        if len(all_points) >= 3:
            pygame.draw.polygon(self.screen, DARK_GRAY, all_points)
            pygame.draw.lines(self.screen, BLACK, True, outer_points, 2)
            pygame.draw.lines(self.screen, BLACK, True, inner_points, 2)
        
        for i in range(0, len(self.track_points), 4):
            point = self.track_points[i]
            
            dx = math.cos(point.angle)
            dy = math.sin(point.angle)
            nx = -dy
            ny = dx
            
            for side in [-1, 1]:
                for curb_i in range(3):
                    if (i // 4 + curb_i) % 2 == 0:
                        color = RED
                    else:
                        color = WHITE
                    
                    x = point.x + nx * self.track_width / 2 * side
                    y = point.y + ny * self.track_width / 2 * side
                    
                    x1 = x + dx * 5 * side
                    y1 = y + dy * 5 * side
                    x2 = x - dx * 5 * side
                    y2 = y - dy * 5 * side
                    
                    tx1, ty1 = self.transform_point(x1, y1)
                    tx2, ty2 = self.transform_point(x2, y2)
                    
                    pygame.draw.line(self.screen, color, (tx1, ty1), (tx2, ty2), 3)
        
        if self.track_points:
            start_point = self.track_points[0]
            next_point = self.track_points[1]
            
            dx = next_point.x - start_point.x
            dy = next_point.y - start_point.y
            length = math.hypot(dx, dy)
            
            if length > 0:
                nx = -dy / length
                ny = dx / length
            else:
                nx = math.cos(start_point.angle + math.pi/2)
                ny = math.sin(start_point.angle + math.pi/2)
            
            line_start = (
                start_point.x + nx * self.track_width / 2,
                start_point.y + ny * self.track_width / 2
            )
            line_end = (
                start_point.x - nx * self.track_width / 2,
                start_point.y - ny * self.track_width / 2
            )
            
            ts1 = self.transform_point(*line_start)
            te1 = self.transform_point(*line_end)
            
            pygame.draw.line(self.screen, WHITE, ts1, te1, 4)
            
            stripe_width = 8 / self.scale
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
                    
                    pygame.draw.line(self.screen, BLACK, ts, te, 4)
    
    def draw_car(self, x: float, y: float, angle: float, color: Tuple[int, int, int], 
                  is_player: bool = False) -> None:
        tx, ty = self.transform_point(x, y)
        
        car_length = 15 * self.scale
        car_width = 8 * self.scale
        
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
            indicator_radius = 3 * self.scale
            pygame.draw.circle(self.screen, YELLOW, (int(tx), int(ty)), int(indicator_radius))
    
    def get_closest_track_point(self, x: float, y: float) -> Tuple[TrackPoint, float]:
        if not self.track_points:
            return TrackPoint(x=0, y=0), 0
        
        closest_idx = 0
        min_dist = float('inf')
        
        for i, point in enumerate(self.track_points):
            dist = math.hypot(point.x - x, point.y - y)
            if dist < min_dist:
                min_dist = dist
                closest_idx = i
        
        return self.track_points[closest_idx], min_dist
    
    def check_track_boundary(self, x: float, y: float) -> bool:
        point, dist = self.get_closest_track_point(x, y)
        return dist > self.track_width / 2 - 2


class CarPhysics:
    def __init__(self, track_renderer: TrackRenderer):
        self.track_renderer = track_renderer
        
        self.x: float = 0
        self.y: float = 0
        self.angle: float = 0
        
        self.speed: float = 0
        self.max_speed: float = 5.0
        self.acceleration: float = 0.15
        self.friction: float = 0.98
        self.turn_speed: float = 0.05
        
        self.rpm: float = 0
        self.max_rpm: float = 10000
        self.current_gear: int = 1
        self.max_gears: int = 6
    
    def set_position(self, x: float, y: float) -> None:
        self.x = x
        self.y = y
    
    def set_angle(self, angle: float) -> None:
        self.angle = angle
    
    def update(self, throttle: float, steering: float, brake: float, dt: float) -> None:
        if throttle > 0:
            self.speed += self.acceleration * throttle
        else:
            self.speed *= self.friction
        
        if brake > 0:
            self.speed *= (1.0 - brake * 0.3)
        
        self.speed = max(-self.max_speed * 0.3, min(self.max_speed, self.speed))
        
        if abs(self.speed) > 0.1:
            turn_amount = self.turn_speed * (self.speed / self.max_speed)
            self.angle += steering * turn_amount
        
        self.x += math.cos(self.angle) * self.speed
        self.y += math.sin(self.angle) * self.speed
        
        self._update_rpm()
    
    def _update_rpm(self) -> None:
        speed_ratio = abs(self.speed) / self.max_speed
        
        min_rpm = 1000
        max_rpm = self.max_rpm
        
        rpm_range = min_rpm + (max_rpm - min_rpm) * (self.current_gear / self.max_gears)
        
        rpm_for_speed = min_rpm + (rpm_range - min_rpm) * speed_ratio
        
        self.rpm += (rpm_for_speed - self.rpm) * 0.1
    
    def shift_up(self) -> bool:
        if self.current_gear < self.max_gears:
            self.current_gear += 1
            self.rpm *= 0.6
            return True
        return False
    
    def shift_down(self) -> bool:
        if self.current_gear > 1:
            self.current_gear -= 1
            self.rpm *= 1.4
            return True
        return False
    
    def get_shift_zone(self) -> Tuple[float, float]:
        gear_ratio = self.current_gear / self.max_gears
        min_shift = 6000 + (gear_ratio * 1000)
        max_shift = 8500 + (gear_ratio * 500)
        return (min_shift, max_shift)
    
    def is_in_shift_zone(self) -> bool:
        min_shift, max_shift = self.get_shift_zone()
        return min_shift <= self.rpm <= max_shift
