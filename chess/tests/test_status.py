from chess.engine import (
    Board,
    Color,
    Piece,
    PieceType,
    Result,
    is_checkmate,
    is_in_check,
    is_stalemate,
    result,
    winner,
)

W = Color.WHITE
B = Color.BLACK


def P(color, kind):
    return Piece(color, kind)


# --- Acceptance criteria -------------------------------------------------


def test_new_board_no_check_mate_or_stalemate():
    board = Board()
    for color in (W, B):
        assert not is_in_check(board, color)
        assert not is_checkmate(board, color)
        assert not is_stalemate(board, color)
        assert result(board, color) is None


def test_king_e1_rook_e8_check_not_mate():
    b = Board.empty()
    b.set("e1", P(W, PieceType.KING))
    b.set("e8", P(B, PieceType.ROOK))
    assert is_in_check(b, W)
    assert not is_checkmate(b, W)
    assert not is_in_check(b, B)
    assert b.is_in_check(W) and not b.is_checkmate(W)


def test_king_cannot_move_into_check():
    b = Board.empty()
    b.set("e1", P(W, PieceType.KING))
    b.set("d8", P(B, PieceType.ROOK))
    moves = b.legal_moves("e1")
    assert "d1" not in moves
    assert "d2" not in moves
    assert sorted(moves) == ["e2", "f1", "f2"]


def test_pinned_bishop_has_no_moves():
    b = Board.empty()
    b.set("e1", P(W, PieceType.KING))
    b.set("e2", P(W, PieceType.BISHOP))
    b.set("e8", P(B, PieceType.ROOK))
    assert b.legal_moves("e2") == []


def test_rook_can_only_block_check():
    b = Board.empty()
    b.set("e1", P(W, PieceType.KING))
    b.set("h2", P(W, PieceType.ROOK))
    b.set("e8", P(B, PieceType.ROOK))
    assert b.legal_moves("h2") == ["e2"]


def test_fools_mate():
    b = Board()
    b.move("f2", "f3")
    b.move("e7", "e5")
    b.move("g2", "g4")
    b.move("d8", "h4")
    assert is_in_check(b, W)
    assert is_checkmate(b, W)
    assert not is_stalemate(b, W)
    assert winner(b, W) == B
    assert result(b, W) == Result.BLACK_WINS
    assert b.winner(W) == B
    assert b.result(W) == Result.BLACK_WINS


def test_stalemate_is_draw():
    b = Board.empty()
    b.set("a8", P(B, PieceType.KING))
    b.set("b6", P(W, PieceType.KING))
    b.set("c7", P(W, PieceType.QUEEN))
    assert is_stalemate(b, B)
    assert not is_in_check(b, B)
    assert not is_checkmate(b, B)
    assert result(b, B) == Result.DRAW
    assert winner(b, B) is None
    assert b.is_stalemate(B)


def test_board_without_king_lists_moves():
    b = Board.empty()
    b.set("a1", P(W, PieceType.ROOK))
    b.set("a8", P(B, PieceType.ROOK))
    assert len(b.legal_moves("a1")) == 14
    assert not is_in_check(b, W)
    assert not is_checkmate(b, W)
    assert not is_stalemate(b, W)
    assert result(b, W) is None


# --- Extra cases -----------------------------------------------------------


def test_king_can_capture_undefended_attacker_but_not_defended():
    b = Board.empty()
    b.set("e1", P(W, PieceType.KING))
    b.set("e2", P(B, PieceType.QUEEN))
    assert "e2" in b.legal_moves("e1")
    b.set("e8", P(B, PieceType.ROOK))  # now defends e2
    assert "e2" not in b.legal_moves("e1")


def test_pawn_forward_move_does_not_attack():
    b = Board.empty()
    b.set("e1", P(W, PieceType.KING))
    b.set("e3", P(B, PieceType.PAWN))
    # The black pawn attacks d2 and f2, not e2.
    moves = b.legal_moves("e1")
    assert "e2" in moves
    assert "d2" not in moves
    assert "f2" not in moves


def test_back_rank_mate_white_wins():
    b = Board.empty()
    b.set("g8", P(B, PieceType.KING))
    b.set("f7", P(B, PieceType.PAWN))
    b.set("g7", P(B, PieceType.PAWN))
    b.set("h7", P(B, PieceType.PAWN))
    b.set("a8", P(W, PieceType.ROOK))
    b.set("g1", P(W, PieceType.KING))
    assert is_checkmate(b, B)
    assert result(b, B) == Result.WHITE_WINS
    assert winner(b, B) == W


def test_check_escaped_by_capture_is_not_mate():
    b = Board.empty()
    b.set("g8", P(B, PieceType.KING))
    b.set("f7", P(B, PieceType.PAWN))
    b.set("g7", P(B, PieceType.PAWN))
    b.set("h7", P(B, PieceType.PAWN))
    b.set("a8", P(W, PieceType.ROOK))
    b.set("g1", P(W, PieceType.KING))
    b.set("a1", P(B, PieceType.ROOK))  # can capture the checking rook on a8
    assert is_in_check(b, B)
    assert not is_checkmate(b, B)
    assert b.legal_moves("a1") == ["a8"]


def test_legal_moves_does_not_change_board():
    b = Board()
    before = [row[:] for row in b.grid]
    for sq in ("e2", "g1", "e1", "d8"):
        b.legal_moves(sq)
    assert b.grid == before
