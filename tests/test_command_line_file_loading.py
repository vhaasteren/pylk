"""Tests for command-line file loading functionality."""

import os
import tempfile

from pylk.app import _parse_arguments, _validate_file_arguments


class TestArgumentParsing:
    """Test argument parsing functionality."""

    def test_parse_arguments_no_files(self):
        """Test parsing with no file arguments."""
        args = _parse_arguments(["pylk"])
        assert args.parfile is None
        assert args.timfile is None
        assert args.parfile_kw is None
        assert args.timfile_kw is None
        assert args.testpulsar is False
        assert args.debug is False

    def test_parse_arguments_positional_files(self):
        """Test parsing with positional file arguments."""
        args = _parse_arguments(["pylk", "test.par", "test.tim"])
        assert args.parfile == "test.par"
        assert args.timfile == "test.tim"
        assert args.parfile_kw is None
        assert args.timfile_kw is None

    def test_parse_arguments_keyword_files(self):
        """Test parsing with keyword file arguments."""
        args = _parse_arguments(["pylk", "--parfile", "test.par", "--timfile", "test.tim"])
        assert args.parfile is None
        assert args.timfile is None
        assert args.parfile_kw == "test.par"
        assert args.timfile_kw == "test.tim"

    def test_parse_arguments_mixed_options(self):
        """Test parsing with mixed options."""
        args = _parse_arguments(["pylk", "--debug", "--testpulsar"])
        assert args.debug is True
        assert args.testpulsar is True
        assert args.parfile is None
        assert args.timfile is None

    def test_parse_arguments_positional_with_options(self):
        """Test parsing with positional files and other options."""
        args = _parse_arguments(["pylk", "--debug", "test.par", "test.tim"])
        assert args.debug is True
        assert args.parfile == "test.par"
        assert args.timfile == "test.tim"


class TestFileValidation:
    """Test file validation functionality."""

    def test_validate_no_files(self):
        """Test validation with no files specified."""
        args = _parse_arguments(["pylk"])
        parfile, timfile, exit_code = _validate_file_arguments(args)
        assert parfile is None
        assert timfile is None
        assert exit_code == 0

    def test_validate_positional_files_exist(self):
        """Test validation with existing positional files."""
        with tempfile.NamedTemporaryFile(suffix=".par", delete=False) as par_file:
            par_path = par_file.name
        with tempfile.NamedTemporaryFile(suffix=".tim", delete=False) as tim_file:
            tim_path = tim_file.name

        try:
            args = _parse_arguments(["pylk", par_path, tim_path])
            parfile, timfile, exit_code = _validate_file_arguments(args)
            assert parfile == par_path
            assert timfile == tim_path
            assert exit_code == 0
        finally:
            os.unlink(par_path)
            os.unlink(tim_path)

    def test_validate_keyword_files_exist(self):
        """Test validation with existing keyword files."""
        with tempfile.NamedTemporaryFile(suffix=".par", delete=False) as par_file:
            par_path = par_file.name
        with tempfile.NamedTemporaryFile(suffix=".tim", delete=False) as tim_file:
            tim_path = tim_file.name

        try:
            args = _parse_arguments(["pylk", "--parfile", par_path, "--timfile", tim_path])
            parfile, timfile, exit_code = _validate_file_arguments(args)
            assert parfile == par_path
            assert timfile == tim_path
            assert exit_code == 0
        finally:
            os.unlink(par_path)
            os.unlink(tim_path)

    def test_validate_positional_files_missing(self):
        """Test validation with missing positional files."""
        args = _parse_arguments(["pylk", "nonexistent.par", "nonexistent.tim"])
        parfile, timfile, exit_code = _validate_file_arguments(args)
        assert parfile is None
        assert timfile is None
        assert exit_code == 1

    def test_validate_keyword_files_missing(self):
        """Test validation with missing keyword files."""
        args = _parse_arguments(
            ["pylk", "--parfile", "nonexistent.par", "--timfile", "nonexistent.tim"]
        )
        parfile, timfile, exit_code = _validate_file_arguments(args)
        assert parfile is None
        assert timfile is None
        assert exit_code == 1

    def test_validate_positional_incomplete(self):
        """Test validation with incomplete positional arguments."""
        args = _parse_arguments(["pylk", "test.par"])
        parfile, timfile, exit_code = _validate_file_arguments(args)
        assert parfile is None
        assert timfile is None
        assert exit_code == 1

    def test_validate_keyword_incomplete(self):
        """Test validation with incomplete keyword arguments."""
        args = _parse_arguments(["pylk", "--parfile", "test.par"])
        parfile, timfile, exit_code = _validate_file_arguments(args)
        assert parfile is None
        assert timfile is None
        assert exit_code == 1

    def test_validate_precedence_positional_over_keyword(self):
        """Test that positional arguments take precedence over keyword arguments."""
        with tempfile.NamedTemporaryFile(suffix=".par", delete=False) as par_file:
            par_path = par_file.name
        with tempfile.NamedTemporaryFile(suffix=".tim", delete=False) as tim_file:
            tim_path = tim_file.name

        try:
            # Both positional and keyword arguments provided
            args = _parse_arguments(
                [
                    "pylk",
                    par_path,
                    tim_path,  # positional
                    "--parfile",
                    "other.par",
                    "--timfile",
                    "other.tim",  # keyword
                ]
            )
            parfile, timfile, exit_code = _validate_file_arguments(args)
            # Should use positional arguments
            assert parfile == par_path
            assert timfile == tim_path
            assert exit_code == 0
        finally:
            os.unlink(par_path)
            os.unlink(tim_path)


class TestIntegration:
    """Test integration with main application."""

    def test_main_argument_parsing_integration(self):
        """Test that argument parsing works correctly in main function."""
        from pylk.app import _parse_arguments

        # Test positional arguments
        args = _parse_arguments(["pylk", "test.par", "test.tim"])
        assert args.parfile == "test.par"
        assert args.timfile == "test.tim"

        # Test keyword arguments
        args = _parse_arguments(["pylk", "--parfile", "test.par", "--timfile", "test.tim"])
        assert args.parfile_kw == "test.par"
        assert args.timfile_kw == "test.tim"

        # Test mixed options
        args = _parse_arguments(["pylk", "--debug", "--testpulsar"])
        assert args.debug is True
        assert args.testpulsar is True

    def test_file_validation_integration(self):
        """Test file validation logic."""
        from pylk.app import _parse_arguments

        # Test with no files
        args = _parse_arguments(["pylk"])
        parfile, timfile, exit_code = _validate_file_arguments(args)
        assert parfile is None
        assert timfile is None
        assert exit_code == 0

        # Test with missing files (should return error code)
        args = _parse_arguments(["pylk", "nonexistent.par", "nonexistent.tim"])
        parfile, timfile, exit_code = _validate_file_arguments(args)
        assert parfile is None
        assert timfile is None
        assert exit_code == 1
