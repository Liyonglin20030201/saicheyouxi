"""
赛车改装冠军赛 - 主入口
"""
import pygame
import sys
import os

from src.core.game import Game
from src.ui.menu import MainMenu


def main():
    pygame.init()
    pygame.mixer.init()
    
    os.environ['SDL_VIDEO_CENTERED'] = '1'
    
    game = Game()
    
    menu = MainMenu(game)
    menu.run()
    
    pygame.quit()
    sys.exit()


if __name__ == '__main__':
    main()
