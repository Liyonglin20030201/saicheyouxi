"""
UI仪表盘界面
包含彩色按钮、改装参数滑块等界面元素
"""
import pygame
import math
from typing import Tuple, List, Dict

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


class SliderWidget:
    def __init__(self, x: int, y: int, width: int, height: int, 
                 label: str, min_val: int = 1, max_val: int = 5, initial_val: int = 3):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.label = label
        self.min_val = min_val
        self.max_val = max_val
        self.value = initial_val
        
        self.slider_width = 200
        self.handle_width = 20
        self.is_dragging = False
        
        self._update_handle_pos()
    
    def _update_handle_pos(self) -> None:
        value_range = self.max_val - self.min_val
        if value_range == 0:
            ratio = 0
        else:
            ratio = (self.value - self.min_val) / value_range
        
        slider_x = self.x + 120
        self.handle_x = slider_x + int(ratio * (self.slider_width - self.handle_width))
        self.handle_rect = pygame.Rect(self.handle_x, self.y + 5, self.handle_width, self.height - 10)
    
    def draw(self, screen: pygame.Surface, font: pygame.font.Font) -> None:
        label_surface = font.render(self.label, True, WHITE)
        screen.blit(label_surface, (self.x + 10, self.y + 8))
        
        slider_x = self.x + 120
        slider_rect = pygame.Rect(slider_x, self.y + 10, self.slider_width, self.height - 20)
        pygame.draw.rect(screen, DARK_GRAY, slider_rect)
        pygame.draw.rect(screen, BLACK, slider_rect, 2)
        
        fill_rect = pygame.Rect(
            slider_x + 2,
            slider_rect.y + 2,
            self.handle_x - slider_x + self.handle_width - 2,
            slider_rect.height - 4
        )
        
        if self.value >= 4:
            fill_color = RED
        elif self.value >= 3:
            fill_color = YELLOW
        else:
            fill_color = GREEN
        
        if fill_rect.width > 0:
            pygame.draw.rect(screen, fill_color, fill_rect)
        
        pygame.draw.rect(screen, LIGHT_GRAY, self.handle_rect)
        pygame.draw.rect(screen, BLACK, self.handle_rect, 2)
        
        value_surface = font.render(f"{self.value}", True, WHITE)
        value_x = slider_x + self.slider_width + 15
        screen.blit(value_surface, (value_x, self.y + 8))
        
        for i in range(self.min_val, self.max_val + 1):
            tick_x = slider_x + int((i - self.min_val) / (self.max_val - self.min_val) * (self.slider_width - 1))
            pygame.draw.line(screen, LIGHT_GRAY, (tick_x, self.y + 8), (tick_x, self.y + 12), 1)
    
    def handle_event(self, event: pygame.event.Event) -> bool:
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                slider_x = self.x + 120
                slider_rect = pygame.Rect(slider_x - 10, self.y, self.slider_width + 20, self.height)
                
                if slider_rect.collidepoint(event.pos):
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
        slider_x = self.x + 120
        slider_end = slider_x + self.slider_width - self.handle_width
        
        clamped_x = max(slider_x, min(mouse_pos[0], slider_end))
        
        value_range = self.max_val - self.min_val
        pixel_range = slider_end - slider_x
        
        if pixel_range > 0:
            ratio = (clamped_x - slider_x) / pixel_range
            raw_value = self.min_val + ratio * value_range
            self.value = round(raw_value)
            self.value = max(self.min_val, min(self.max_val, self.value))
        
        self._update_handle_pos()


