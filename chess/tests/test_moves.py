import copy

import pytest

from chess.engine import Board, Color, IllegalMoveError, Piece, PieceType

W = Color.WHITE
B = Color.BLACK


def P(color, kind):
    return Piece(color, kind)


@pytest.fixture
def board():
    return Board()


# --- Acceptance criteria -------------------------------------------------


def test_knight_b1_on_new_board(board):
    assert sorted(board.legal_moves("b1")) == ["a3", "c3"]


def test_pawn_e2_on_new_board(board):
    assert sorted(board.legal_moves("e2")) == ["e3", "e4"]


def test_pawn_after_moving_once_only_one_step(board):
    board.move("e2", "e3")
    assert board.legal_moves("e3") == ["e4"]
    board2 = Board()
    board2.move("e2", "e4")
    assert board2.legal_moves("e4") == ["e5"]


def test_pawn_diagonal_capture():
    b = Board.empty()
    b.set("e4", P(W, PieceType.PAWN))
    b.set("d5", P(B, PieceType.KNIGHT))
    moves = b.legal_moves("e4")
    assert "d5" in moves
    assert sorted(moves) == ["d5", "e5"]


def test_pawn_blocked_by_piece_in_front():
    b = Board.empty()
    b.set("e4", P(W, PieceType.PAWN))
    b.set("e5", P(B, PieceType.PAWN))
    assert b.legal_moves("e4") == []
    # Own piece also blocks
    b.set("e5", P(W, PieceType.PAWN))
    assert b.legal_moves("e4") == []


def test_pawn_blocked_double_step(board):
    board.set("e3", P(B, PieceType.KNIGHT))
    assert board.legal_moves("e2") == []
    board.set("e3", None)
    board.set("e4", P(B, PieceType.KNIGHT))
    assert board.legal_moves("e2") == ["e3"]


def test_pawn_does_not_capture_forward_or_diagonally_empty():
    b = Board.empty()
    b.set("e4", P(W, PieceType.PAWN))
    assert b.legal_moves("e4") == ["e5"]


def test_black_pawn_moves_down(board):
    assert sorted(board.legal_moves("d7")) == ["d5", "d6"]


def test_rook_blocked_on_a_file():
    b = Board.empty()
    b.set("a1", P(W, PieceType.ROOK))
    b.set("a5", P(B, PieceType.PAWN))
    moves = b.legal_moves("a1")
    for sq in ["a2", "a3", "a4", "a5"]:
        assert sq in moves
    assert "a6" not in moves
    assert "a7" not in moves
    assert "a8" not in moves


@pytest.mark.parametrize("square", ["c1", "d1", "e1"])
def test_blocked_pieces_on_new_board(board, square):
    assert board.legal_moves(square) == []


def test_cannot_move_onto_own_piece(board):
    assert not board.is_legal_move("b1", "d2")
    assert not board.is_legal_move("a1", "a2")
    b = Board.empty()
    b.set("d4", P(W, PieceType.QUEEN))
    b.set("d6", P(W, PieceType.PAWN))
    assert not b.is_legal_move("d4", "d6")
    assert "d6" not in b.legal_moves("d4")


def test_legal_move_is_made(board):
    captured = board.move("b1", "c3")
    assert captured is None
    assert board.get("c3") == P(W, PieceType.KNIGHT)
    assert board.get("b1") is None


def test_legal_capture_removes_piece():
    b = Board.empty()
    b.set("a1", P(W, PieceType.ROOK))
    b.set("a5", P(B, PieceType.PAWN))
    captured = b.move("a1", "a5")
    assert captured == P(B, PieceType.PAWN)
    assert b.get("a5") == P(W, PieceType.ROOK)
    assert b.get("a1") is None
    assert P(B, PieceType.PAWN) not in b.pieces()
    assert len(b.pieces()) == 1


@pytest.mark.parametrize(
    "source,target",
    [("b1", "b3"), ("e2", "e5"), ("c1", "e3"), ("a1", "a2"), ("e4", "e5")],
)
def test_illegal_move_rejected_and_board_unchanged(board, source, target):
    before = copy.deepcopy(board.grid)
    with pytest.raises(IllegalMoveError):
        board.move(source, target)
    assert board.grid == before


def test_illegal_move_is_value_error(board):
    with pytest.raises(ValueError):
        board.move("b1", "b3")


# --- Piece movement on an empty board ------------------------------------


def test_knight_center():
    b = Board.empty()
    b.set("d4", P(W, PieceType.KNIGHT))
    assert sorted(b.legal_moves("d4")) == sorted(
        ["b3", "b5", "c2", "c6", "e2", "e6", "f3", "f5"]
    )


def test_bishop_center():
    b = Board.empty()
    b.set("d4", P(W, PieceType.BISHOP))
    moves = b.legal_moves("d4")
    assert len(moves) == 13
    assert "a1" in moves and "h8" in moves and "a7" in moves and "g1" in moves
    assert "d5" not in moves


def test_rook_center():
    b = Board.empty()
    b.set("d4", P(W, PieceType.ROOK))
    moves = b.legal_moves("d4")
    assert len(moves) == 14
    assert "e5" not in moves


def test_queen_center():
    b = Board.empty()
    b.set("d4", P(W, PieceType.QUEEN))
    assert len(b.legal_moves("d4")) == 27


def test_king_center_and_corner():
    b = Board.empty()
    b.set("d4", P(W, PieceType.KING))
    assert sorted(b.legal_moves("d4")) == sorted(
        ["c3", "c4", "c5", "d3", "d5", "e3", "e4", "e5"]
    )
    b2 = Board.empty()
    b2.set("a1", P(B, PieceType.KING))
    assert sorted(b2.legal_moves("a1")) == ["a2", "b1", "b2"]


def test_empty_square_has_no_moves(board):
    assert board.legal_moves("e4") == []
    assert not board.is_legal_move("e4", "e5")
