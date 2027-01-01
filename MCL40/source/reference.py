"""2026-12-26 · Codex。实导原件并恢复透明层，保留原材质参数作为同灯光对照。"""
import os
from pathlib import Path
import bpy
ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/'source'
os.environ['MCL_MODULES']='reference_stage'
os.environ['MCL_REFERENCE']='1'
exec(compile((SRC/'build.py').read_text(encoding='utf8'),str(SRC/'build.py'),'exec'),globals())
