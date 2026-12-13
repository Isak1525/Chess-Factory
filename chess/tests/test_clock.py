import pytest

from chess.engine import ChessClock, Color, DEFAULT_TIME_LIMIT


class FakeTime:
    def __init__(self, t: float = 1000.0) -> None:
        self.t = t

    def __call__(self) -> float:
        return self.t


def test_default_time_limit_is_ten_minutes():
    clock = ChessClock()
    assert DEFAULT_TIME_LIMIT == 600
    assert clock.remaining(Color.WHITE) == 600
    assert clock.remaining(Color.BLACK) == 600
    assert clock.active is None


def test_custom_time_limit():
    clock = ChessClock(time_limit=300)
    assert clock.remaining(Color.WHITE, now=0) == 300
    assert clock.remaining(Color.BLACK, now=0) == 300


def test_invalid_time_limit():
    with pytest.raises(ValueError):
        ChessClock(time_limit=0)


def test_white_running_30_seconds():
    clock = ChessClock()
    clock.start(Color.WHITE, now=100.0)
    assert clock.remaining(Color.WHITE, now=130.0) == 570
    assert clock.remaining(Color.BLACK, now=130.0) == 600


def test_injected_time_source():
    fake = FakeTime()
    clock = ChessClock(time_source=fake)
    clock.start()
    fake.t += 30
    assert clock.remaining(Color.WHITE) == 570
    assert clock.remaining(Color.BLACK) == 600


def test_switch_runs_black_and_stops_white():
    fake = FakeTime()
    clock = ChessClock(time_source=fake)
    clock.start(Color.WHITE)
    fake.t += 10
    clock.switch()
    assert clock.active == Color.BLACK
    fake.t += 20
    assert clock.remaining(Color.WHITE) == 590
    assert clock.remaining(Color.BLACK) == 580
    clock.switch()
    assert clock.active == Color.WHITE
    fake.t += 5
    assert clock.remaining(Color.WHITE) == 585
    assert clock.remaining(Color.BLACK) == 580


def test_stop_freezes_both_clocks():
    fake = FakeTime()
    clock = ChessClock(time_source=fake)
    clock.start()
    fake.t += 10
    clock.stop()
    fake.t += 100
    assert clock.active is None
    assert clock.remaining(Color.WHITE) == 590


def test_white_loses_on_time():
    fake = FakeTime()
    clock = ChessClock(time_limit=60, time_source=fake)
    clock.start(Color.WHITE)
    fake.t += 59
    assert clock.loser() is None
    assert clock.winner() is None
    fake.t += 1
    assert clock.remaining(Color.WHITE) == 0
    assert clock.loser() == Color.WHITE
    assert clock.winner() == Color.BLACK
    assert clock.is_flagged(Color.WHITE)
    assert not clock.is_flagged(Color.BLACK)
    assert clock.active is None


def test_black_loses_on_time_remaining_never_negative():
    fake = FakeTime()
    clock = ChessClock(time_limit=60, time_source=fake)
    clock.start(Color.WHITE)
    fake.t += 10
    clock.switch()
    fake.t += 500
    assert clock.remaining(Color.BLACK) == 0
    assert clock.remaining(Color.WHITE) == 50
    assert clock.loser() == Color.BLACK
    assert clock.winner() == Color.WHITE


def test_clock_cannot_restart_after_loss():
    fake = FakeTime()
    clock = ChessClock(time_limit=10, time_source=fake)
    clock.start()
    fake.t += 20
    clock.switch()
    clock.start(Color.BLACK)
    fake.t += 5
    assert clock.active is None
    assert clock.remaining(Color.BLACK) == 10
    assert clock.loser() == Color.WHITE
