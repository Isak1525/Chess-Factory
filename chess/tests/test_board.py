import pytest

from chess.engine import Board, Color, Piece, PieceType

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


@pytest.fixture
def board():
    return Board()


def test_board_has_8_rows_and_8_columns(board):
    assert len(board.grid) == 8
    assert all(len(rank) == 8 for rank in board.grid)


def test_kings_on_e1_and_e8(board):
    assert board.get("e1") == Piece(Color.WHITE, PieceType.KING)
    assert board.get("e8") == Piece(Color.BLACK, PieceType.KING)


def test_queens_on_d1_and_d8(board):
    assert board.get("d1") == Piece(Color.WHITE, PieceType.QUEEN)
    assert board.get("d8") == Piece(Color.BLACK, PieceType.QUEEN)


def test_rows_2_and_7_contain_pawns(board):
    assert board.row(2) == [Piece(Color.WHITE, PieceType.PAWN)] * 8
    assert board.row(7) == [Piece(Color.BLACK, PieceType.PAWN)] * 8


def test_back_ranks(board):
    assert board.row(1) == [Piece(Color.WHITE, t) for t in BACK_RANK]
    assert board.row(8) == [Piece(Color.BLACK, t) for t in BACK_RANK]


def test_rows_3_to_6_are_empty(board):
    for n in range(3, 7):
        assert board.row(n) == [None] * 8


def test_exactly_32_pieces(board):
    pieces = board.pieces()
    assert len(pieces) == 32
    assert sum(p.color == Color.WHITE for p in pieces) == 16
    assert sum(p.color == Color.BLACK for p in pieces) == 16


def test_invalid_square_raises(board):
    with pytest.raises(ValueError):
        board.get("z9")
