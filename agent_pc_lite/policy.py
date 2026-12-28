# SPDX-FileCopyrightText: 2026 wubingshuazi
# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (C) 2026 wubingshuazi | https://github.com/wubingshuazi/agent-pc-lite
# See NOTICE.md for GNU AGPLv3 section 7 terms. No warranty.

"""Deterministic policy, independent of the operating system."""
from dataclasses import dataclass
from math import isfinite

GIB = 1 << 30


@dataclass(frozen=True)
class Conditions:
    on_ac: bool
    idle_seconds: int
    available_bytes: int
    commit_percent: float
    fullscreen: bool = False
    game_running: bool = False

    def __post_init__(self):
        for value in (self.on_ac, self.fullscreen, self.game_running):
            if type(value) is not bool:
                raise ValueError("电源、全屏与游戏状态应为布尔值")
        for value in (self.idle_seconds, self.available_bytes):
            if type(value) is not int or value < 0:
                raise ValueError("空闲时间和可用字节数应为非负整数")
        if (type(self.commit_percent) not in (float, int)
                or not 0 <= self.commit_percent <= 100
                or not isfinite(self.commit_percent)):
            raise ValueError("提交比例应在 0 到 100 之间")


@dataclass(frozen=True)
class Recommendation:
    mode: str
    cpu_percent: int
    defer_heavy: bool
    reason: str


def advise(s: Conditions) -> Recommendation:
    """The percentage applies to a proposed background job, never the whole PC."""
    if s.game_running or s.fullscreen:
        return Recommendation("game", 3, True, "游戏或全屏优先")
    away = s.on_ac and s.idle_seconds >= 600
    mode = "away" if away else "work"
    if s.available_bytes < 3 * GIB or s.commit_percent >= 90:
        return Recommendation(mode, 4, True, "内存或提交空间紧张")
    if not s.on_ac:
        return Recommendation(mode, 6, True, "电池供电或电源状态未知")
    if away:
        return Recommendation(mode, 10, False, "插电且已空闲十分钟")
    return Recommendation(mode, 20, False, "日常工作")
