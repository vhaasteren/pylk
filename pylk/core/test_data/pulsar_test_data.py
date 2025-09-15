"""
Pulsar test data string definitions for PINT-compatible testing.

This module provides standardized test data in PINT-compatible formats
for fast, reliable testing without external file dependencies.
"""

# Simple pulsar - isolated, basic parameters
SIMPLE_PULSAR_PAR = """PSR J1744-1134
ELAT 0
ELONG 0
F0 1.0
DM 10.0
PEPOCH 58000.0
"""

SIMPLE_PULSAR_TIM = """FORMAT 1
fake.ff 1400.000000 57000.000000   1.0  ao
fake.ff 1400.000000 57001.000000   1.0  ao
fake.ff 1400.000000 57002.000000   1.0  ao
fake.ff 1400.000000 57003.000000   1.0  ao
fake.ff 1400.000000 57004.000000   1.0  ao
"""

# Medium complexity - globular cluster pulsar
MEDIUM_PULSAR_PAR = """PSR NGC6440E
ELAT 0
ELONG 0
F0 1.0
F1 -1e-15
DM 20.0
PEPOCH 58000.0
RAJ 12:00:00.0
DECJ 30:00:00.0
"""

MEDIUM_PULSAR_TIM = """FORMAT 1
fake.ff 1400.000000 57000.000000   1.0  ao
fake.ff 1400.000000 57001.000000   1.0  ao
fake.ff 1400.000000 57002.000000   1.0  ao
fake.ff 1400.000000 57003.000000   1.0  ao
fake.ff 1400.000000 57004.000000   1.0  ao
fake.ff 1400.000000 57005.000000   1.0  ao
fake.ff 1400.000000 57006.000000   1.0  ao
fake.ff 1400.000000 57007.000000   1.0  ao
fake.ff 1400.000000 57008.000000   1.0  ao
fake.ff 1400.000000 57009.000000   1.0  ao
"""

# Complex pulsar - binary system with full parameters
COMPLEX_PULSAR_PAR = """PSR B1855+09
ELAT 0
ELONG 0
F0 1.0
F1 -1e-15
F2 1e-24
DM 15.0
PEPOCH 58000.0
RAJ 12:00:00.0
DECJ 30:00:00.0
PMRA 10.0
PMDEC -5.0
PX 1.0
BINARY DD
PB 1.0
A1 4.0
T0 58000.0
OM 0.0
ECC 0.0
"""

COMPLEX_PULSAR_TIM = """FORMAT 1
fake.ff 1400.000000 57000.000000   1.0  ao
fake.ff 1400.000000 57001.000000   1.0  ao
fake.ff 1400.000000 57002.000000   1.0  ao
fake.ff 1400.000000 57003.000000   1.0  ao
fake.ff 1400.000000 57004.000000   1.0  ao
fake.ff 1400.000000 57005.000000   1.0  ao
fake.ff 1400.000000 57006.000000   1.0  ao
fake.ff 1400.000000 57007.000000   1.0  ao
fake.ff 1400.000000 57008.000000   1.0  ao
fake.ff 1400.000000 57009.000000   1.0  ao
fake.ff 1400.000000 57010.000000   1.0  ao
fake.ff 1400.000000 57011.000000   1.0  ao
fake.ff 1400.000000 57012.000000   1.0  ao
fake.ff 1400.000000 57013.000000   1.0  ao
fake.ff 1400.000000 57014.000000   1.0  ao
"""


def get_test_data(complexity: str = "simple") -> tuple[str, str]:
    """
    Get test data for specified complexity level.

    Args:
        complexity: Test complexity level ("simple", "medium", "complex")

    Returns:
        Tuple of (PAR content, TIM content)

    Raises:
        ValueError: If complexity level is not recognized
    """
    if complexity == "simple":
        return SIMPLE_PULSAR_PAR, SIMPLE_PULSAR_TIM
    elif complexity == "medium":
        return MEDIUM_PULSAR_PAR, MEDIUM_PULSAR_TIM
    elif complexity == "complex":
        return COMPLEX_PULSAR_PAR, COMPLEX_PULSAR_TIM
    else:
        raise ValueError(f"Unknown complexity level: {complexity}")


def get_test_data_info(complexity: str = "simple") -> dict[str, any]:
    """
    Get information about test data for specified complexity level.

    Args:
        complexity: Test complexity level ("simple", "medium", "complex")

    Returns:
        Dictionary with test data information
    """
    info = {
        "simple": {
            "name": "J1744-1134",
            "description": "Simple isolated pulsar",
            "parameters": ["F0", "DM"],
            "n_toas": 5,
            "features": ["basic timing"],
        },
        "medium": {
            "name": "NGC6440E",
            "description": "Globular cluster pulsar",
            "parameters": ["F0", "F1", "DM", "RAJ", "DECJ"],
            "n_toas": 10,
            "features": ["basic timing", "position", "spindown"],
        },
        "complex": {
            "name": "B1855+09",
            "description": "Binary pulsar with full parameters",
            "parameters": [
                "F0",
                "F1",
                "F2",
                "DM",
                "RAJ",
                "DECJ",
                "PMRA",
                "PMDEC",
                "PX",
                "PB",
                "A1",
                "T0",
                "OM",
                "ECC",
            ],
            "n_toas": 15,
            "features": [
                "basic timing",
                "position",
                "spindown",
                "proper motion",
                "parallax",
                "binary",
            ],
        },
    }

    if complexity not in info:
        raise ValueError(f"Unknown complexity level: {complexity}")

    return info[complexity]
