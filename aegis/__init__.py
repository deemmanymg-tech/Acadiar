"""Aegis: the fail-closed gate. Every plan passes through here before action."""
from .external_read_gate import AegisExternalReadGate, ApprovedFeed
from .operator_betting_action_lock import OperatorBettingActionLock
