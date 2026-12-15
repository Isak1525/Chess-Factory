"""Check, checkmate and stalemate detection for a given colour.

Whose turn it is is not tracked here (#4); callers pass the colour to test,
normally the colour that is about to move.
"""
from enum import Enum
from typing import TYPE_CHECKING, Optional

from chess.engine.board import Color
from chess.engine.moves import has_king, has_legal_moves, is_in_check

if TYPE_CHECKING:  # pragma: no cover
    from chess.engine.board import Board

__all__ = ["Result", "is_in_check", "is_checkmate", "is_stalemate", "result", "winner"]


class Result(Enum):
    WHITE_WINS = "white_wins"
    BLACK_WINS = "black_wins"
    DRAW = "draw"


def is_checkmate(board: "Board", color: Color) -> bool:
    """True if ``color`` is in check and has no legal moves."""
    return is_in_check(board, color) and not has_legal_moves(board, color)


def is_stalemate(board: "Board", color: Color) -> bool:
    """True if ``color`` is not in check but has no legal moves.

    A colour with no pieces at all (or no king) is never stalemated.
    """
    if is_in_check(board, color):
        return False
    if not has_king(board, color):
        return False
    return not has_legal_moves(board, color)


def result(board: "Board", color: Color) -> Optional[Result]:
    """Game result when ``color`` is to move, or None if the game goes on."""
    if is_checkmate(board, color):
        return Result.BLACK_WINS if color == Color.WHITE else Result.WHITE_WINS
    if is_stalemate(board, color):
        return Result.DRAW
    return None


def winner(board: "Board", color: Color) -> Optional[Color]:
    """The winning colour if ``color`` is checkmated, otherwise None."""
    res = result(board, color)
    if res == Result.WHITE_WINS:
        return Color.WHITE
    if res == Result.BLACK_WINS:
        return Color.BLACK
    return None
