# SPDX-FileCopyrightText: 2026 wubingshuazi
# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (C) 2026 wubingshuazi | https://github.com/wubingshuazi/agent-pc-lite
# See NOTICE.md for GNU AGPLv3 section 7 terms. No warranty.

"""Offline workload guidance. Importing this package does not inspect your computer."""
from .policy import Conditions, Recommendation, advise

__all__ = ["Conditions", "Recommendation", "advise"]
