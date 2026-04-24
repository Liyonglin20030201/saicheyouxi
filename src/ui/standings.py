"""
积分榜界面
"""
import pygame
from typing import List

from config.settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT, 
    WHITE, BLACK, GRAY, DARK_GRAY, LIGHT_GRAY,
    RED, GREEN, BLUE, YELLOW, ORANGE, BROWN
)
from src.ui.widgets import Button, Label
from src.core.game import Game
from src.models.championship import Team


class StandingsMenu:
    def __init__(self, game: Game):
        self.game = game
        self.screen = game.screen
        self.running = True
        
        self.standings = game.data_manager.get_championship_standings()
        
        self._create_widgets()
    
    def _create_widgets(self) -> None:
        button_width = 180
        button_height = 40
        
        self.title_label = Label(
            SCREEN_WIDTH // 2, 40,
            text="锦标赛积分榜",
            color=WHITE,
            font_size="large",
            center=True
        )
        
        self.back_btn = Button(
            SCREEN_WIDTH // 2 - button_width // 2,
            SCREEN_HEIGHT - 80,
            button_width, button_height,
            text="返回",
            color=RED,
            hover_color=(200, 0, 0),
            callback=self._go_back
        )
        
        self.reset_btn = Button(
            20, SCREEN_HEIGHT - 80,
            button_width, button_height,
            text="重置积分榜",
            color=ORANGE,
            hover_color=(200, 130, 0),
            callback=self._reset_standings
        )
        
        self.buttons = [self.back_btn, self.reset_btn]
    
    def _go_back(self) -> None:
        self.running = False
    
    def _reset_standings(self) -> None:
        self.game.data_manager.reset_championship()
        self.standings = self.game.data_manager.get_championship_standings()
    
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
        
        header_x = 50
        header_y = 100
        header_height = 40
        
        header_bg = pygame.Rect(header_x, header_y, SCREEN_WIDTH - 100, header_height)
        pygame.draw.rect(self.screen, GRAY, header_bg)
        pygame.draw.rect(self.screen, BLACK, header_bg, 2)
        
        column_positions = [
            (header_x + 30, "排名"),
            (header_x + 150, "车队"),
            (header_x + 400, "积分"),
            (header_x + 550, "分站冠军"),
        ]
        
        for x, text in column_positions:
            label = Label(x, header_y + 8, text, WHITE, "medium")
            label.draw(self.screen, self.game.get_font('medium'))
        
        standings = self.game.data_manager.get_championship_standings()
        row_y = header_y + header_height + 10
        row_height = 50
        
        for i, team in enumerate(standings):
            row_rect = pygame.Rect(header_x, row_y, SCREEN_WIDTH - 100, row_height)
            
            if i < 3:
                colors = [(255, 215, 0), (192, 192, 192), (205, 127, 50)]
                bg_color = colors[i]
            else:
                bg_color = GRAY
            
            pygame.draw.rect(self.screen, bg_color, row_rect)
            pygame.draw.rect(self.screen, BLACK, row_rect, 1)
            
            text_color = BLACK if i < 3 else WHITE
            
            position_text = f"{i + 1}"
            pos_label = Label(
                header_x + 30, row_y + 10,
                position_text, text_color, "medium"
            )
            pos_label.draw(self.screen, self.game.get_font('medium'))
            
            team_label = Label(
                header_x + 150, row_y + 10,
                team.name, text_color, "medium"
            )
            team_label.draw(self.screen, self.game.get_font('medium'))
            
            points_label = Label(
                header_x + 400, row_y + 10,
                f"{team.points}", text_color, "medium"
            )
            points_label.draw(self.screen, self.game.get_font('medium'))
            
            wins_label = Label(
                header_x + 550, row_y + 10,
                f"{team.wins}", text_color, "medium"
            )
            wins_label.draw(self.screen, self.game.get_font('medium'))
            
            row_y += row_height + 5
        
        round_label = Label(
            SCREEN_WIDTH // 2, 70,
            text=f"当前回合: {self.game.data_manager.championship.current_round} / {self.game.data_manager.championship.total_rounds}",
            color=LIGHT_GRAY,
            font_size="small",
            center=True
        )
        round_label.draw(self.screen, self.game.get_font('small'))
        
        for button in self.buttons:
            button.draw(self.screen, self.game.get_font('medium'))
        
        pygame.display.flip()
    
    def run(self) -> None:
        while self.running:
            self.game.clock.tick(60)
            
            self.handle_events()
            self.draw()
