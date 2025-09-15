"""
Test data management for pulsar testing.

This module provides centralized test data management for PINT-compatible
test scenarios, enabling fast and reliable testing without external dependencies.
"""

from .pulsar_test_data import (
    COMPLEX_PULSAR_PAR,
    COMPLEX_PULSAR_TIM,
    MEDIUM_PULSAR_PAR,
    MEDIUM_PULSAR_TIM,
    SIMPLE_PULSAR_PAR,
    SIMPLE_PULSAR_TIM,
)

__all__ = [
    "SIMPLE_PULSAR_PAR",
    "SIMPLE_PULSAR_TIM",
    "MEDIUM_PULSAR_PAR",
    "MEDIUM_PULSAR_TIM",
    "COMPLEX_PULSAR_PAR",
    "COMPLEX_PULSAR_TIM",
]
