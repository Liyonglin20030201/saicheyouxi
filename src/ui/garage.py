"""
车库界面 - 赛车调校
"""
import pygame
from typing import Dict, List

from config.settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT, 
    WHITE, BLACK, GRAY, DARK_GRAY, LIGHT_GRAY,
    RED, GREEN, BLUE, YELLOW, ORANGE,
    TIRE_TYPES, TIRE_NAMES,
    PARAMETER_LEVELS
)
from src.ui.widgets import Button, Label, Slider, ProgressBar
from src.core.game import Game
from src.modules.setup_manager import SetupManager, ParameterType, PARAMETER_NAMES, PARAMETER_DESCRIPTIONS
from src.models.game_state import GameState


class GarageMenu:
    def __init__(self, game: Game, can_start_race: bool = False):
        self.game = game
        self.screen = game.screen
        self.running = True
        self.can_start_race = can_start_race
        
        self.setup_manager = SetupManager(self.game.game_data.player_car)
        self.setup_manager.save_current_setup()
        
        self.selected_param_index = 0
        self.parameters = list(ParameterType)
        
        self.selected_tire_index = TIRE_TYPES.index(self.game.game_data.player_car.tire_type)
        self.selected_fuel_index = 4
        
        self._create_widgets()
    
    def _create_widgets(self) -> None:
        button_width = 180
        button_height = 40
        
        self.title_label = Label(
            SCREEN_WIDTH // 2, 30,
            text="车库 - 赛车调校",
            color=WHITE,
            font_size="large",
            center=True
        )
        
        self.param_labels: List[Label] = []
        self.param_buttons: Dict[ParameterType, List[Button]] = {}
        
        start_y = 80
        param_height = 70
        param_width = 500
        param_x = 30
        
        for i, param_type in enumerate(self.parameters):
            y_pos = start_y + i * param_height
            
            param_info = self.setup_manager.get_parameter(param_type)
            
            name_label = Label(
                param_x + 10, y_pos + 5,
                text=PARAMETER_NAMES[param_type],
                color=WHITE,
                font_size="medium"
            )
            self.param_labels.append(name_label)
            
            desc_label = Label(
                param_x + 10, y_pos + 28,
                text=PARAMETER_DESCRIPTIONS[param_type],
                color=LIGHT_GRAY,
                font_size="tiny"
            )
            self.param_labels.append(desc_label)
            
            value_label = Label(
                param_x + param_width - 150, y_pos + 10,
                text=f"等级 {param_info.current_level}",
                color=YELLOW,
                font_size="medium"
            )
            self.param_labels.append(value_label)
            
            decrease_btn = Button(
                param_x + param_width - 100, y_pos + 5,
                40, button_height,
                text="-",
                color=RED,
                hover_color=(200, 0, 0),
                callback=lambda t=param_type: self._decrease_param(t)
            )
            
            increase_btn = Button(
                param_x + param_width - 50, y_pos + 5,
                40, button_height,
                text="+",
                color=GREEN,
                hover_color=(0, 200, 0),
                callback=lambda t=param_type: self._increase_param(t)
            )
            
            self.param_buttons[param_type] = [decrease_btn, increase_btn]
        
        self.tire_title = Label(
            param_x + 10, start_y + 5 * param_height + 10,
            text="轮胎选择:",
            color=WHITE,
            font_size="medium"
        )
        
        self.tire_buttons: List[Button] = []
        for i, tire_type in enumerate(TIRE_TYPES):
            btn = Button(
                param_x + 10 + i * 160,
                start_y + 5 * param_height + 45,
                150, button_height,
                text=TIRE_NAMES[tire_type],
                color=GRAY,
                hover_color=LIGHT_GRAY,
                callback=lambda idx=i: self._select_tire(idx)
            )
            self.tire_buttons.append(btn)
        
        self.fuel_title = Label(
            param_x + 10, start_y + 5 * param_height + 100,
            text="载油量 (升):",
            color=WHITE,
            font_size="medium"
        )
        
        self.fuel_buttons: List[Button] = []
        fuel_options = [20, 40, 60, 80, 100]
        for i, fuel in enumerate(fuel_options):
            btn = Button(
                param_x + 10 + i * 100,
                start_y + 5 * param_height + 135,
                90, button_height,
                text=f"{fuel}L",
                color=GRAY,
                hover_color=LIGHT_GRAY,
                callback=lambda idx=i, f=fuel: self._select_fuel(idx, f)
            )
            self.fuel_buttons.append(btn)
        
        stats_x = 560
        stats_width = 600
        stats_height = 400
        
        self.stats_panel_rect = pygame.Rect(stats_x, 80, stats_width, stats_height)
        
        self.reset_btn = Button(
            30, SCREEN_HEIGHT - 70,
            button_width, button_height,
            text="重置调校",
            color=ORANGE,
            hover_color=(200, 130, 0),
            callback=self._reset_setup
        )
        
        self.back_btn = Button(
            230, SCREEN_HEIGHT - 70,
            button_width, button_height,
            text="返回",
            color=RED,
            hover_color=(200, 0, 0),
            callback=self._go_back
        )
        
        self.buttons: List[Button] = [self.reset_btn, self.back_btn]
        self.buttons.extend(self.tire_buttons)
        self.buttons.extend(self.fuel_buttons)
        
        for btns in self.param_buttons.values():
            self.buttons.extend(btns)
        
        if self.can_start_race:
            self.start_race_btn = Button(
                SCREEN_WIDTH - button_width - 30,
                SCREEN_HEIGHT - 70,
                button_width, button_height,
                text="开始比赛",
                color=GREEN,
                hover_color=(0, 200, 0),
                callback=self._start_race
            )
            self.buttons.append(self.start_race_btn)
    
    def _decrease_param(self, param_type: ParameterType) -> None:
        self.setup_manager.decrease_parameter(param_type)
    
    def _increase_param(self, param_type: ParameterType) -> None:
        self.setup_manager.increase_parameter(param_type)
    
    def _select_tire(self, index: int) -> None:
        self.selected_tire_index = index
        self.setup_manager.set_tire_type(TIRE_TYPES[index])
    
    def _select_fuel(self, index: int, fuel: float) -> None:
        self.selected_fuel_index = index
        self.setup_manager.set_fuel_load(fuel)
    
    def _reset_setup(self) -> None:
        self.setup_manager.restore_setup()
        self.selected_tire_index = TIRE_TYPES.index(self.game.game_data.player_car.tire_type)
        self.selected_fuel_index = 4
    
    def _go_back(self) -> None:
        self.running = False
    
    def _start_race(self) -> None:
        self.running = False
        from src.ui.race_screen import RaceScreen
        race = RaceScreen(self.game)
        race.run()
    
    def _update_button_states(self) -> None:
        for btn in self.tire_buttons:
            idx = self.tire_buttons.index(btn)
            if idx == self.selected_tire_index:
                btn.color = BLUE
                btn.hover_color = (0, 0, 200)
            else:
                btn.color = GRAY
                btn.hover_color = LIGHT_GRAY
        
        for btn in self.fuel_buttons:
            idx = self.fuel_buttons.index(btn)
            if idx == self.selected_fuel_index:
                btn.color = BLUE
                btn.hover_color = (0, 0, 200)
            else:
                btn.color = GRAY
                btn.hover_color = LIGHT_GRAY
        
        for param_type, btns in self.param_buttons.items():
            param = self.setup_manager.get_parameter(param_type)
            btns[0].set_enabled(param.can_decrease())
            btns[1].set_enabled(param.can_increase())
    
    def handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                self.game.quit()
            
            for button in self.buttons:
                button.handle_event(event)
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self._go_back()
    
    def draw(self) -> None:
        self.screen.fill(DARK_GRAY)
        
        self.title_label.draw(self.screen, self.game.get_font('large'))
        
        self._update_button_states()
        
        for i, param_type in enumerate(self.parameters):
            param_info = self.setup_manager.get_parameter(param_type)
            label_idx = i * 3
            
            if label_idx < len(self.param_labels):
                self.param_labels[label_idx].draw(self.screen, self.game.get_font('medium'))
            if label_idx + 1 < len(self.param_labels):
                self.param_labels[label_idx + 1].draw(self.screen, self.game.get_font('tiny'))
            if label_idx + 2 < len(self.param_labels):
                self.param_labels[label_idx + 2].set_text(f"等级 {param_info.current_level}")
                self.param_labels[label_idx + 2].draw(self.screen, self.game.get_font('medium'))
        
        self.tire_title.draw(self.screen, self.game.get_font('medium'))
        self.fuel_title.draw(self.screen, self.game.get_font('medium'))
        
        pygame.draw.rect(self.screen, GRAY, self.stats_panel_rect)
        pygame.draw.rect(self.screen, BLACK, self.stats_panel_rect, 2)
        
        stats_title = Label(
            self.stats_panel_rect.centerx,
            self.stats_panel_rect.y + 15,
            text="性能预估",
            color=WHITE,
            font_size="medium",
            center=True
        )
        stats_title.draw(self.screen, self.game.get_font('medium'))
        
        stats = self.setup_manager.get_effective_stats()
        stats_y = self.stats_panel_rect.y + 50
        stats_line_height = 40
        
        stats_items = [
            ("有效马力", f"{stats['effective_hp']:.0f} HP", None),
            ("最高速度", f"{stats['max_speed']:.1f} km/h", None),
            ("加速性能", f"{stats['acceleration']:.2f} m/s²", None),
            ("弯道稳定性", f"{stats['cornering_stability']:.2f}", None),
        ]
        
        for name, value, _ in stats_items:
            name_label = Label(
                self.stats_panel_rect.x + 20,
                stats_y,
                text=name,
                color=LIGHT_GRAY,
                font_size="medium"
            )
            value_label = Label(
                self.stats_panel_rect.x + 300,
                stats_y,
                text=value,
                color=YELLOW,
                font_size="medium"
            )
            name_label.draw(self.screen, self.game.get_font('medium'))
            value_label.draw(self.screen, self.game.get_font('medium'))
            stats_y += stats_line_height
        
        tire_label = Label(
            self.stats_panel_rect.x + 20,
            stats_y + 20,
            text=f"当前轮胎: {TIRE_NAMES[self.game.game_data.player_car.tire_type]}",
            color=WHITE,
            font_size="medium"
        )
        tire_label.draw(self.screen, self.game.get_font('medium'))
        
        fuel_label = Label(
            self.stats_panel_rect.x + 20,
            stats_y + 60,
            text=f"载油量: {self.game.game_data.player_car.fuel:.0f} 升",
            color=WHITE,
            font_size="medium"
        )
        fuel_label.draw(self.screen, self.game.get_font('medium'))
        
        for button in self.buttons:
            button.draw(self.screen, self.game.get_font('medium'))
        
        pygame.display.flip()
    
    def run(self) -> None:
        while self.running:
            self.game.clock.tick(60)
            
            self.handle_events()
            self.draw()
