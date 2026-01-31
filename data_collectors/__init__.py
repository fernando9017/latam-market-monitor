"""
Data Collectors for LatAm Market Monitor
"""
from .ipc_mexico import IPCCollector
from .currencies import CurrencyCollector

__all__ = ['IPCCollector', 'CurrencyCollector']
