# SPDX-FileCopyrightText: 2026 wubingshuazi
# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (C) 2026 wubingshuazi | https://github.com/wubingshuazi/agent-pc-lite
# See NOTICE.md for GNU AGPLv3 section 7 terms. No warranty.

"""Command-line entry for Agent PC Lite."""
import argparse
from dataclasses import asdict
import json
import sys
from .policy import Conditions, GIB, advise


def scenarios():
    return [
        ("日常工作", Conditions(True, 30, 8 * GIB, 40)),
        ("全屏游戏", Conditions(True, 10, 8 * GIB, 40, fullscreen=True)),
        ("电池供电", Conditions(False, 60, 8 * GIB, 40)),
        ("内存紧张", Conditions(True, 30, 2 * GIB, 75)),
        ("暂时离开", Conditions(True, 610, 8 * GIB, 40)),
    ]


def main(argv=None):
    parser = argparse.ArgumentParser(description="给出后台任务的 CPU 上限建议，不修改现有进程。")
    parser.add_argument("action", nargs="?", choices=["demo", "status", "probe"], default="demo")
    parser.add_argument("--game-exe", action="append", default=[], help="额外识别的游戏进程名，可重复")
    parser.add_argument("--json", action="store_true", help="输出可读入程序的 JSON")
    args = parser.parse_args(argv)
    if args.game_exe and args.action != "status":
        parser.error("--game-exe 只用于 status")
    try:
        if args.action == "probe":
            from .windows import probe_caps
            rates = probe_caps()
            print(json.dumps({"verified_percent": rates}) if args.json else
                  "空任务组验证通过  " + "  ".join(f"{n}%" for n in rates))
            return 0
        if args.action == "status":
            from .windows import observe
            cases = [("当前状态", observe(args.game_exe))]
        else:
            cases = scenarios()
        rows = [{"scenario": name, **asdict(advise(s))} for name, s in cases]
        if args.json:
            print(json.dumps(rows, ensure_ascii=False, indent=2))
        else:
            print("Agent PC Lite    " + ("五种模拟场景" if args.action == "demo" else "本机单次采样"))
            for row in rows:
                wait = "建议暂缓重任务" if row["defer_heavy"] else "可以安排后台任务"
                print(f"{row['scenario']}   {row['cpu_percent']:>2}%   {wait}   {row['reason']}")
            print("百分比为单组后台任务建议值。没有启动作业或修改系统。")
        return 0
    except (ValueError, RuntimeError, OSError) as exc:
        print(str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
