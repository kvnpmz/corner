"""Run the new shared clearance gate on an archived episode as production.py gates would."""
import importlib.util
import sys


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


load("mesh_checks", "/workspace/archive/python-corner/corner/engine/mesh_checks.py")
production = load("production_new", "/workspace/archive/python-corner/corner/engine/production.py")
render_cut = load("render_cut_new", "/workspace/archive/python-corner/corner/engine/render_cut.py")

import directed
import play

directed.prepared()
play.data()
try:
    production.clearance(play)
except ValueError as error:
    print("GATE STOPS:", error)
try:
    render_cut.clearance()
except ValueError as error:
    print("WORKPRINT STOPS:", error)
