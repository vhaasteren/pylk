"""
Command-line interface for pylk with backend selection.

This module provides the main command-line interface for pylk with
support for selecting different backends (Vela.jl, PINT, Mock).
"""

import argparse
from pathlib import Path

from .core.backend_manager import BackendManager, BackendStatusManager


def parse_arguments():
    """Parse command-line arguments with elegant backend selection"""
    parser = argparse.ArgumentParser(description="pylk - Pulsar Timing Analysis GUI")

    # File input options
    parser.add_argument("--parfile", type=Path, help="Pulsar parameter file (.par)")
    parser.add_argument("--timfile", type=Path, help="Timing file (.tim)")
    parser.add_argument("--testpulsar", action="store_true", help="Load test pulsar (mock backend)")

    # Backend selection
    parser.add_argument(
        "--backend",
        choices=["vela", "pint", "mock"],
        default="vela",
        help="Backend to use (default: vela)",
    )

    return parser.parse_args()


def create_pulsar_backend(args, status_manager):
    """Create appropriate pulsar backend based on arguments"""
    backend_manager = BackendManager(status_manager)

    if args.testpulsar:
        # Test pulsar always uses mock backend
        return backend_manager.create_backend("mock", "", "")

    if not args.parfile or not args.timfile:
        raise ValueError("Both --parfile and --timfile are required (or use --testpulsar)")

    # Create backend based on selection
    return backend_manager.create_backend(args.backend, args.parfile, args.timfile)


def main():
    """Main application entry point"""
    args = parse_arguments()

    # Initialize status manager
    status_manager = BackendStatusManager()

    # Create appropriate pulsar backend
    try:
        pulsar = create_pulsar_backend(args, status_manager)
        print(f"Successfully loaded pulsar with {args.backend} backend")

        # Print some basic information
        if hasattr(pulsar, "get_mock_info"):
            # Mock pulsar
            info = pulsar.get_mock_info()
            print(f"Mock pulsar info: {info}")
        else:
            # Real pulsar backends
            print(f"Model type: {type(pulsar.model)}")
            print(f"TOAs type: {type(pulsar.toas)}")

    except Exception as e:
        print(f"Error loading pulsar: {e}")
        return 1

    # For now, just print success - GUI integration will come later
    print("Backend integration successful! GUI integration coming soon...")

    return 0


if __name__ == "__main__":
    exit(main())
