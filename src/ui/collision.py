"""
碰撞检测模块
使用圆形碰撞框与赛道边缘线条进行精确判断
"""
import pygame
import math
from typing import List, Tuple, Optional
from dataclasses import dataclass

from config.settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT,
    WHITE, BLACK, GRAY, RED, GREEN, BLUE, YELLOW
)


@dataclass
class Circle:
    x: float
    y: float
    radius: float


@dataclass
class LineSegment:
    x1: float
    y1: float
    x2: float
    y2: float


class CollisionDetector:
    def __init__(self):
        self.track_boundaries: List[LineSegment] = []
        self.collision_penalty: float = 5.0
        self.tire_wear_penalty: float = 0.1
    
    def set_track_boundaries(self, boundaries: List[LineSegment]) -> None:
        self.track_boundaries = boundaries
    
    def point_to_line_distance(self, point: Tuple[float, float], line: LineSegment) -> Tuple[float, Tuple[float, float]]:
        px, py = point
        
        dx = line.x2 - line.x1
        dy = line.y2 - line.y1
        
        if dx == 0 and dy == 0:
            dist = math.hypot(px - line.x1, py - line.y1)
            return dist, (line.x1, line.y1)
        
        t = ((px - line.x1) * dx + (py - line.y1) * dy) / (dx * dx + dy * dy)
        t = max(0, min(1, t))
        
        closest_x = line.x1 + t * dx
        closest_y = line.y1 + t * dy
        
        dist = math.hypot(px - closest_x, py - closest_y)
        
        return dist, (closest_x, closest_y)
    
    def circle_line_collision(self, circle: Circle, line: LineSegment) -> Tuple[bool, float, Tuple[float, float]]:
        dist, closest_point = self.point_to_line_distance((circle.x, circle.y), line)
        
        if dist <= circle.radius:
            overlap = circle.radius - dist
            return True, overlap, closest_point
        
        return False, 0.0, (0, 0)
    
    def circle_circle_collision(self, c1: Circle, c2: Circle) -> Tuple[bool, float, Tuple[float, float]]:
        dist = math.hypot(c1.x - c2.x, c1.y - c2.y)
        min_dist = c1.radius + c2.radius
        
        if dist <= min_dist:
            overlap = min_dist - dist
            
            if dist > 0:
                nx = (c2.x - c1.x) / dist
                ny = (c2.y - c1.y) / dist
            else:
                nx, ny = 1.0, 0.0
            
            contact_point = (c1.x + nx * c1.radius, c1.y + ny * c1.radius)
            
            return True, overlap, contact_point
        
        return False, 0.0, (0, 0)
    
    def check_track_collision(self, car_x: float, car_y: float, car_radius: float) -> Tuple[bool, float, Tuple[float, float]]:
        car_circle = Circle(car_x, car_y, car_radius)
        
        max_overlap = 0.0
        closest_point = (0.0, 0.0)
        collided = False
        
        for boundary in self.track_boundaries:
            is_colliding, overlap, contact = self.circle_line_collision(car_circle, boundary)
            
            if is_colliding and overlap > max_overlap:
                max_overlap = overlap
                closest_point = contact
                collided = True
        
        return collided, max_overlap, closest_point
    
    def check_car_collision(self, car1: Tuple[float, float, float], 
                             car2: Tuple[float, float, float]) -> Tuple[bool, float, Tuple[float, float]]:
        c1 = Circle(car1[0], car1[1], car1[2])
        c2 = Circle(car2[0], car2[1], car2[2])
        
        return self.circle_circle_collision(c1, c2)
    
    def get_collision_response(self, car_x: float, car_y: float, 
                                collision_point: Tuple[float, float]) -> Tuple[float, float]:
        dx = car_x - collision_point[0]
        dy = car_y - collision_point[1]
        
        dist = math.hypot(dx, dy)
        if dist > 0:
            return (dx / dist, dy / dist)
        
        return (0.0, 0.0)


class CollisionManager:
    def __init__(self):
        self.detector = CollisionDetector()
        self.collision_events: List[dict] = []
        
        self.track_penalty_seconds = 5.0
        self.track_tire_wear = 0.1
        
        self.car_penalty_seconds = 3.0
        self.car_tire_wear = 0.05
    
    def set_track_boundaries_from_points(self, inner_points: List[Tuple[float, float]],
                                         outer_points: List[Tuple[float, float]]) -> None:
        boundaries = []
        
        for i in range(len(inner_points)):
            next_i = (i + 1) % len(inner_points)
            boundaries.append(LineSegment(
                inner_points[i][0], inner_points[i][1],
                inner_points[next_i][0], inner_points[next_i][1]
            ))
        
        for i in range(len(outer_points)):
            next_i = (i + 1) % len(outer_points)
            boundaries.append(LineSegment(
                outer_points[i][0], outer_points[i][1],
                outer_points[next_i][0], outer_points[next_i][1]
            ))
        
        self.detector.set_track_boundaries(boundaries)
    
    def check_and_handle_track_collision(self, car, physics, car_radius: float = 10.0) -> bool:
        collided, overlap, contact = self.detector.check_track_collision(
            physics.x, physics.y, car_radius
        )
        
        if collided:
            car.collision_penalty += self.track_penalty_seconds
            car.tire_wear = max(0, car.tire_wear - self.track_tire_wear)
            
            normal = self.detector.get_collision_response(physics.x, physics.y, contact)
            physics.x += normal[0] * overlap
            physics.y += normal[1] * overlap
            
            physics.speed *= 0.5
            
            self.collision_events.append({
                'type': 'track',
                'position': (physics.x, physics.y),
                'penalty': self.track_penalty_seconds
            })
            
            return True
        
        return False
    
    def check_and_handle_car_collision(self, car1, physics1, 
                                        car2, physics2,
                                        car_radius: float = 10.0) -> bool:
        collided, overlap, contact = self.detector.check_car_collision(
            (physics1.x, physics1.y, car_radius),
            (physics2.x, physics2.y, car_radius)
        )
        
        if collided:
            car1.collision_penalty += self.car_penalty_seconds
            car2.collision_penalty += self.car_penalty_seconds
            
            car1.tire_wear = max(0, car1.tire_wear - self.car_tire_wear)
            car2.tire_wear = max(0, car2.tire_wear - self.car_tire_wear)
            
            normal1 = self.detector.get_collision_response(physics1.x, physics1.y, contact)
            normal2 = (-normal1[0], -normal1[1])
            
            physics1.x += normal1[0] * overlap / 2
            physics1.y += normal1[1] * overlap / 2
            
            physics2.x += normal2[0] * overlap / 2
            physics2.y += normal2[1] * overlap / 2
            
            temp_speed = physics1.speed
            physics1.speed = physics2.speed * 0.7
            physics2.speed = temp_speed * 0.7
            
            self.collision_events.append({
                'type': 'car',
                'position': (physics1.x, physics1.y),
                'penalty': self.car_penalty_seconds
            })
            
            return True
        
        return False
    
    def get_and_clear_events(self) -> List[dict]:
        events = self.collision_events.copy()
        self.collision_events.clear()
        return events
