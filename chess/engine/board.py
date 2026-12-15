"""Chess board model: 8x8 grid with pieces in their standard starting positions."""
from dataclasses import dataclass
from enum import Enum
from typing import TYPE_CHECKING, List, Optional, Tuple

if TYPE_CHECKING:  # pragma: no cover
    from chess.engine.status import Result


class Color(Enum):
    WHITE = "white"
    BLACK = "black"


class PieceType(Enum):
    PAWN = "pawn"
    ROOK = "rook"
    KNIGHT = "knight"
    BISHOP = "bishop"
    QUEEN = "queen"
    KING = "king"


@dataclass(frozen=True)
class Piece:
    color: Color
    type: PieceType


BACK_RANK = [
    PieceType.ROOK,
    PieceType.KNIGHT,
    PieceType.BISHOP,
    PieceType.QUEEN,
    PieceType.KING,
    PieceType.BISHOP,
    PieceType.KNIGHT,
    PieceType.ROOK,
]

FILES = "abcdefgh"


def parse_square(square: str) -> Tuple[int, int]:
    """Convert algebraic notation (e.g. 'e1') to (rank_index, file_index), both 0-7."""
    if len(square) != 2 or square[0] not in FILES or square[1] not in "12345678":
        raise ValueError("Invalid square: {!r}".format(square))
    return int(square[1]) - 1, FILES.index(square[0])


class Board:
    """An 8x8 chess board.

    ``grid[r][f]`` holds the piece at rank ``r + 1`` and file ``FILES[f]``,
    so ``grid[0]`` is row 1 (white's back rank) and ``grid[7]`` is row 8.
    Empty squares are ``None``.
    """

    SIZE = 8

    def __init__(self) -> None:
        self.grid: List[List[Optional[Piece]]] = [
            [None] * self.SIZE for _ in range(self.SIZE)
        ]
        self._setup()

    def _setup(self) -> None:
        for f, piece_type in enumerate(BACK_RANK):
            self.grid[0][f] = Piece(Color.WHITE, piece_type)
            self.grid[1][f] = Piece(Color.WHITE, PieceType.PAWN)
            self.grid[6][f] = Piece(Color.BLACK, PieceType.PAWN)
            self.grid[7][f] = Piece(Color.BLACK, piece_type)

    def get(self, square: str) -> Optional[Piece]:
        """Return the piece on a square given in algebraic notation, or None."""
        rank, file = parse_square(square)
        return self.grid[rank][file]

    def row(self, number: int) -> List[Optional[Piece]]:
        """Return the pieces on a row (1-8), ordered from file a to h."""
        if not 1 <= number <= self.SIZE:
            raise ValueError("Invalid row: {!r}".format(number))
        return list(self.grid[number - 1])

    def pieces(self) -> List[Piece]:
        """Return all pieces currently on the board."""
        return [p for rank in self.grid for p in rank if p is not None]

    @classmethod
    def empty(cls) -> "Board":
        """Return a board with no pieces on it."""
        board = cls()
        board.clear()
        return board

    def clear(self) -> None:
        """Remove all pieces from the board."""
        self.grid = [[None] * self.SIZE for _ in range(self.SIZE)]

    def set(self, square: str, piece: Optional[Piece]) -> None:
        """Place ``piece`` on ``square`` (or empty it with None)."""
        rank, file = parse_square(square)
        self.grid[rank][file] = piece

    def legal_moves(self, square: str) -> List[str]:
        """Return the legal destination squares for the piece on ``square``."""
        from chess.engine.moves import legal_moves

        return legal_moves(self, square)

    def is_legal_move(self, source: str, target: str) -> bool:
        """True if the piece on ``source`` may move to ``target``."""
        from chess.engine.moves import is_legal_move

        return is_legal_move(self, source, target)

    def move(self, source: str, target: str) -> Optional[Piece]:
        """Make a legal move and return the captured piece, if any.

        Raises ``IllegalMoveError`` (a ``ValueError``) and leaves the board
        unchanged if the move is not legal.
        """
        from chess.engine.moves import make_move

        return make_move(self, source, target)

    def is_in_check(self, color: Color) -> bool:
        """True if ``color``'s king is attacked."""
        from chess.engine.status import is_in_check

        return is_in_check(self, color)

    def is_checkmate(self, color: Color) -> bool:
        """True if ``color`` is in check and has no legal moves."""
        from chess.engine.status import is_checkmate

        return is_checkmate(self, color)

    def is_stalemate(self, color: Color) -> bool:
        """True if ``color`` is not in check but has no legal moves."""
        from chess.engine.status import is_stalemate

        return is_stalemate(self, color)

    def result(self, color: Color) -> Optional["Result"]:
        """Game result (``Result``) when ``color`` is to move, or None."""
        from chess.engine.status import result

        return result(self, color)

    def winner(self, color: Color) -> Optional[Color]:
        """Winning colour if ``color`` is checkmated, otherwise None."""
        from chess.engine.status import winner

        return winner(self, color)
