# Current Task

**Task**: Implement removal of --gui command-line option
**Role**: implementer
**Goal**: Remove the --gui command-line option from pylk since Qt is now the default and only GUI framework
**Files to Modify**: pylk/app.py, pylk/gui/factory.py, Makefile, AI assistant prompts
**Files to Create**: None
**Status**: ✅ COMPLETED - All milestones implemented and committed

**Implementation Requirements**:
- ✅ Remove --gui argument from pylk/app.py argument parser
- ✅ Remove gui_framework parameter from GuiFactory.create_main_window()
- ✅ Remove get_supported_frameworks() method from GuiFactory
- ✅ Update method calls to not pass args.gui parameter
- ✅ Remove GUI framework selection logic
- ✅ Clean up documentation references

**Current Phase**: ✅ COMPLETED - Ready for merge
**Commit**: 02d8f0e - feat(pylk): remove --gui command-line option and simplify GUI factory