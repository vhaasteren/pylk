# Project Context

**Project**: Pylk - Pulsar timing analysis tool
**Last Updated**: 2025-09-19
**Status**: Active development

## Project Overview
Pylk is a Python-based application for pulsar timing analysis, built with PyQt6 for the GUI and PINT for pulsar timing calculations.

## Architecture
- **GUI Framework**: PyQt6 with Qt signals/slots
- **Timing Engine**: PINT (Pulsar timing package)
- **Pattern**: MVC (Model-View-Controller)
- **Testing**: pytest with Qt testing support

## Key Components
- **Main Application**: `pylk/main.py`
- **GUI Widgets**: `pylk/gui/qt/widgets/`
- **Controllers**: `pylk/gui/qt/controllers/`
- **Models**: `pylk/gui/qt/models/`
- **Tests**: `tests/`

## Current State
- Active development on signal architecture improvements
- Recent focus on Qt signal debugging and testing
- Blackboard system for AI memory management

## Development Workflow
- Feature branches for all development
- Comprehensive testing before complex features
- AI-human pair programming with role-based collaboration
- Milestone-based development with human approval gates
