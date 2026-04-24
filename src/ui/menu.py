"""
主菜单界面
"""
import pygame
import sys
from typing import List, Optional

from config.settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT, 
    WHITE, BLACK, GRAY, DARK_GRAY, LIGHT_GRAY,
    RED, GREEN, BLUE, YELLOW
)
from src.ui.widgets import Button, Label, Panel
from src.core.game import Game
from src.models.game_state import GameState


class MainMenu:
    def __init__(self, game: Game):
        self.game = game
        self.screen = game.screen
        self.running = True
        
        self._create_widgets()
    
    def _create_widgets(self) -> None:
        center_x = SCREEN_WIDTH // 2
        button_width = 300
        button_height = 50
        spacing = 20
        
        start_y = 200
        
        self.title_label = Label(
            center_x, 80,
            text="赛车改装冠军赛",
            color=WHITE,
            font_size="large",
            center=True
        )
        
        self.quick_race_btn = Button(
            center_x - button_width // 2, start_y,
            button_width, button_height,
            text="单站快速模式",
            color=GREEN,
            hover_color=(0, 200, 0),
            callback=self._start_quick_race
        )
        
        self.championship_btn = Button(
            center_x - button_width // 2, start_y + button_height + spacing,
            button_width, button_height,
            text="锦标赛模式",
            color=BLUE,
            hover_color=(0, 0, 200),
            callback=self._start_championship
        )
        
        self.garage_btn = Button(
            center_x - button_width // 2, start_y + (button_height + spacing) * 2,
            button_width, button_height,
            text="车库 - 调校赛车",
            color=YELLOW,
            hover_color=(200, 200, 0),
            callback=self._open_garage
        )
        
        self.standings_btn = Button(
            center_x - button_width // 2, start_y + (button_height + spacing) * 3,
            button_width, button_height,
            text="锦标赛积分榜",
            color=(128, 0, 128),
            hover_color=(100, 0, 100),
            callback=self._show_standings
        )
        
        self.quit_btn = Button(
            center_x - button_width // 2, start_y + (button_height + spacing) * 4,
            button_width, button_height,
            text="退出游戏",
            color=RED,
            hover_color=(200, 0, 0),
            callback=self._quit
        )
        
        self.buttons = [
            self.quick_race_btn,
            self.championship_btn,
            self.garage_btn,
            self.standings_btn,
            self.quit_btn
        ]
    
    def _start_quick_race(self) -> None:
        from src.ui.track_select import TrackSelect
        track_select = TrackSelect(self.game, is_championship=False)
        track_select.run()
    
    def _start_championship(self) -> None:
        from src.ui.track_select import TrackSelect
        track_select = TrackSelect(self.game, is_championship=True)
        track_select.run()
    
    def _open_garage(self) -> None:
        from src.ui.garage import GarageMenu
        garage = GarageMenu(self.game)
        garage.run()
    
    def _show_standings(self) -> None:
        from src.ui.standings import StandingsMenu
        standings = StandingsMenu(self.game)
        standings.run()
    
    def _quit(self) -> None:
        self.running = False
        self.game.quit()
    
    def handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                self.game.quit()
            
            for button in self.buttons:
                button.handle_event(event)
    
    def draw(self) -> None:
        self.screen.fill(DARK_GRAY)
        
        pygame.draw.rect(self.screen, (50, 50, 80), (0, 0, SCREEN_WIDTH, 150))
        
        self.title_label.draw(self.screen, self.game.get_font('large'))
        
        for button in self.buttons:
            button.draw(self.screen, self.game.get_font('medium'))
        
        version_label = Label(
            10, SCREEN_HEIGHT - 30,
            text="v1.0 - 赛车改装冠军赛",
            color=LIGHT_GRAY,
            font_size="tiny"
        )
        version_label.draw(self.screen, self.game.get_font('tiny'))
        
        pygame.display.flip()
    
    def run(self) -> None:
        while self.running:
            self.game.clock.tick(60)
            
            self.handle_events()
            self.draw()
