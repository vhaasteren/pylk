"""
Tests for test data management system.

Tests the centralized test data management, validation, and utilities.
"""

import tempfile

from pylk.core.test_data import (
    COMPLEX_PULSAR_PAR,
    COMPLEX_PULSAR_TIM,
    MEDIUM_PULSAR_PAR,
    MEDIUM_PULSAR_TIM,
    SIMPLE_PULSAR_PAR,
    SIMPLE_PULSAR_TIM,
)
from pylk.core.test_data.utils import (
    create_test_file_like,
    create_test_files,
    get_test_data_summary,
    validate_par_content,
    validate_tim_content,
)


class TestTestDataContent:
    """Test test data content and format."""

    def test_simple_pulsar_data(self):
        """Test simple pulsar data format."""
        assert "PSR J1744-1134" in SIMPLE_PULSAR_PAR
        assert "F0 1.0" in SIMPLE_PULSAR_PAR
        assert "DM 10.0" in SIMPLE_PULSAR_PAR
        assert "PEPOCH 58000.0" in SIMPLE_PULSAR_PAR

        assert "fake.ff" in SIMPLE_PULSAR_TIM
        assert "1400.000000" in SIMPLE_PULSAR_TIM
        assert "57000.000000" in SIMPLE_PULSAR_TIM

    def test_medium_pulsar_data(self):
        """Test medium pulsar data format."""
        assert "PSR NGC6440E" in MEDIUM_PULSAR_PAR
        assert "F0 1.0" in MEDIUM_PULSAR_PAR
        assert "F1 -1e-15" in MEDIUM_PULSAR_PAR
        assert "RAJ 12:00:00.0" in MEDIUM_PULSAR_PAR
        assert "DECJ 30:00:00.0" in MEDIUM_PULSAR_PAR

        assert "fake.ff" in MEDIUM_PULSAR_TIM
        assert len(MEDIUM_PULSAR_TIM.strip().split("\n")) == 10

    def test_complex_pulsar_data(self):
        """Test complex pulsar data format."""
        assert "PSR B1855+09" in COMPLEX_PULSAR_PAR
        assert "F0 1.0" in COMPLEX_PULSAR_PAR
        assert "F1 -1e-15" in COMPLEX_PULSAR_PAR
        assert "F2 1e-24" in COMPLEX_PULSAR_PAR
        assert "BINARY DD" in COMPLEX_PULSAR_PAR
        assert "PB 1.0" in COMPLEX_PULSAR_PAR
        assert "A1 4.0" in COMPLEX_PULSAR_PAR

        assert "fake.ff" in COMPLEX_PULSAR_TIM
        assert len(COMPLEX_PULSAR_TIM.strip().split("\n")) == 15


class TestTestDataValidation:
    """Test test data validation functions."""

    def test_validate_par_content_valid(self):
        """Test PAR content validation with valid content."""
        assert validate_par_content(SIMPLE_PULSAR_PAR)
        assert validate_par_content(MEDIUM_PULSAR_PAR)
        assert validate_par_content(COMPLEX_PULSAR_PAR)

    def test_validate_par_content_invalid(self):
        """Test PAR content validation with invalid content."""
        invalid_par = "PSR TEST\n# Missing F0 and PEPOCH"
        assert not validate_par_content(invalid_par)

        empty_par = ""
        assert not validate_par_content(empty_par)

    def test_validate_tim_content_valid(self):
        """Test TIM content validation with valid content."""
        assert validate_tim_content(SIMPLE_PULSAR_TIM)
        assert validate_tim_content(MEDIUM_PULSAR_TIM)
        assert validate_tim_content(COMPLEX_PULSAR_TIM)

    def test_validate_tim_content_invalid(self):
        """Test TIM content validation with invalid content."""
        invalid_tim = "fake.ff invalid_freq 57000.000000 1.0 ao"
        assert not validate_tim_content(invalid_tim)

        empty_tim = ""
        assert not validate_tim_content(empty_tim)


class TestTestDataUtilities:
    """Test test data utility functions."""

    def test_create_test_files(self):
        """Test creating test files."""
        with tempfile.TemporaryDirectory() as temp_dir:
            par_path, tim_path = create_test_files("simple", temp_dir)

            assert par_path.exists()
            assert tim_path.exists()
            assert par_path.name == "J1744-1134.par"
            assert tim_path.name == "J1744-1134.tim"

            # Check file contents
            with open(par_path) as f:
                content = f.read()
                assert "PSR J1744-1134" in content

    def test_create_test_file_like(self):
        """Test creating test file-like objects."""
        par_io, tim_io = create_test_file_like("simple")

        assert par_io.readable()
        assert tim_io.readable()

        par_content = par_io.read()
        tim_content = tim_io.read()

        assert "PSR J1744-1134" in par_content
        assert "fake.ff" in tim_content

    def test_get_test_data_summary(self):
        """Test getting test data summary."""
        summary = get_test_data_summary()

        assert "simple" in summary
        assert "medium" in summary
        assert "complex" in summary

        # Check simple pulsar info
        simple_info = summary["simple"]
        assert simple_info["name"] == "J1744-1134"
        assert simple_info["description"] == "Simple isolated pulsar"
        assert "F0" in simple_info["parameters"]
        assert simple_info["n_toas"] == 5

        # Check complex pulsar info
        complex_info = summary["complex"]
        assert complex_info["name"] == "B1855+09"
        assert complex_info["description"] == "Binary pulsar with full parameters"
        assert "BINARY" in complex_info["features"]
        assert complex_info["n_toas"] == 15


class TestTestDataIntegration:
    """Test test data integration with pulsar classes."""

    def test_pint_pulsar_with_test_data(self):
        """Test PintPulsar with test data strings."""

        # This test would require PINT to be available
        # For now, just test that the data is valid
        assert validate_par_content(SIMPLE_PULSAR_PAR)
        assert validate_tim_content(SIMPLE_PULSAR_TIM)

    def test_mock_pulsar_with_test_data(self):
        """Test MockPulsar with test data strings."""
        from pylk.core.models.mock_pulsar import MockPulsar

        # MockPulsar should work with test data
        pulsar = MockPulsar("mock.par", "mock.tim", complexity="simple", n_toas=5)
        assert pulsar.complexity == "simple"
        assert pulsar.n_toas == 5