class DashboardUI:
    def __init__(self, screen: pygame.Surface):
        self.screen = screen
        self.screen_width = 1200
        self.screen_height = 800
        
        self.engine_level = 3
        self.gear_level = 3
        self.suspension_level = 3
        self.aero_level = 3
        self.brake_level = 3
        
        self.tire_type = "medium"
        self.fuel_level = 100.0
        
        self._create_widgets()
        self._create_sliders()
    
    def _create_widgets(self) -> None:
        button_width = 150
        button_height = 50
        
        start_y = 50
        spacing = 20
        
        self.buttons = []
        
        self.buy_parts_btn = {
            'rect': pygame.Rect(900, start_y, button_width, button_height),
            'color': YELLOW,
            'hover_color': (255, 230, 0),
            'label': '购买零件',
            'sub_label': '1000',
            'hovered': False
        }
        self.buttons.append(self.buy_parts_btn)
        
        self.install_parts_btn = {
            'rect': pygame.Rect(900, start_y + button_height + spacing, button_width, button_height),
            'color': PURPLE,
            'hover_color': (160, 32, 240),
            'label': '装配零件',
            'hovered': False
        }
        self.buttons.append(self.install_parts_btn)
        
        self.reset_btn = {
            'rect': pygame.Rect(900, start_y + (button_height + spacing) * 2, button_width, button_height),
            'color': RED,
            'hover_color': (200, 0, 0),
            'label': '重置调校',
            'hovered': False
        }
        self.buttons.append(self.reset_btn)
        
        self.practice_btn = {
            'rect': pygame.Rect(900, start_y + (button_height + spacing) * 3, button_width, button_height),
            'color': GREEN,
            'hover_color': (0, 200, 0),
            'label': '开始练习赛',
            'hovered': False
        }
        self.buttons.append(self.practice_btn)
        
        self.qualify_btn = {
            'rect': pygame.Rect(900, start_y + (button_height + spacing) * 4, button_width, button_height),
            'color': BLUE,
            'hover_color': (0, 0, 200),
            'label': '进入排位赛',
            'hovered': False
        }
        self.buttons.append(self.qualify_btn)
    
    def _create_sliders(self) -> None:
        slider_x = 650
        slider_width = 200
        slider_height = 35
        start_y = 400
        spacing = 50
        
        self.sliders = []
        
        self.engine_slider = SliderWidget(
            slider_x, start_y, slider_width, slider_height,
            "引擎马力", 1, 5, self.engine_level
        )
        self.sliders.append(self.engine_slider)
        
        self.gear_slider = SliderWidget(
            slider_x, start_y + spacing, slider_width, slider_height,
            "变速箱齿比", 1, 5, self.gear_level
        )
        self.sliders.append(self.gear_slider)
        
        self.suspension_slider = SliderWidget(
            slider_x, start_y + spacing * 2, slider_width, slider_height,
            "悬挂硬度", 1, 5, self.suspension_level
        )
        self.sliders.append(self.suspension_slider)
        
        self.aero_slider = SliderWidget(
            slider_x, start_y + spacing * 3, slider_width, slider_height,
            "下压力", 1, 5, self.aero_level
        )
        self.sliders.append(self.aero_slider)
        
        self.brake_slider = SliderWidget(
            slider_x, start_y + spacing * 4, slider_width, slider_height,
            "刹车平衡", 1, 5, self.brake_level
        )
        self.sliders.append(self.brake_slider)
    
    def update_values_from_sliders(self) -> None:
        self.engine_level = self.engine_slider.value
        self.gear_level = self.gear_slider.value
        self.suspension_level = self.suspension_slider.value
        self.aero_level = self.aero_slider.value
        self.brake_level = self.brake_slider.value
    
    def draw(self, font_large: pygame.font.Font, font_medium: pygame.font.Font, 
             font_small: pygame.font.Font) -> None:
        panel_rect = pygame.Rect(600, 350, 550, 380)
        pygame.draw.rect(self.screen, DARK_GRAY, panel_rect)
        pygame.draw.rect(self.screen, LIGHT_GRAY, panel_rect, 2)
        
        title_surface = font_large.render("改装参数设置", True, WHITE)
        title_rect = title_surface.get_rect(center=(panel_rect.centerx, panel_rect.y + 25))
        self.screen.blit(title_surface, title_rect)
        
        for slider in self.sliders:
            slider.draw(self.screen, font_small)
        
        self._draw_tire_selector(font_small)
        self._draw_buttons(font_small)
    
    def _draw_tire_selector(self, font: pygame.font.Font) -> None:
        panel_x = 650
        panel_y = 350 + 320
        panel_width = 250
        panel_height = 40
        
        tire_rect = pygame.Rect(panel_x, panel_y, panel_width, panel_height)
        pygame.draw.rect(self.screen, GRAY, tire_rect)
        pygame.draw.rect(self.screen, BLACK, tire_rect, 1)
        
        tire_types = [("soft", "软胎", RED), 
                      ("medium", "中性胎", YELLOW), 
                      ("hard", "硬胎", BLUE)]
        
        start_x = panel_x + 20
        spacing = 80
        
        for i, (tire_id, label, color) in enumerate(tire_types):
            btn_x = start_x + i * spacing
            btn_rect = pygame.Rect(btn_x, panel_y + 5, 70, 30)
            
            if self.tire_type == tire_id:
                pygame.draw.rect(self.screen, color, btn_rect)
                pygame.draw.rect(self.screen, WHITE, btn_rect, 2)
                text_color = BLACK if color in [YELLOW] else WHITE
            else:
                pygame.draw.rect(self.screen, DARK_GRAY, btn_rect)
                pygame.draw.rect(self.screen, GRAY, btn_rect, 1)
                text_color = LIGHT_GRAY
            
            text_surface = font.render(label, True, text_color)
            text_rect = text_surface.get_rect(center=btn_rect.center)
            self.screen.blit(text_surface, text_rect)
    
    def _draw_buttons(self, font: pygame.font.Font) -> None:
        for btn in self.buttons:
            rect = btn['rect']
            color = btn['hover_color'] if btn['hovered'] else btn['color']
            
            pygame.draw.rect(self.screen, color, rect)
            pygame.draw.rect(self.screen, BLACK, rect, 2)
            
            text_surface = font.render(btn['label'], True, BLACK)
            text_rect = text_surface.get_rect(center=rect.center)
            
            if 'sub_label' in btn:
                text_rect.centery = rect.centery - 8
                self.screen.blit(text_surface, text_rect)
                
                sub_surface = font.render(btn['sub_label'], True, BLACK)
                sub_rect = sub_surface.get_rect(centerx=rect.centerx, centery=rect.centery + 12)
                self.screen.blit(sub_surface, sub_rect)
            else:
                self.screen.blit(text_surface, text_rect)
    
    def handle_event(self, event: pygame.event.Event) -> str:
        if event.type == pygame.MOUSEMOTION:
            mouse_pos = event.pos
            for btn in self.buttons:
                btn['hovered'] = btn['rect'].collidepoint(mouse_pos)
        
        if event.type == pygame.MOUSEBUTTONDOWN:
            mouse_pos = event.pos
            for i, btn in enumerate(self.buttons):
                if btn['rect'].collidepoint(mouse_pos):
                    if i == 0:
                        return "buy_parts"
                    elif i == 1:
                        return "install_parts"
                    elif i == 2:
                        return "reset"
                    elif i == 3:
                        return "practice"
                    elif i == 4:
                        return "qualify"
        
        for slider in self.sliders:
            slider.handle_event(event)
        
        self.update_values_from_sliders()
        
        return ""
    
    def reset_tuning(self) -> None:
        self.engine_level = 3
        self.gear_level = 3
        self.suspension_level = 3
        self.aero_level = 3
        self.brake_level = 3
        
        self.engine_slider.value = 3
        self.gear_slider.value = 3
        self.suspension_slider.value = 3
        self.aero_slider.value = 3
        self.brake_slider.value = 3
        
        for slider in self.sliders:
            slider._update_handle_pos()
