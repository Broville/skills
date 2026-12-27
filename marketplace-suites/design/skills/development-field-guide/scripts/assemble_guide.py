#!/usr/bin/env python3
"""Compatibility entry: use active version-neutral assemble_catalog.py arguments."""
from runpy import run_path
from pathlib import Path
run_path(str(Path(__file__).with_name('assemble_catalog.py')),run_name='__main__')
