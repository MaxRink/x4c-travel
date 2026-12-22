#!/usr/bin/env python3
"""Check offline planning fixtures without loading third-party code."""
import os,subprocess,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.exit(subprocess.call([sys.executable,'-B','-m','unittest','discover','-s','tests','-v'],cwd=root))

