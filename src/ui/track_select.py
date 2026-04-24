"""
赛道选择界面
"""
import pygame
from typing import List

from config.settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT, 
    WHITE, BLACK, GRAY, DARK_GRAY, LIGHT_GRAY,
    RED, GREEN, BLUE, YELLOW
)
from src.ui.widgets import Button, Label, Panel
from src.core.game import Game
from src.models.track import Track
from src.models.game_state import GameState


class TrackSelect:
    def __init__(self, game: Game, is_championship: bool = False):
        self.game = game
        self.screen = game.screen
        self.running = True
        self.is_championship = is_championship
        
        self.tracks = game.game_data.available_tracks
        self.selected_track_index = 0
        
        self._create_widgets()
    
    def _create_widgets(self) -> None:
        center_x = SCREEN_WIDTH // 2
        button_width = 200
        button_height = 50
        
        self.title_label = Label(
            center_x, 50,
            text="选择赛道" if not self.is_championship else "选择锦标赛分站",
            color=WHITE,
            font_size="large",
            center=True
        )
        
        self.prev_btn = Button(
            50, SCREEN_HEIGHT // 2 - 25,
            80, button_height,
            text="<< 上一个",
            color=GRAY,
            hover_color=LIGHT_GRAY,
            callback=self._prev_track
        )
        
        self.next_btn = Button(
            SCREEN_WIDTH - 130, SCREEN_HEIGHT // 2 - 25,
            80, button_height,
            text="下一个 >>",
            color=GRAY,
            hover_color=LIGHT_GRAY,
            callback=self._next_track
        )
        
        self.confirm_btn = Button(
            center_x - button_width - 10, SCREEN_HEIGHT - 120,
            button_width, button_height,
            text="确认选择",
            color=GREEN,
            hover_color=(0, 200, 0),
            callback=self._confirm_selection
        )
        
        self.back_btn = Button(
            center_x + 10, SCREEN_HEIGHT - 120,
            button_width, button_height,
            text="返回",
            color=RED,
            hover_color=(200, 0, 0),
            callback=self._go_back
        )
        
        self.buttons = [
            self.prev_btn,
            self.next_btn,
            self.confirm_btn,
            self.back_btn
        ]
    
    def _prev_track(self) -> None:
        if self.selected_track_index > 0:
            self.selected_track_index -= 1
    
    def _next_track(self) -> None:
        if self.selected_track_index < len(self.tracks) - 1:
            self.selected_track_index += 1
    
    def _confirm_selection(self) -> None:
        if not self.tracks:
            return
        
        selected_track = self.tracks[self.selected_track_index]
        self.game.current_track = selected_track
        self.game.game_data.current_track = selected_track
        
        if self.is_championship:
            self.game.game_data.is_championship_mode = True
            self.game.data_manager.save_all_data()
        
        self.running = False
        
        from src.ui.garage import GarageMenu
        garage = GarageMenu(self.game, can_start_race=True)
        garage.run()
    
    def _go_back(self) -> None:
        self.running = False
    
    def _get_selected_track(self) -> Track:
        if self.tracks:
            return self.tracks[self.selected_track_index]
        return Track()
    
    def handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                self.game.quit()
            
            for button in self.buttons:
                button.handle_event(event)
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    self._prev_track()
                elif event.key == pygame.K_RIGHT:
                    self._next_track()
                elif event.key == pygame.K_RETURN:
                    self._confirm_selection()
                elif event.key == pygame.K_ESCAPE:
                    self._go_back()
    
    def draw(self) -> None:
        self.screen.fill(DARK_GRAY)
        
        self.title_label.draw(self.screen, self.game.get_font('large'))
        
        track = self._get_selected_track()
        
        info_rect = pygame.Rect(150, 120, SCREEN_WIDTH - 300, SCREEN_HEIGHT - 280)
        pygame.draw.rect(self.screen, GRAY, info_rect)
        pygame.draw.rect(self.screen, BLACK, info_rect, 3)
        
        info_center_x = info_rect.centerx
        info_start_y = info_rect.y + 40
        line_spacing = 60
        
        name_label = Label(
            info_center_x, info_start_y,
            text=f"{track.name}",
            color=WHITE,
            font_size="large",
            center=True
        )
        name_label.draw(self.screen, self.game.get_font('large'))
        
        country_label = Label(
            info_center_x, info_start_y + line_spacing,
            text=f"国家: {track.country}",
            color=LIGHT_GRAY,
            font_size="medium",
            center=True
        )
        country_label.draw(self.screen, self.game.get_font('medium'))
        
        length_label = Label(
            info_center_x, info_start_y + line_spacing * 2,
            text=f"赛道长度: {track.length_km:.3f} 公里",
            color=LIGHT_GRAY,
            font_size="medium",
            center=True
        )
        length_label.draw(self.screen, self.game.get_font('medium'))
        
        base_label = Label(
            info_center_x, info_start_y + line_spacing * 3,
            text=f"基础圈速: {track.base_lap_time:.1f} 秒",
            color=LIGHT_GRAY,
            font_size="medium",
            center=True
        )
        base_label.draw(self.screen, self.game.get_font('medium'))
        
        track_record = self.game.data_manager.get_track_record(track.id)
        if track_record and track_record.best_lap_time != float('inf'):
            record_text = f"最佳圈速: {track_record.best_lap_time:.3f} 秒"
            if track_record.best_lap_driver:
                record_text += f" ({track_record.best_lap_driver})"
        else:
            record_text = "最佳圈速: 暂无记录"
        
        record_label = Label(
            info_center_x, info_start_y + line_spacing * 4,
            text=record_text,
            color=YELLOW,
            font_size="medium",
            center=True
        )
        record_label.draw(self.screen, self.game.get_font('medium'))
        
        index_label = Label(
            info_center_x, info_rect.y + info_rect.height - 50,
            text=f"赛道 {self.selected_track_index + 1} / {len(self.tracks)}",
            color=LIGHT_GRAY,
            font_size="small",
            center=True
        )
        index_label.draw(self.screen, self.game.get_font('small'))
        
        self.prev_btn.draw(self.screen, self.game.get_font('small'))
        self.next_btn.draw(self.screen, self.game.get_font('small'))
        self.confirm_btn.draw(self.screen, self.game.get_font('medium'))
        self.back_btn.draw(self.screen, self.game.get_font('medium'))
        
        pygame.display.flip()
    
    def run(self) -> None:
        while self.running:
            self.game.clock.tick(60)
            
            self.handle_events()
            self.draw()
