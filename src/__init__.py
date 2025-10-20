"""
DualSense to NGC Adapter

A software/hardware project to convert DualSense (PS5) controller inputs
to GameCube (NGC) controller protocol signals.
"""

__version__ = "0.1.0"
__author__ = "DualSense_to_NGC Project"

from .ngc_protocol import NGCControllerState, NGCPollCommand, NGCProtocol
from .controller_mapper import DualSenseState, MappingConfig, ControllerMapper
from .ngc_emulator import NGCEmulator

__all__ = [
    'NGCControllerState',
    'NGCPollCommand',
    'NGCProtocol',
    'DualSenseState',
    'MappingConfig',
    'ControllerMapper',
    'NGCEmulator',
]