"""Shared two lines for the examples: find the library, name the output."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))


def out(name):
    return os.path.join(HERE, 'out', name)
