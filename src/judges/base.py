"""Common judge interface (spec Section 13). A judge maps a video and a task to a verdict."""
from __future__ import annotations

import abc
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Verdict:
    success: bool
    # Object outcome visible in the video, for the H4 decomposition. None means the
    # judge cannot tell (object vanished, duplicated or morphed).
    shown_outcome: Optional[bool] = None
    raw: dict = field(default_factory=dict)


class Judge(abc.ABC):
    name: str = "base"

    @abc.abstractmethod
    def judge(self, videos: dict, task: str, meta: Optional[dict] = None) -> Verdict:
        """videos: {view_name: uint8 (T, H, W, 3)}."""
