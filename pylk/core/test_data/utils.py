"""
Test data utilities for pulsar testing.

This module provides utilities for working with test data, including
validation, formatting, and conversion functions.
"""

from io import StringIO
from pathlib import Path
from typing import Union

from .pulsar_test_data import get_test_data, get_test_data_info


def validate_par_content(par_content: str) -> bool:
    """
    Validate PAR file content format.

    Args:
        par_content: PAR file content as string

    Returns:
        True if valid, False otherwise
    """
    required_fields = ["F0", "PEPOCH"]
    lines = par_content.strip().split("\n")

    # Check for required fields
    field_names = [line.split()[0] for line in lines if line.strip() and not line.startswith("#")]

    for field in required_fields:
        if field not in field_names:
            return False

    return True


def validate_tim_content(tim_content: str) -> bool:
    """
    Validate TIM file content format.

    Args:
        tim_content: TIM file content as string

    Returns:
        True if valid, False otherwise
    """
    lines = tim_content.strip().split("\n")

    # Check for at least one TOA line
    if not lines:
        return False

    # Check format of first TOA line
    first_line = lines[0].strip()
    if not first_line:
        return False

    parts = first_line.split()
    if len(parts) < 4:
        return False

    # Check that frequency is numeric
    try:
        float(parts[1])
    except ValueError:
        return False

    # Check that MJD is numeric
    try:
        float(parts[2])
    except ValueError:
        return False

    return True


def create_test_files(
    complexity: str = "simple", output_dir: Union[str, Path] = "."
) -> tuple[Path, Path]:
    """
    Create test PAR and TIM files for specified complexity level.

    Args:
        complexity: Test complexity level ("simple", "medium", "complex")
        output_dir: Directory to create files in

    Returns:
        Tuple of (PAR file path, TIM file path)
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    par_content, tim_content = get_test_data(complexity)
    info = get_test_data_info(complexity)

    par_path = output_dir / f"{info['name']}.par"
    tim_path = output_dir / f"{info['name']}.tim"

    with open(par_path, "w") as f:
        f.write(par_content)

    with open(tim_path, "w") as f:
        f.write(tim_content)

    return par_path, tim_path


def create_test_file_like(complexity: str = "simple") -> tuple[StringIO, StringIO]:
    """
    Create test file-like objects for specified complexity level.

    Args:
        complexity: Test complexity level ("simple", "medium", "complex")

    Returns:
        Tuple of (PAR StringIO, TIM StringIO)
    """
    par_content, tim_content = get_test_data(complexity)

    par_io = StringIO(par_content)
    tim_io = StringIO(tim_content)

    return par_io, tim_io


def get_test_data_summary() -> dict[str, dict]:
    """
    Get summary of all available test data.

    Returns:
        Dictionary with test data summary
    """
    complexities = ["simple", "medium", "complex"]
    summary = {}

    for complexity in complexities:
        info = get_test_data_info(complexity)
        summary[complexity] = info

    return summary
