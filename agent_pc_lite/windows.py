# SPDX-FileCopyrightText: 2026 wubingshuazi
# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (C) 2026 wubingshuazi | https://github.com/wubingshuazi/agent-pc-lite
# See NOTICE.md for GNU AGPLv3 section 7 terms. No warranty.

"""Read only the indicators needed by the policy. No window titles or paths."""
import ctypes as c
from ctypes import wintypes as w
import os

from .policy import Conditions


def _dll(name):
    if os.name != "nt":
        raise RuntimeError("实时查询和空任务组验证需要 Windows。其他平台可使用 demo。")
    return c.WinDLL(name, use_last_error=True)


def _api(lib, name, result, *types):
    fn = getattr(lib, name)
    fn.restype, fn.argtypes = result, types
    return fn


def _checked(result):
    if not result:
        raise c.WinError(c.get_last_error())
    return result


class _Input(c.Structure):
    _fields_ = [("size", w.UINT), ("time", w.DWORD)]


class _Power(c.Structure):
    _fields_ = [("ac", c.c_ubyte), ("other", c.c_ubyte * 11)]


class _Memory(c.Structure):
    _fields_ = [("size", w.DWORD), ("load", w.DWORD)] + [
        (field, c.c_ulonglong)
        for field in ("total", "available", "limit", "free", "virtual", "vfree", "extended")
    ]


class _Monitor(c.Structure):
    _fields_ = [("size", w.DWORD), ("area", w.RECT), ("work", w.RECT), ("flags", w.DWORD)]


class _Process(c.Structure):
    _fields_ = [
        ("size", w.DWORD), ("usage", w.DWORD), ("pid", w.DWORD), ("heap", c.c_size_t),
        ("module", w.DWORD), ("threads", w.DWORD), ("parent", w.DWORD), ("base", w.LONG),
        ("flags", w.DWORD), ("exe", w.WCHAR * 260)
    ]


def _fullscreen(user):
    hwnd = _api(user, "GetForegroundWindow", w.HWND)()
    if not hwnd or hwnd == _api(user, "GetShellWindow", w.HWND)():
        return False
    window, monitor = w.RECT(), _Monitor()
    monitor.size = c.sizeof(monitor)
    where = _api(user, "MonitorFromWindow", w.HANDLE, w.HWND, w.DWORD)(hwnd, 2)
    if not _api(user, "GetWindowRect", w.BOOL, w.HWND, c.POINTER(w.RECT))(hwnd, c.byref(window)):
        return False
    get_info = _api(user, "GetMonitorInfoW", w.BOOL, w.HANDLE, c.POINTER(_Monitor))
    _checked(get_info(where, c.byref(monitor)))
    area = monitor.area
    return (window.left <= area.left + 2 and window.top <= area.top + 2
            and window.right >= area.right - 2 and window.bottom >= area.bottom - 2)


def _game_running(kernel, names):
    if not names:
        return False
    wanted = {name.strip().casefold() for name in names}
    if any(not n.endswith(".exe") or "/" in n or "\\" in n for n in wanted):
        raise ValueError("请只指定进程名，例如 game.exe")
    snap = _api(kernel, "CreateToolhelp32Snapshot", w.HANDLE, w.DWORD, w.DWORD)(2, 0)
    if snap == w.HANDLE(-1).value:
        raise c.WinError(c.get_last_error())
    try:
        record = _Process()
        record.size = c.sizeof(record)
        first = _api(kernel, "Process32FirstW", w.BOOL, w.HANDLE, c.POINTER(_Process))
        advance = _api(kernel, "Process32NextW", w.BOOL, w.HANDLE, c.POINTER(_Process))
        ok = first(snap, c.byref(record))
        while ok:
            if record.exe.casefold() in wanted:
                return True
            ok = advance(snap, c.byref(record))
        if c.get_last_error() != 18:  # ERROR_NO_MORE_FILES
            raise c.WinError(c.get_last_error())
        return False
    finally:
        _api(kernel, "CloseHandle", w.BOOL, w.HANDLE)(snap)


def observe(game_names=()):
    kernel, user = _dll("kernel32"), _dll("user32")
    last, power, mem = _Input(c.sizeof(_Input), 0), _Power(), _Memory()
    mem.size = c.sizeof(mem)
    ac = _api(kernel, "GetSystemPowerStatus", w.BOOL, c.POINTER(_Power))(c.byref(power))
    got_input = _api(user, "GetLastInputInfo", w.BOOL, c.POINTER(_Input))(c.byref(last))
    ticks = _api(kernel, "GetTickCount64", c.c_ulonglong)()
    idle = ((ticks - last.time) & 0xffffffff) // 1000 if got_input else 0
    _checked(_api(kernel, "GlobalMemoryStatusEx", w.BOOL, c.POINTER(_Memory))(c.byref(mem)))
    usage = 100 * (mem.limit - mem.free) / mem.limit if mem.limit else 100
    return Conditions(bool(ac and power.ac == 1), idle, mem.available, usage,
                      _fullscreen(user), _game_running(kernel, game_names))


def probe_caps():
    """Set and read CPU ceilings on a new, unnamed, empty job. Never attach a process."""
    class Rate(c.Structure):
        _fields_ = [("flags", w.DWORD), ("rate", w.DWORD)]

    kernel = _dll("kernel32")
    create = _api(kernel, "CreateJobObjectW", w.HANDLE, c.c_void_p, w.LPCWSTR)
    set_rate = _api(kernel, "SetInformationJobObject", w.BOOL,
                    w.HANDLE, c.c_int, c.POINTER(Rate), w.DWORD)
    query = _api(kernel, "QueryInformationJobObject", w.BOOL,
                 w.HANDLE, c.c_int, c.POINTER(Rate), w.DWORD, c.c_void_p)
    job = _checked(create(None, None))
    verified = []
    try:
        for percent in (3, 4, 6, 10, 20):
            # JobObjectCpuRateControlInformation = 15, ENABLE | HARD_CAP = 5.
            sent, read = Rate(5, percent * 100), Rate()
            _checked(set_rate(job, 15, c.byref(sent), c.sizeof(sent)))
            _checked(query(job, 15, c.byref(read), c.sizeof(read), None))
            if (sent.flags, sent.rate) != (read.flags, read.rate):
                raise RuntimeError("系统读回的限制与设置值不同")
            verified.append(percent)
    finally:
        _api(kernel, "CloseHandle", w.BOOL, w.HANDLE)(job)
    return verified
