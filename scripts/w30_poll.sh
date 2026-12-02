#!/bin/bash
setsid python3 scripts/w30_poll.py >/dev/null 2>&1 &
exit 0
