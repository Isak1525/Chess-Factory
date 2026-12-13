"""Draw a chess Board onto a pygame surface.

White is at the bottom (rank 1) and file a is on the left, so a1 is the
bottom-left square. a1 is a dark square.
"""
from typing import Dict, Optional, Tuple

import pygame

from chess.engine import Board, Color, PieceType
from chess.engine.board import FILES, parse_square

SQUARE_SIZE = 80
BOARD_SIZE = SQUARE_SIZE * Board.SIZE

LIGHT_SQUARE = (240, 217, 181)
DARK_SQUARE = (181, 136, 99)

PIECE_COLORS = {
    Color.WHITE: (255, 255, 255),
    Color.BLACK: (0, 0, 0),
}
# Letter colour contrasts with the circle colour.
TEXT_COLORS = {
    Color.WHITE: (0, 0, 0),
    Color.BLACK: (255, 255, 255),
}

PIECE_LETTERS = {
    PieceType.KING: "K",
    PieceType.QUEEN: "Q",
    PieceType.ROOK: "R",
    PieceType.BISHOP: "B",
    PieceType.KNIGHT: "N",
    PieceType.PAWN: "P",
}

PIECE_RADIUS_RATIO = 0.4

_font_cache: Dict[int, "pygame.font.Font"] = {}


def _font(size: int) -> "pygame.font.Font":
    if not pygame.font.get_init():
        pygame.font.init()
    if size not in _font_cache:
        _font_cache[size] = pygame.font.Font(None, size)
    return _font_cache[size]


def square_rect(square: str, square_size: int = SQUARE_SIZE) -> pygame.Rect:
    """Return the screen rectangle of a square given in algebraic notation."""
    rank, file = parse_square(square)
    x = file * square_size
    y = (Board.SIZE - 1 - rank) * square_size
    return pygame.Rect(x, y, square_size, square_size)


def square_center(square: str, square_size: int = SQUARE_SIZE) -> Tuple[int, int]:
    """Return the pixel at the centre of a square."""
    return square_rect(square, square_size).center


def is_dark(rank: int, file: int) -> bool:
    """a1 (rank 0, file 0) is dark; colours alternate from there."""
    return (rank + file) % 2 == 0


def draw_board(
    surface: pygame.Surface,
    board: Board,
    square_size: Optional[int] = None,
) -> None:
    """Draw the squares and all pieces of ``board`` onto ``surface``."""
    if square_size is None:
        square_size = SQUARE_SIZE
    radius = int(square_size * PIECE_RADIUS_RATIO)
    font = _font(int(square_size * 0.6))

    for rank in range(Board.SIZE):
        for file in range(Board.SIZE):
            name = FILES[file] + str(rank + 1)
            rect = square_rect(name, square_size)
            color = DARK_SQUARE if is_dark(rank, file) else LIGHT_SQUARE
            pygame.draw.rect(surface, color, rect)

            piece = board.grid[rank][file]
            if piece is None:
                continue
            center = rect.center
            pygame.draw.circle(surface, PIECE_COLORS[piece.color], center, radius)
            text = font.render(
                PIECE_LETTERS[piece.type], True, TEXT_COLORS[piece.color]
            )
            surface.blit(text, text.get_rect(center=center))
