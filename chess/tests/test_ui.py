"""Tests for drawing the board with pygame, using the dummy video driver."""
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame  # noqa: E402
import pytest  # noqa: E402

from chess.engine import Board, Color  # noqa: E402
from chess.engine.board import FILES  # noqa: E402
from chess.ui import (  # noqa: E402
    BOARD_SIZE,
    DARK_SQUARE,
    LIGHT_SQUARE,
    PIECE_COLORS,
    SQUARE_SIZE,
    TEXT_COLORS,
    draw_board,
    square_center,
    square_rect,
)
from chess.ui.render import PIECE_RADIUS_RATIO  # noqa: E402

ALL_SQUARES = [f + str(r) for r in range(1, 9) for f in FILES]
RADIUS = int(SQUARE_SIZE * PIECE_RADIUS_RATIO)


@pytest.fixture(scope="module")
def surface():
    pygame.init()
    surf = pygame.Surface((BOARD_SIZE, BOARD_SIZE))
    draw_board(surf, Board())
    yield surf
    pygame.quit()


def rgb(surface, pos):
    return tuple(surface.get_at(pos))[:3]


def corner(square):
    rect = square_rect(square)
    return rect.x + 2, rect.y + 2


def circle_edge(square):
    """A pixel inside the piece circle but away from the letter."""
    cx, cy = square_center(square)
    return cx - RADIUS + 4, cy


def piece_pattern(surface, square):
    """Boolean mask of letter-coloured pixels around a square's centre."""
    cx, cy = square_center(square)
    half = RADIUS // 2 + 4
    piece = Board().get(square)
    text = TEXT_COLORS[piece.color]
    return tuple(
        rgb(surface, (x, y)) == text
        for y in range(cy - half, cy + half)
        for x in range(cx - half, cx + half)
    )


def test_board_is_8x8_squares():
    assert BOARD_SIZE == 8 * SQUARE_SIZE
    assert square_rect("a8") == pygame.Rect(0, 0, SQUARE_SIZE, SQUARE_SIZE)
    assert square_rect("h1") == pygame.Rect(
        7 * SQUARE_SIZE, 7 * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE
    )


def test_a1_is_dark_and_squares_alternate(surface):
    assert rgb(surface, corner("a1")) == DARK_SQUARE
    assert rgb(surface, corner("h1")) == LIGHT_SQUARE
    assert rgb(surface, corner("a8")) == LIGHT_SQUARE
    assert rgb(surface, corner("h8")) == DARK_SQUARE
    for square in ALL_SQUARES:
        file = FILES.index(square[0])
        rank = int(square[1]) - 1
        expected = DARK_SQUARE if (file + rank) % 2 == 0 else LIGHT_SQUARE
        assert rgb(surface, corner(square)) == expected, square


def test_white_at_bottom_file_a_left():
    a1 = square_rect("a1")
    assert a1.left == 0 and a1.bottom == BOARD_SIZE
    assert square_rect("h1").right == BOARD_SIZE
    assert square_rect("a8").top == 0
    assert square_rect("e2").top > square_rect("e7").top


def test_each_piece_is_a_circle_in_piece_colour(surface):
    board = Board()
    count = 0
    for square in ALL_SQUARES:
        piece = board.get(square)
        if piece is None:
            # Empty square: centre shows the square colour.
            assert rgb(surface, square_center(square)) in (DARK_SQUARE, LIGHT_SQUARE)
            continue
        count += 1
        assert rgb(surface, circle_edge(square)) == PIECE_COLORS[piece.color], square
        # Outside the circle the square colour still shows.
        assert rgb(surface, corner(square)) in (DARK_SQUARE, LIGHT_SQUARE)
    assert count == 32


def test_white_pieces_bottom_black_pieces_top(surface):
    for f in FILES:
        for r in (1, 2):
            assert rgb(surface, circle_edge(f + str(r))) == PIECE_COLORS[Color.WHITE]
        for r in (7, 8):
            assert rgb(surface, circle_edge(f + str(r))) == PIECE_COLORS[Color.BLACK]


def test_each_piece_has_a_letter(surface):
    for square in ALL_SQUARES:
        if Board().get(square) is not None:
            assert any(piece_pattern(surface, square)), square


def test_letters_match_piece_types(surface):
    # Same piece type and colour -> same letter drawing.
    for f in FILES[1:]:
        assert piece_pattern(surface, f + "2") == piece_pattern(surface, "a2")
        assert piece_pattern(surface, f + "7") == piece_pattern(surface, "a7")
    assert piece_pattern(surface, "a1") == piece_pattern(surface, "h1")  # R
    assert piece_pattern(surface, "b1") == piece_pattern(surface, "g1")  # N
    assert piece_pattern(surface, "c1") == piece_pattern(surface, "f1")  # B
    # Different piece types -> different letters (K, Q, R, B, N, P).
    patterns = [piece_pattern(surface, s) for s in ("e1", "d1", "a1", "c1", "b1", "a2")]
    assert len(set(patterns)) == 6
    # White and black use the same letter for the same type.
    assert piece_pattern(surface, "e1") == piece_pattern(surface, "e8")
