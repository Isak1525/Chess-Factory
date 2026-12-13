"""Open a window showing the chess board. Run with: python -m chess.ui"""
import pygame

from chess.engine import Board
from chess.ui.render import BOARD_SIZE, draw_board


def main() -> None:
    pygame.init()
    screen = pygame.display.set_mode((BOARD_SIZE, BOARD_SIZE))
    pygame.display.set_caption("Chess")
    board = Board()
    clock = pygame.time.Clock()

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
        draw_board(screen, board)
        pygame.display.flip()
        clock.tick(30)

    pygame.quit()


if __name__ == "__main__":
    main()
