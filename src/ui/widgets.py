"""
UI工具组件
按钮、文本框等通用UI元素
"""
import pygame
from typing import Tuple, Optional, Callable, Any

from config.settings import (
    WHITE, BLACK, GRAY, DARK_GRAY, LIGHT_GRAY,
    RED, GREEN, BLUE, YELLOW
)


class Button:
    def __init__(
        self,
        x: int,
        y: int,
        width: int,
        height: int,
        text: str = "",
        color: Tuple[int, int, int] = GRAY,
        hover_color: Tuple[int, int, int] = LIGHT_GRAY,
        text_color: Tuple[int, int, int] = BLACK,
        font_size: str = "medium",
        callback: Optional[Callable[[], Any]] = None
    ):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.text_color = text_color
        self.font_size = font_size
        self.callback = callback
        
        self.is_hovered = False
        self.is_clicked = False
        self.enabled = True
    
    def draw(self, screen: pygame.Surface, font: pygame.font.Font) -> None:
        if self.is_hovered and self.enabled:
            current_color = self.hover_color
        else:
            current_color = self.color
        
        if not self.enabled:
            current_color = DARK_GRAY
        
        pygame.draw.rect(screen, current_color, self.rect)
        pygame.draw.rect(screen, BLACK, self.rect, 2)
        
        if self.text:
            text_surface = font.render(self.text, True, self.text_color)
            text_rect = text_surface.get_rect(center=self.rect.center)
            screen.blit(text_surface, text_rect)
    
    def handle_event(self, event: pygame.event.Event) -> bool:
        if not self.enabled:
            return False
        
        if event.type == pygame.MOUSEMOTION:
            self.is_hovered = self.rect.collidepoint(event.pos)
        
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1 and self.rect.collidepoint(event.pos):
                self.is_clicked = True
                return True
        
        if event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1 and self.is_clicked:
                self.is_clicked = False
                if self.rect.collidepoint(event.pos):
                    if self.callback:
                        self.callback()
                    return True
        
        return False
    
    def set_enabled(self, enabled: bool) -> None:
        self.enabled = enabled


class Slider:
    def __init__(
        self,
        x: int,
        y: int,
        width: int,
        height: int,
        min_value: float = 0.0,
        max_value: float = 100.0,
        initial_value: float = 50.0,
        color: Tuple[int, int, int] = GRAY,
        handle_color: Tuple[int, int, int] = BLUE
    ):
        self.track_rect = pygame.Rect(x, y + height // 3, width, height // 3)
        self.min_value = min_value
        self.max_value = max_value
        self._value = initial_value
        
        self.color = color
        self.handle_color = handle_color
        
        self.handle_width = 20
        self.handle_height = height
        self._update_handle_rect()
        
        self.is_dragging = False
    
    @property
    def value(self) -> float:
        return self._value
    
    @value.setter
    def value(self, val: float) -> None:
        self._value = max(self.min_value, min(self.max_value, val))
        self._update_handle_rect()
    
    def _update_handle_rect(self) -> None:
        value_ratio = (self._value - self.min_value) / (self.max_value - self.min_value)
        handle_x = self.track_rect.x + int(value_ratio * (self.track_rect.width - self.handle_width))
        handle_y = self.track_rect.y - (self.handle_height - self.track_rect.height) // 2
        self.handle_rect = pygame.Rect(handle_x, handle_y, self.handle_width, self.handle_height)
    
    def draw(self, screen: pygame.Surface) -> None:
        pygame.draw.rect(screen, GRAY, self.track_rect)
        
        pygame.draw.rect(screen, BLACK, self.track_rect, 1)
        
        pygame.draw.rect(screen, self.handle_color, self.handle_rect)
        pygame.draw.rect(screen, BLACK, self.handle_rect, 2)
    
    def handle_event(self, event: pygame.event.Event) -> bool:
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                if self.handle_rect.collidepoint(event.pos) or self.track_rect.collidepoint(event.pos):
                    self.is_dragging = True
                    self._update_value_from_mouse(event.pos)
                    return True
        
        if event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1:
                self.is_dragging = False
        
        if event.type == pygame.MOUSEMOTION:
            if self.is_dragging:
                self._update_value_from_mouse(event.pos)
                return True
        
        return False
    
    def _update_value_from_mouse(self, mouse_pos: Tuple[int, int]) -> None:
        mouse_x = max(self.track_rect.left, min(mouse_pos[0], self.track_rect.right))
        value_ratio = (mouse_x - self.track_rect.x) / (self.track_rect.width - self.handle_width)
        self._value = self.min_value + value_ratio * (self.max_value - self.min_value)
        self._update_handle_rect()


class Label:
    def __init__(
        self,
        x: int,
        y: int,
        text: str = "",
        color: Tuple[int, int, int] = WHITE,
        font_size: str = "medium",
        center: bool = False
    ):
        self.x = x
        self.y = y
        self.text = text
        self.color = color
        self.font_size = font_size
        self.center = center
    
    def draw(self, screen: pygame.Surface, font: pygame.font.Font) -> None:
        text_surface = font.render(self.text, True, self.color)
        
        if self.center:
            text_rect = text_surface.get_rect(center=(self.x, self.y))
            screen.blit(text_surface, text_rect)
        else:
            screen.blit(text_surface, (self.x, self.y))
    
    def set_text(self, text: str) -> None:
        self.text = text


class Panel:
    def __init__(self, x: int, y: int, width: int, height: int, color: Tuple[int, int, int] = DARK_GRAY):
        self.rect = pygame.Rect(x, y, width, height)
        self.color = color
        self.children: list = []
    
    def draw(self, screen: pygame.Surface) -> None:
        pygame.draw.rect(screen, self.color, self.rect)
        pygame.draw.rect(screen, BLACK, self.rect, 2)


class ProgressBar:
    def __init__(
        self,
        x: int,
        y: int,
        width: int,
        height: int,
        min_value: float = 0.0,
        max_value: float = 100.0,
        initial_value: float = 100.0,
        background_color: Tuple[int, int, int] = DARK_GRAY,
        fill_color: Tuple[int, int, int] = GREEN
    ):
        self.rect = pygame.Rect(x, y, width, height)
        self.min_value = min_value
        self.max_value = max_value
        self._value = initial_value
        
        self.background_color = background_color
        self.fill_color = fill_color
    
    @property
    def value(self) -> float:
        return self._value
    
    @value.setter
    def value(self, val: float) -> None:
        self._value = max(self.min_value, min(self.max_value, val))
    
    def draw(self, screen: pygame.Surface) -> None:
        pygame.draw.rect(screen, self.background_color, self.rect)
        pygame.draw.rect(screen, BLACK, self.rect, 1)
        
        fill_ratio = (self._value - self.min_value) / (self.max_value - self.min_value)
        fill_width = int((self.rect.width - 4) * fill_ratio)
        
        if fill_width > 0:
            fill_rect = pygame.Rect(
                self.rect.x + 2,
                self.rect.y + 2,
                fill_width,
                self.rect.height - 4
            )
            pygame.draw.rect(screen, self.fill_color, fill_rect)
