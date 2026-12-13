"""Chess clock: each player has a time limit, only the player to move runs."""
import time
from typing import Callable, Dict, Optional

from chess.engine.board import Color

DEFAULT_TIME_LIMIT = 10 * 60.0  # seconds per player


def _opponent(color: Color) -> Color:
    return Color.BLACK if color == Color.WHITE else Color.WHITE


class ChessClock:
    """Two-player chess clock.

    Times are in seconds. Every method that depends on the current time takes
    an optional ``now`` argument; if it is omitted, ``time_source()`` is used.
    This lets tests control time without waiting.
    """

    def __init__(
        self,
        time_limit: float = DEFAULT_TIME_LIMIT,
        time_source: Callable[[], float] = time.monotonic,
    ) -> None:
        if time_limit <= 0:
            raise ValueError("time_limit must be positive")
        self.time_limit = float(time_limit)
        self._time_source = time_source
        self._remaining: Dict[Color, float] = {
            Color.WHITE: self.time_limit,
            Color.BLACK: self.time_limit,
        }
        self._active: Optional[Color] = None
        self._started_at: Optional[float] = None
        self._loser: Optional[Color] = None

    def _now(self, now: Optional[float]) -> float:
        return self._time_source() if now is None else float(now)

    def _update(self, now: Optional[float]) -> float:
        """Charge elapsed time to the running clock and return the current time."""
        t = self._now(now)
        if self._active is not None and self._started_at is not None:
            elapsed = max(0.0, t - self._started_at)
            left = self._remaining[self._active] - elapsed
            if left <= 0:
                self._remaining[self._active] = 0.0
                self._loser = self._active
                self._active = None
                self._started_at = None
            else:
                self._remaining[self._active] = left
                self._started_at = t
        return t

    @property
    def active(self) -> Optional[Color]:
        """The color whose clock is running, or None if stopped."""
        return self._active

    def start(self, color: Color = Color.WHITE, now: Optional[float] = None) -> None:
        """Start (or resume) the clock for ``color``."""
        t = self._update(now)
        if self._loser is not None:
            return
        self._active = color
        self._started_at = t

    def stop(self, now: Optional[float] = None) -> None:
        """Stop the running clock."""
        self._update(now)
        self._active = None
        self._started_at = None

    def switch(self, now: Optional[float] = None) -> None:
        """Stop the running clock and start the opponent's."""
        t = self._update(now)
        if self._active is None:
            return
        self._active = _opponent(self._active)
        self._started_at = t

    def remaining(self, color: Color, now: Optional[float] = None) -> float:
        """Remaining time in seconds for ``color`` (never below zero)."""
        self._update(now)
        return self._remaining[color]

    def loser(self, now: Optional[float] = None) -> Optional[Color]:
        """The player who has lost on time, or None."""
        self._update(now)
        return self._loser

    def winner(self, now: Optional[float] = None) -> Optional[Color]:
        """The opponent of the player who lost on time, or None."""
        lost = self.loser(now)
        return None if lost is None else _opponent(lost)

    def is_flagged(self, color: Color, now: Optional[float] = None) -> bool:
        """True if ``color`` has lost on time."""
        return self.loser(now) == color
