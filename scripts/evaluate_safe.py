#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Encoding-safe wrapper for evaluate.py
"""

import os
import sys

# Set UTF-8 encoding for output
if sys.platform == "win32":
    import codecs
    sys.stdout = codecs.getwriter("utf-8")(sys.stdout.buffer, "replace")
    sys.stderr = codecs.getwriter("utf-8")(sys.stderr.buffer, "replace")

# Now import and run the real evaluate module
os.chdir(r"C:\Users\张子川\PycharmProjects\BoschCodeChallenge")
exec(open("scripts/evaluate.py", "r", encoding="utf-8").read())
