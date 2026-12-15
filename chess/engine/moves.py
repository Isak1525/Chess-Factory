"""Move rules for the six piece types.

Only basic piece movement is covered here. Check, castling, en passant and
promotion are handled elsewhere (or not yet).
"""
from typing import TYPE_CHECKING, List, Optional, Tuple

from chess.engine.board import FILES, Color, Piece, PieceType, parse_square

if TYPE_CHECKING:  # pragma: no cover
    from chess.engine.board import Board


class IllegalMoveError(ValueError):
    """Raised when a move that is not legal is attempted."""


KNIGHT_STEPS = [(1, 2), (2, 1), (2, -1), (1, -2), (-1, -2), (-2, -1), (-2, 1), (-1, 2)]
KING_STEPS = [(dr, df) for dr in (-1, 0, 1) for df in (-1, 0, 1) if (dr, df) != (0, 0)]
ROOK_DIRS = [(1, 0), (-1, 0), (0, 1), (0, -1)]
BISHOP_DIRS = [(1, 1), (1, -1), (-1, 1), (-1, -1)]


def _name(rank: int, file: int) -> str:
    return "{}{}".format(FILES[file], rank + 1)


def _on_board(rank: int, file: int) -> bool:
    return 0 <= rank < 8 and 0 <= file < 8


def _at(board: "Board", rank: int, file: int) -> Optional[Piece]:
    return board.grid[rank][file]


def _steps(
    board: "Board", rank: int, file: int, color: Color, steps: List[Tuple[int, int]]
) -> List[Tuple[int, int]]:
    """Single-step moves (knight, king): any on-board square not held by own piece."""
    result = []
    for dr, df in steps:
        r, f = rank + dr, file + df
        if not _on_board(r, f):
            continue
        target = _at(board, r, f)
        if target is None or target.color != color:
            result.append((r, f))
    return result


def _slides(
    board: "Board", rank: int, file: int, color: Color, dirs: List[Tuple[int, int]]
) -> List[Tuple[int, int]]:
    """Sliding moves (rook, bishop, queen): stop at the first occupied square."""
    result = []
    for dr, df in dirs:
        r, f = rank + dr, file + df
        while _on_board(r, f):
            target = _at(board, r, f)
            if target is None:
                result.append((r, f))
            else:
                if target.color != color:
                    result.append((r, f))
                break
            r, f = r + dr, f + df
    return result


def _pawn(board: "Board", rank: int, file: int, color: Color) -> List[Tuple[int, int]]:
    direction = 1 if color == Color.WHITE else -1
    start_rank = 1 if color == Color.WHITE else 6
    result = []

    one = rank + direction
    if _on_board(one, file) and _at(board, one, file) is None:
        result.append((one, file))
        two = rank + 2 * direction
        if rank == start_rank and _on_board(two, file) and _at(board, two, file) is None:
            result.append((two, file))

    for df in (-1, 1):
        r, f = one, file + df
        if _on_board(r, f):
            target = _at(board, r, f)
            if target is not None and target.color != color:
                result.append((r, f))
    return result


def legal_moves(board: "Board", square: str) -> List[str]:
    """Return the legal destination squares for the piece on ``square``.

    Returns an empty list if the square is empty. Squares are given in
    algebraic notation and sorted (file, then rank).
    """
    rank, file = parse_square(square)
    piece = _at(board, rank, file)
    if piece is None:
        return []

    color = piece.color
    kind = piece.type
    if kind == PieceType.PAWN:
        targets = _pawn(board, rank, file, color)
    elif kind == PieceType.KNIGHT:
        targets = _steps(board, rank, file, color, KNIGHT_STEPS)
    elif kind == PieceType.KING:
        targets = _steps(board, rank, file, color, KING_STEPS)
    elif kind == PieceType.ROOK:
        targets = _slides(board, rank, file, color, ROOK_DIRS)
    elif kind == PieceType.BISHOP:
        targets = _slides(board, rank, file, color, BISHOP_DIRS)
    else:  # QUEEN
        targets = _slides(board, rank, file, color, ROOK_DIRS + BISHOP_DIRS)

    return sorted(_name(r, f) for r, f in targets)


def is_legal_move(board: "Board", source: str, target: str) -> bool:
    """True if the piece on ``source`` may move to ``target``."""
    parse_square(target)  # validate notation
    return target in legal_moves(board, source)


def make_move(board: "Board", source: str, target: str) -> Optional[Piece]:
    """Move the piece on ``source`` to ``target`` if the move is legal.

    Returns the captured piece (or None). Raises ``IllegalMoveError`` and
    leaves the board unchanged if the move is not legal.
    """
    if not is_legal_move(board, source, target):
        raise IllegalMoveError("Illegal move: {} -> {}".format(source, target))
    sr, sf = parse_square(source)
    tr, tf = parse_square(target)
    captured = board.grid[tr][tf]
    board.grid[tr][tf] = board.grid[sr][sf]
    board.grid[sr][sf] = None
    return captured
