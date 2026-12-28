@echo off
rem SPDX-FileCopyrightText: 2026 wubingshuazi
rem SPDX-License-Identifier: AGPL-3.0-only
rem Copyright (C) 2026 wubingshuazi | https://github.com/wubingshuazi/agent-pc-lite
rem See NOTICE.md for GNU AGPLv3 section 7 terms. No warranty.
setlocal
echo Agent PC Lite  v0.1.1   ^|   https://github.com/wubingshuazi/agent-pc-lite
echo AGPL-3.0-only   ^|   See LICENSE and NOTICE.md   ^|   No warranty
pushd "%~dp0" || exit /b 1
where py.exe >nul 2>nul
if errorlevel 1 (
  python -B -X utf8 -m agent_pc_lite demo
) else (
  py -3 -B -X utf8 -m agent_pc_lite demo
)
set "result=%errorlevel%"
popd
if not defined DEMO_NO_PAUSE pause
exit /b %result%
