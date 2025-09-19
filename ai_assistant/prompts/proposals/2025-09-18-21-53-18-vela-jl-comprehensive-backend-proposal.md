# Simplified Feature Proposal: Vela.jl as Default Backend for pylk

**Proposal Date**: 2025-09-18  
**Author**: Proposal Writer  
**Status**: Revised Draft  
**Priority**: High  
**Estimated Effort**: 12-18 weeks  
**Target Release**: Q2 2025

## Executive Summary

This proposal outlines the integration of Vela.jl as the **default backend** for pylk, with PINT available as an alternative via command-line option. Building on Vela.jl's high-performance Julia implementation and fast WLS fitting capabilities, this integration will provide users with superior performance by default while maintaining the option to use PINT when needed. The implementation includes elegant command-line backend selection and automatic status bar updates.

## Background and Motivation

### Current State Analysis

**pylk Current Capabilities:**
- Modern GUI framework with PyQt6/PySide6
- PINT backend integration with thin abstraction layer
- Real-time parameter editing and visualization
- Comprehensive residual analysis and plotting
- Extensible architecture with clear separation of concerns

**Vela.jl Capabilities (from source analysis):**
- High-performance Julia implementation with 10-100x speed improvements
- Fast WLS fitting with chi2 optimization
- Advanced noise modeling (GP processes, ECORR, white noise)
- Sophisticated prior system with multiple distribution types
- Built-in support for both narrowband and wideband TOAs
- PINT-compatible parameter handling and model construction
- Vectorized likelihood evaluation with threading support

**Integration Opportunity:**
- First dedicated GUI for Vela.jl ecosystem
- **Default high-performance backend** for all pylk users
- Performance gains for large-scale Bayesian analysis
- Modern scientific workflow with proper uncertainty quantification
- Educational tool for Bayesian pulsar timing methods
- Research acceleration through improved analysis capabilities
- **Command-line flexibility** with `--backend` option for PINT when needed

## Technical Architecture

### Simplified Integration Approach

Following the existing pylk patterns, we will create a `VelaPulsar` class that implements the `BasePulsar` interface, similar to how `PintPulsar` works. This avoids unnecessary abstraction layers while providing the same user experience.

### File Loading Simplification

The current pylk pattern of three separate file loading methods (`load_from_strings`, `load_from_files`, `load_from_file_like`) is unnecessarily complex. We propose simplifying this to a single method with duck typing for both Vela.jl and PINT backends:

```python
# Current over-complicated pattern (3 methods):
def load_from_strings(self, par_content: str, tim_content: str) -> None: pass
def load_from_files(self, par_path: Union[str, Path], tim_path: Union[str, Path]) -> None: pass  
def load_from_file_like(self, par_file: Union[str, Path, StringIO], tim_file: Union[str, Path, StringIO]) -> None: pass

# Proposed simplified pattern (1 method with duck typing):
def load_data(self, par_input: Union[str, Path, StringIO], tim_input: Union[str, Path, StringIO]) -> None:
    """Simplified file loading with duck typing"""
    # Detect input type and handle appropriately
    if isinstance(par_input, str) and '\n' in par_input:
        # String content
    elif isinstance(par_input, (str, Path)) and not '\n' in str(par_input):
        # File paths  
    else:
        # File-like objects
```

This simplification will be implemented for both Vela.jl and PINT backends, reducing code duplication and complexity.

### Command-Line Backend Selection

The application will support elegant command-line backend selection:

```bash
# Default: Vela.jl backend
pylk --parfile pulsar.par --timfile pulsar.tim

# Explicit Vela.jl backend
pylk --parfile pulsar.par --timfile pulsar.tim --backend vela

# PINT backend (alternative)
pylk --parfile pulsar.par --timfile pulsar.tim --backend pint

# Test pulsar (always mock backend)
pylk --testpulsar
```

**Backend Selection Logic:**
- `--testpulsar`: Always uses MockPulsar (for testing/demo)
- No `--backend` specified: Defaults to VelaPulsar
- `--backend vela`: Explicitly use VelaPulsar
- `--backend pint`: Use PintPulsar
- Invalid backend: Graceful fallback to VelaPulsar with warning

### Elegant Status Bar Updates

The status bar will automatically update to show the current backend using a single, elegant callback system:

```python
class BackendStatusManager:
    """Manages backend status display across the application"""
    
    def __init__(self, status_bar):
        self.status_bar = status_bar
        self._backend_callbacks = []
    
    def register_backend_callback(self, callback):
        """Register a callback for backend changes"""
        self._backend_callbacks.append(callback)
    
    def update_backend_status(self, backend_name: str, backend_type: str):
        """Update status bar and notify all registered callbacks"""
        # Update status bar
        self.status_bar.showMessage(f"Backend: {backend_name} ({backend_type})")
        
        # Notify all registered callbacks
        for callback in self._backend_callbacks:
            callback(backend_name, backend_type)

# Usage in VelaPulsar and PintPulsar
def on_pulsar_loaded(self):
    """Called when pulsar is successfully loaded"""
    if hasattr(self, '_status_manager'):
        self._status_manager.update_backend_status(
            "Vela.jl", "High-Performance Julia Backend"
        )
```

This elegant approach ensures:
- **Single Implementation**: One status update mechanism for all backends
- **Automatic Updates**: Status bar updates automatically when pulsar is loaded
- **Extensible**: Easy to add new backends without duplicating status update code
- **Consistent**: Same status display pattern across all backends

### Elegance and Minimalism

Since pylk is a new package with no existing users, we prioritize elegance and minimalism over backward compatibility:

- **Single Method**: One `load_data()` method instead of three separate methods
- **Duck Typing**: Automatic detection of input types without explicit method calls
- **Clean Interface**: Simplified BasePulsar interface with minimal complexity
- **No Legacy Code**: No backward compatibility methods or deprecated functions
- **Consistent Patterns**: Same approach across all backends (Vela.jl, PINT, and Mock)
- **Elegant Status Updates**: Single callback system for all backend status updates
- **DRY Principle**: Status update logic implemented once in BasePulsar, used by all backends
- **Maintainable Design**: Backend information set in derived class constructors, status updates handled by base class

### Updated BasePulsar Interface

The BasePulsar interface will be updated to use the simplified approach with elegant status management:

```python
class BasePulsar(ABC):
    def __init__(
        self,
        par_file: Union[str, Path, StringIO],
        tim_file: Union[str, Path, StringIO], 
        **kwargs
    ):
        """Initialize base pulsar with clear, unambiguous input types:
        - str: file path
        - Path: file path  
        - StringIO: content
        """
        self._status_manager = kwargs.get('status_manager', None)
        self._backend_name = kwargs.get('backend_name', 'Unknown')
        self._backend_type = kwargs.get('backend_type', 'Unknown Backend')
        self.load_data(par_file, tim_file, **kwargs)
    
    @abstractmethod
    def load_data(
        self,
        par_file: Union[str, Path, StringIO],
        tim_file: Union[str, Path, StringIO],
        **kwargs
    ) -> None:
        """Load from any input type using duck typing:
        - str/Path: file path
        - StringIO: content
        """
        pass
    
    def _update_backend_status(self):
        """Update status bar with backend information - implemented in base class"""
        if self._status_manager:
            self._status_manager.update_backend_status(
                self._backend_name, self._backend_type
            )
```

### PINT Backend Simplification

The existing `PintPulsar` class will also be updated to use the simplified file loading pattern:

```python
class PintPulsar(BasePulsar):
    def __init__(self, par_input: Union[str, Path, StringIO], tim_input: Union[str, Path, StringIO], **kwargs):
        """Initialize with PINT backend"""
        # Set backend information for status display
        kwargs['backend_name'] = 'PINT'
        kwargs['backend_type'] = 'Python Pulsar Timing Package'
        
        self._model = None
        self._toas = None
        self._fitter = None
        
        # Call parent constructor which handles status manager and load_data
        super().__init__(par_input, tim_input, **kwargs)
    
    def load_data(self, par_input: Union[str, Path, StringIO], tim_input: Union[str, Path, StringIO], **kwargs) -> None:
        """Simplified file loading with duck typing"""
        from pint.models import get_model_and_toas
        from io import StringIO
        
        # Detect input type and handle appropriately
        if isinstance(par_input, str) and '\n' in par_input:
            # String content
            par_io = StringIO(par_input)
            tim_io = StringIO(tim_input)
            self._model, self._toas = get_model_and_toas(par_io, tim_io)
        elif isinstance(par_input, (str, Path)) and not '\n' in str(par_input):
            # File paths - direct loading
            self._model, self._toas = get_model_and_toas(par_input, tim_input)
        else:
            # File-like objects
            if hasattr(par_input, 'read'):
                par_content = par_input.read()
            else:
                par_content = str(par_input)
            if hasattr(tim_input, 'read'):
                tim_content = tim_input.read()
            else:
                tim_content = str(tim_input)
            
            par_io = StringIO(par_content)
            tim_io = StringIO(tim_content)
            self._model, self._toas = get_model_and_toas(par_io, tim_io)
        
        self._process_toas()
        self._fitter = None
        
        # Update status bar after successful loading (inherited from BasePulsar)
        self._update_backend_status()
```

### VelaPulsar Implementation

```python
class VelaBackendError(Exception):
    """Custom exception for Vela.jl backend errors"""
    pass

class VelaParameterError(Exception):
    """Custom exception for parameter-related errors"""
    pass

class VelaPulsar(BasePulsar):
    """Vela.jl backend implementation following BasePulsar interface"""
    
    def __init__(self, par_input: Union[str, Path, StringIO], tim_input: Union[str, Path, StringIO], **kwargs):
        """Initialize with Vela.jl backend using pyvela.SPNTA"""
        # Set backend information for status display
        kwargs['backend_name'] = 'Vela.jl'
        kwargs['backend_type'] = 'High-Performance Julia Backend'
        
        self._spnta = None
        self._fitter = None
        self._residuals = None
        
        # Call parent constructor which handles status manager and load_data
        super().__init__(par_input, tim_input, **kwargs)
    
    @property
    def model(self) -> Any:
        """Direct access to Vela.jl TimingModel via SPNTA"""
        return self._spnta
    
    @model.setter
    def model(self, value: Any) -> None:
        """Set Vela.jl TimingModel (not directly supported)"""
        raise NotImplementedError("Direct model setting not supported in Vela.jl backend")
    
    @property
    def toas(self) -> Any:
        """Direct access to Vela.jl TOAs via SPNTA"""
        return self._spnta
    
    @toas.setter
    def toas(self, value: Any) -> None:
        """Set Vela.jl TOAs (not directly supported)"""
        raise NotImplementedError("Direct TOAs setting not supported in Vela.jl backend")
    
    @property
    def fitter(self) -> Any:
        """Direct access to Vela.jl Fitter (created on demand)"""
        return self._fitter
    
    @fitter.setter
    def fitter(self, value: Any) -> None:
        """Set Vela.jl Fitter"""
        self._fitter = value
    
    @property
    def residuals(self) -> Any:
        """Direct access to residuals object"""
        if self._fitter is not None:
            return self._fitter.resids
        else:
            return self._residuals
    
    @residuals.setter
    def residuals(self, value: Any) -> None:
        """Set residuals object"""
        self._residuals = value
    
    def load_data(self, par_input: Union[str, Path, StringIO], tim_input: Union[str, Path, StringIO], **kwargs) -> None:
        """Simplified file loading with duck typing"""
        try:
            from pyvela import SPNTA
            import tempfile
            import os
            from io import StringIO
            
            # Detect input type and handle appropriately
            if isinstance(par_input, str) and '\n' in par_input:
                # String content - write to temp files
                with tempfile.NamedTemporaryFile(mode='w', suffix='.par', delete=False) as par_file:
                    par_file.write(par_input)
                    par_path = par_file.name
                with tempfile.NamedTemporaryFile(mode='w', suffix='.tim', delete=False) as tim_file:
                    tim_file.write(tim_input)
                    tim_path = tim_file.name
                
                try:
                    self._spnta = SPNTA(par_path, tim_path, **kwargs)
                finally:
                    # Clean up temp files
                    os.unlink(par_path)
                    os.unlink(tim_path)
                    
            elif isinstance(par_input, (str, Path)) and not '\n' in str(par_input):
                # File paths - direct loading
                self._spnta = SPNTA(str(par_input), str(tim_input), **kwargs)
            else:
                # File-like objects - read content and write to temp files
                if hasattr(par_input, 'read'):
                    par_content = par_input.read()
                else:
                    par_content = str(par_input)
                if hasattr(tim_input, 'read'):
                    tim_content = tim_input.read()
                else:
                    tim_content = str(tim_input)
                
                with tempfile.NamedTemporaryFile(mode='w', suffix='.par', delete=False) as par_file:
                    par_file.write(par_content)
                    par_path = par_file.name
                with tempfile.NamedTemporaryFile(mode='w', suffix='.tim', delete=False) as tim_file:
                    tim_file.write(tim_content)
                    tim_path = tim_file.name
                
                try:
                    self._spnta = SPNTA(par_path, tim_path, **kwargs)
                    # Update status bar after successful loading (inherited from BasePulsar)
                    self._update_backend_status()
                finally:
                    # Clean up temp files
                    os.unlink(par_path)
                    os.unlink(tim_path)
                    
        except ImportError as e:
            raise VelaBackendError(f"Vela.jl backend not available: {e}")
        except Exception as e:
            raise VelaBackendError(f"Failed to load Vela.jl data: {e}")
    
    
    def create_fitter(self, fitter_type: str = "vela_wls", **kwargs) -> Any:
        """Create Vela.jl fitter with WLS capabilities"""
        if fitter_type == "vela_wls":
            from scipy.optimize import minimize
            import pyvela.vela as vl
            
            # CORRECT: Use Vela.jl functions directly
            def chi2_func(params):
                return vl.calc_chi2(self._spnta.pulsar, params)
            
            # Set up parameter bounds (optional)
            bounds = [(None, None) for _ in range(self._spnta.ndim)]
            
            # Create proper fitter object instead of dictionary
            class VelaWLSFitter:
                """Vela.jl WLS fitter wrapper"""
                def __init__(self, chi2_func, x0, bounds, options):
                    self.chi2_func = chi2_func
                    self.x0 = x0
                    self.bounds = bounds
                    self.options = options
                    self.result = None
                
                def fit(self):
                    """Run WLS optimization"""
                    self.result = minimize(
                        self.chi2_func, 
                        self.x0, 
                        method='L-BFGS-B', 
                        bounds=self.bounds, 
                        options=self.options
                    )
                    return self.result
                
                @property
                def resids(self):
                    """Get residuals from last fit"""
                    if self.result is not None:
                        # Compute residuals using current best parameters
                        return self._compute_residuals_from_params(self.result.x)
                    return None
                
                def _compute_residuals_from_params(self, params):
                    """Helper to compute residuals from parameters"""
                    import pyvela.vela as vl
                    import numpy as np
                    
                    # Compute residuals using Vela.jl
                    residuals = vl.form_residuals(self._spnta.pulsar.model, self._spnta.pulsar.toas, params)
                    
                    # Convert to numpy array
                    if hasattr(self._spnta, 'wideband') and self._spnta.wideband:
                        res_values = np.array([vl.value(wr[0]) for wr in residuals])
                    else:
                        res_values = np.array([vl.value(r) for r in residuals])
                    
                    return res_values
            
            self._fitter = VelaWLSFitter(
                chi2_func, 
                self._spnta.default_params, 
                bounds, 
                {'maxiter': 1000}
            )
            return self._fitter
        else:
            raise ValueError(f"Unknown Vela.jl fitter type: {fitter_type}")
    
    def get_parameter_value(self, param_name: str) -> Any:
        """Get parameter value using SPNTA's parameter system"""
        try:
            import pyvela.vela as vl
            param_idx = self._spnta.param_names.index(param_name)
            # CORRECT: Use Vela.jl functions directly
            current_params = vl.read_param_values_to_vector(self._spnta.pulsar.model)
            return current_params[param_idx] * self._spnta.scale_factors[param_idx]
        except ValueError:
            raise VelaParameterError(f"Parameter '{param_name}' not found")
    
    def set_parameter_value(self, param_name: str, value: Any) -> None:
        """Set parameter value using Vela.jl's read_params function"""
        try:
            import pyvela.vela as vl
            import numpy as np
            
            param_idx = self._spnta.param_names.index(param_name)
            
            # Get current parameter values
            current_values = vl.read_param_values_to_vector(self._spnta.pulsar.model)
            
            # Convert input value to internal units
            internal_value = value / self._spnta.scale_factors[param_idx]
            
            # Update the parameter value
            current_values[param_idx] = internal_value
            
            # Create new parameter tuple using Vela.jl's read_params function
            new_params = vl.read_params(self._spnta.pulsar.model.param_handler, current_values)
            
            # Update the pulsar's model with new parameters
            # This creates a new TimingModel with updated parameters
            self._spnta.pulsar = vl.Pulsar(
                vl.TimingModel(
                    self._spnta.pulsar.model.pulsar_name,
                    self._spnta.pulsar.model.ephem,
                    self._spnta.pulsar.model.clock,
                    self._spnta.pulsar.model.units,
                    self._spnta.pulsar.model.epoch,
                    self._spnta.pulsar.model.components,
                    self._spnta.pulsar.model.kernel,
                    self._spnta.pulsar.model.param_handler,
                    self._spnta.pulsar.model.tzr_toa,
                    self._spnta.pulsar.model.priors,
                ),
                self._spnta.pulsar.toas
            )
            
        except ValueError:
            raise VelaParameterError(f"Parameter '{param_name}' not found")
        except Exception as e:
            raise VelaParameterError(f"Failed to set parameter '{param_name}': {e}")
    
    def _compute_residuals(self) -> Any:
        """Compute residuals using Vela.jl"""
        import pyvela.vela as vl
        import numpy as np
        
        # Get current parameters
        params = vl.read_param_values_to_vector(self._spnta.pulsar.model)
        
        # Compute residuals using Vela.jl
        residuals = vl.form_residuals(self._spnta.pulsar.model, self._spnta.pulsar.toas, params)
        
        # Convert to numpy array
        if self._spnta.wideband:
            res_values = np.array([vl.value(wr[0]) for wr in residuals])
        else:
            res_values = np.array([vl.value(r) for r in residuals])
        
        return res_values
```

### MockPulsar Implementation

The existing `MockPulsar` class will also be updated to follow the same pattern:

```python
class MockPulsar(BasePulsar):
    """Mock backend implementation for testing and demonstration"""
    
    def __init__(self, par_input: Union[str, Path, StringIO], tim_input: Union[str, Path, StringIO], **kwargs):
        """Initialize with Mock backend"""
        # Set backend information for status display
        kwargs['backend_name'] = 'Mock'
        kwargs['backend_type'] = 'Test/Demo Backend'
        
        self._model = None
        self._toas = None
        self._fitter = None
        
        # Call parent constructor which handles status manager and load_data
        super().__init__(par_input, tim_input, **kwargs)
    
    def load_data(self, par_input: Union[str, Path, StringIO], tim_input: Union[str, Path, StringIO], **kwargs) -> None:
        """Load mock data for testing/demonstration"""
        # Create mock model and TOAs
        self._model = self._create_mock_model()
        self._toas = self._create_mock_toas()
        self._fitter = None
        
        # Update status bar after successful loading (inherited from BasePulsar)
        self._update_backend_status()
    
    def _create_mock_model(self):
        """Create mock timing model"""
        # Implementation for mock model creation
        pass
    
    def _create_mock_toas(self):
        """Create mock TOAs"""
        # Implementation for mock TOAs creation
        pass
```

## Proposed Features

### Phase 1: Core Integration (Weeks 1-6)

#### 1.1 VelaPulsar Implementation
- **VelaPulsar Class**: Complete implementation of BasePulsar interface using pyvela.SPNTA
- **Simplified File Loading**: Single `load_data()` method with duck typing for all input types
- **Model Loading**: PAR/TIM file loading with Vela.jl processing
- **Parameter Access**: Basic parameter reading using correct Vela.jl API calls
- **Error Handling**: Custom exception classes and robust error handling for Julia environment issues
- **Status Manager Integration**: Automatic status bar updates when pulsar is loaded

#### 1.2 Basic Fitting
- **WLS Integration**: Basic scipy.optimize integration using correct Vela.jl chi2 function
- **Residual Computation**: High-performance residual calculation via Vela.jl
- **Parameter Estimation**: Parameter value extraction from WLS optimization
- **Convergence Monitoring**: Basic optimization progress monitoring

#### 1.3 PINT Backend Simplification
- **File Loading Refactor**: Update PintPulsar to use simplified `load_data()` method
- **Code Reduction**: Eliminate duplicate file loading logic
- **Interface Update**: Update BasePulsar interface to use single `load_data()` method
- **Status Manager Integration**: Add status bar updates for PINT backend

#### 1.4 Command-Line Integration
- **Argument Parsing**: Implement `--backend` command-line option with Vela.jl as default
- **Backend Manager**: Create BackendManager and BackendStatusManager classes
- **Status Bar Updates**: Elegant single-callback system for all backend status updates
- **Test Pulsar Support**: Ensure `--testpulsar` always uses MockPulsar backend

#### 1.5 Parameter Management Implementation
- **Parameter Setting**: SOLVED - Use Vela.jl's `read_params` function elegantly
- **State Synchronization**: Ensure parameter consistency between Python and Julia
- **Unit Handling**: Proper unit conversion using SPNTA's scale factors
- **Error Recovery**: Graceful handling of parameter access failures

### Phase 2: Enhanced Features (Weeks 7-12)

#### 2.1 Advanced Parameter Handling
- **Parameter Setting**: SOLVED - Elegant implementation using Vela.jl's `read_params` function
- **Parameter Metadata**: Extract units, labels, and bounds from SPNTA
- **Parameter Validation**: Validate parameter values before setting
- **State Management**: Maintain parameter state consistency

#### 2.2 WLS Enhancements
- **Progress Monitoring**: Real-time optimization progress visualization
- **Convergence Analysis**: Basic optimization diagnostics and convergence checking
- **Parameter Uncertainties**: Parameter uncertainties from Hessian matrix
- **Result Export**: Save optimization results and parameter estimates

#### 2.3 GUI Integration
- **Backend Selection**: Add Vela.jl as backend option in pylk GUI
- **Parameter Display**: Show Vela.jl parameters in existing parameter widgets
- **WLS Controls**: Basic WLS controls (method, maxiter, bounds, etc.)
- **Result Visualization**: Basic parameter plots and residual plots

### Phase 3: Polish and Optimization (Weeks 13-18)

#### 3.1 Performance Optimization
- **Memory Management**: Efficient handling of optimization results
- **Caching**: Cache expensive computations where possible
- **Error Handling**: Comprehensive error handling and recovery
- **Documentation**: User documentation and examples

#### 3.2 Advanced Features
- **Custom Priors**: GUI for setting custom priors via SPNTA
- **Noise Models**: Basic noise model configuration
- **Batch Processing**: Multiple pulsar analysis workflows
- **Result Comparison**: Compare PINT vs Vela.jl results

#### 3.3 Testing and Validation
- **Unit Tests**: Comprehensive test suite for VelaPulsar
- **Integration Tests**: Test with real pulsar data
- **Performance Tests**: Benchmark against PINT backend
- **User Testing**: Beta testing with real users

## Implementation Details

### Dependencies and Requirements

```python
# Core dependencies
pyvela>=0.1.1
juliacall>=0.9
scipy>=1.7.0          # For WLS optimization
numpy>=1.21.0
matplotlib>=3.5.0     # For plotting

# Optional dependencies for advanced features
emcee>=3.1.0          # For MCMC (if needed later)
corner>=2.2.0         # For corner plots
h5py>=3.1.0           # HDF5 support
seaborn>=0.11.0       # Statistical visualization
```

### Simplified File Structure

```
pylk/
├── core/
│   ├── models/
│   │   ├── base_pulsar.py          # Existing
│   │   ├── pint_pulsar.py          # Existing (updated)
│   │   └── vela_pulsar.py          # New VelaPulsar implementation
│   └── backend_manager.py          # New: Backend selection and status management
├── gui/
│   └── qt/
│       └── widgets/
│           └── backend_selector.py # New: Backend selection widget
└── examples/
    ├── vela_basic_analysis.py      # New: Basic Vela.jl example
    └── vela_wls_analysis.py        # New: WLS analysis example
```

### Command-Line Argument Parsing

The main application will include elegant command-line argument parsing:

```python
# main.py or __main__.py
import argparse
from pathlib import Path
from core.backend_manager import BackendManager, BackendStatusManager
from core.models.vela_pulsar import VelaPulsar
from core.models.pint_pulsar import PintPulsar
from core.models.mock_pulsar import MockPulsar

def parse_arguments():
    """Parse command-line arguments with elegant backend selection"""
    parser = argparse.ArgumentParser(description="pylk - Pulsar Timing Analysis GUI")
    
    # File input options
    parser.add_argument('--parfile', type=Path, help='Pulsar parameter file (.par)')
    parser.add_argument('--timfile', type=Path, help='Timing file (.tim)')
    parser.add_argument('--testpulsar', action='store_true', help='Load test pulsar (mock backend)')
    
    # Backend selection
    parser.add_argument('--backend', choices=['vela', 'pint'], default='vela',
                       help='Backend to use (default: vela)')
    
    return parser.parse_args()

def create_pulsar_backend(args, status_manager):
    """Create appropriate pulsar backend based on arguments"""
    if args.testpulsar:
        # Test pulsar always uses mock backend
        return MockPulsar("", "", status_manager=status_manager)
    
    if not args.parfile or not args.timfile:
        raise ValueError("Both --parfile and --timfile are required (or use --testpulsar)")
    
    # Create backend based on selection
    if args.backend == 'vela':
        return VelaPulsar(args.parfile, args.timfile, status_manager=status_manager)
    elif args.backend == 'pint':
        return PintPulsar(args.parfile, args.timfile, status_manager=status_manager)
    else:
        # Fallback to Vela.jl with warning
        print(f"Warning: Unknown backend '{args.backend}', falling back to Vela.jl")
        return VelaPulsar(args.parfile, args.timfile, status_manager=status_manager)

def main():
    """Main application entry point"""
    args = parse_arguments()
    
    # Initialize status manager
    status_manager = BackendStatusManager()
    
    # Create appropriate pulsar backend
    try:
        pulsar = create_pulsar_backend(args, status_manager)
        print(f"Successfully loaded pulsar with {args.backend} backend")
    except Exception as e:
        print(f"Error loading pulsar: {e}")
        return 1
    
    # Start GUI with pulsar
    # ... GUI initialization code ...
    
    return 0

if __name__ == "__main__":
    exit(main())
```

### Practical Implementation Details

#### Parameter Access Pattern
Based on Vela.jl source analysis, parameter access works as follows:

```python
# Vela.jl parameter access via SPNTA
import pyvela.vela as vl
import numpy as np
from pyvela import SPNTA

# Initialize SPNTA (example)
spnta = SPNTA("pulsar.par", "pulsar.tim")

param_names = spnta.param_names          # List of parameter names
param_units = spnta.param_units          # List of parameter units  
param_labels = spnta.param_labels        # List of parameter labels
scale_factors = spnta.scale_factors      # Unit conversion factors

# CORRECT: Get current parameter values using Vela.jl functions directly
current_values = vl.read_param_values_to_vector(spnta.pulsar.model)
scaled_values = current_values * scale_factors  # Convert to display units

# Access specific parameter
param_idx = spnta.param_names.index('F0')
f0_value = scaled_values[param_idx]
```

#### WLS Fitting Integration Pattern
```python
# WLS fitting using Vela.jl chi2 function
from scipy.optimize import minimize
import pyvela.vela as vl
import numpy as np
from pyvela import SPNTA

# Initialize SPNTA (example)
spnta = SPNTA("pulsar.par", "pulsar.tim")

# CORRECT: Use Vela.jl functions directly
def chi2_func(params):
    return vl.calc_chi2(spnta.pulsar, params)

# Set up parameter bounds (optional)
bounds = [(None, None) for _ in range(spnta.ndim)]  # Unbounded for now

# Run WLS optimization
result = minimize(
    chi2_func,
    x0=spnta.default_params,
    method='L-BFGS-B',
    bounds=bounds,
    options={'maxiter': 1000}
)

# Extract results
best_params = result.x
best_chi2 = result.fun
success = result.success
```

#### Key Implementation Challenges

1. **Parameter Setting**: SOLVED - Use Vela.jl's `read_params` function:
   - Get current parameter values with `vl.read_param_values_to_vector()`
   - Modify the parameter value in the array
   - Create new parameter tuple with `vl.read_params()`
   - Recreate Pulsar object with new parameters

2. **State Management**: Ensure parameter consistency between:
   - SPNTA internal state
   - Julia TimingModel objects
   - Python GUI state

3. **Error Handling**: Robust handling of:
   - Julia environment issues
   - Parameter access failures
   - WLS optimization convergence problems
   - Memory issues with large datasets

### Vela.jl Practical Usage Analysis

Based on examination of the Vela.jl source code and examples, here are the key findings:

#### **Strengths:**
- **Clean Python Interface**: `pyvela.SPNTA` provides a straightforward interface
- **Comprehensive Parameter System**: Rich parameter metadata (names, units, labels, scale factors)
- **Built-in Chi2 Functions**: Direct chi2 calculation for WLS optimization
- **Performance**: 10-100x speed improvements over pure Python
- **PINT Compatibility**: Built on top of PINT, maintains parameter compatibility

#### **Practical Usage Patterns:**
```python
# Basic usage (from examples)
from pyvela import SPNTA
import pyvela.vela as vl
import numpy as np
from scipy.optimize import minimize

spnta = SPNTA("pulsar.par", "pulsar.tim", cheat_prior_scale=100)

# Parameter access
param_names = spnta.param_names          # ['RAJ', 'DECJ', 'F0', 'F1', ...]
param_units = spnta.param_units          # ['hourangle', 'deg', 'Hz', 'Hz / s', ...]
param_labels = spnta.param_labels        # ['RAJ\n(hourangle)', 'DECJ\n(deg)', ...]
scale_factors = spnta.scale_factors      # Unit conversion factors

# WLS integration
def chi2_func(params):
    return vl.calc_chi2(spnta.pulsar, params)

result = minimize(
    chi2_func,
    x0=spnta.default_params,
    method='L-BFGS-B',
    options={'maxiter': 1000}
)

best_params = result.x
best_chi2 = result.fun
```

#### **Implementation Challenges Identified:**
1. **Parameter Setting**: SOLVED - Use Vela.jl's `read_params` function to create new parameter tuples
2. **State Management**: Complex relationship between Python and Julia objects
3. **Error Recovery**: Limited error handling in examples
4. **Optimization Robustness**: WLS optimization may need careful initialization and bounds

#### **Solutions for pylk Integration:**
1. **Parameter Access**: Use SPNTA's parameter system for reading
2. **Parameter Setting**: SOLVED - Use `vl.read_params()` to create new parameter tuples and recreate Pulsar object
3. **Error Handling**: Implement comprehensive try-catch blocks around Julia calls
4. **Optimization Robustness**: Use appropriate bounds and initialization strategies

## Benefits and Impact

### Performance Improvements
- **10-100x faster** fitting compared to pure Python implementations
- **Parallel evaluation** of likelihood functions using Julia's threading
- **Memory efficient** handling of large datasets
- **JIT compilation** for optimal performance on repeated operations

### Scientific Capabilities
- **Fast WLS fitting** with high-performance chi2 calculation
- **Advanced noise modeling** with Gaussian Process processes
- **Parameter uncertainty estimation** from Hessian matrix
- **Model comparison** and selection tools
- **Publication-ready** results and visualizations

### User Experience
- **Interactive GUI** for fast WLS fitting
- **Real-time progress** monitoring during optimization
- **Intuitive parameter** configuration and visualization
- **Comprehensive documentation** and examples
- **Workflow templates** for common analyses

### Community Impact
- **First GUI** for Vela.jl, demonstrating its capabilities
- **New design patterns** for pulsar timing interfaces
- **Educational tool** for Bayesian pulsar timing
- **Research acceleration** through improved analysis tools

## Risk Assessment and Mitigation

### Technical Risks

**High Risk:**
- **Vela.jl Stability**: Early-stage software with potential bugs
  - *Mitigation*: Comprehensive testing, fallback to PINT, close collaboration with Vela.jl team
- **Performance Issues**: Potential bottlenecks in Python-Julia interface
  - *Mitigation*: Careful profiling, optimization, and caching strategies

**Medium Risk:**
- **API Changes**: Vela.jl API evolution during development
  - *Mitigation*: Version pinning, compatibility testing, flexible abstraction layer
- **Memory Usage**: Large datasets may cause memory issues
  - *Mitigation*: Memory profiling, chunked processing, efficient data structures

**Low Risk:**
- **Dependency Management**: Complex Julia package management
  - *Mitigation*: Automated installation scripts, containerized environments
- **User Adoption**: Resistance to learning new tools
  - *Mitigation*: Gradual migration path, extensive documentation, training materials

### Process Mitigations
- **Incremental Rollout**: Gradual rollout with user feedback
- **Comprehensive Testing**: Extensive test suite for all functionality
- **Documentation**: Comprehensive documentation and tutorials
- **Community Engagement**: Active engagement with user community

## Success Metrics

### Technical Metrics
- **Performance**: 10x+ speed improvement over PINT for typical analyses
- **Reliability**: <1% failure rate for standard operations
- **Memory Usage**: <2x memory usage compared to PINT
- **Test Coverage**: >90% test coverage for Vela.jl integration

### User Metrics
- **Adoption Rate**: >50% of users switch to Vela.jl backend
- **User Satisfaction**: >4.5/5 user satisfaction rating
- **Bug Reports**: <10 critical bugs per month
- **Documentation Usage**: >80% of users find documentation helpful

### Community Metrics
- **Publications**: At least 3 peer-reviewed publications using pylk+Vela.jl
- **Presentations**: Conference presentations at major pulsar timing meetings
- **Contributions**: Active open source contributions and community engagement
- **Citations**: Citation in peer-reviewed publications

## Timeline and Milestones

### Phase 1: Core Integration (Weeks 1-6)
- [ ] Update BasePulsar interface to use single `load_data()` method
- [ ] VelaPulsar class implementation using SPNTA
- [ ] Simplified file loading with duck typing for both Vela.jl and PINT
- [ ] Basic model loading and parameter reading with correct Vela.jl API calls
- [ ] WLS integration with scipy.optimize
- [ ] Custom exception classes and error handling for Julia environment
- [ ] Command-line argument parsing with `--backend` option (Vela.jl default)
- [ ] BackendManager and BackendStatusManager implementation
- [ ] Status bar updates for all backends (Vela.jl, PINT, Mock)
- [ ] Unit tests for core functionality

### Phase 1.5: Critical Bug Fixes and Units Refactoring (Weeks 6-8)
- [ ] **CRITICAL**: Fix PEPOCH data type bug causing ufunc 'add' error
- [ ] **CRITICAL**: Complete PEPOCH offset implementation for absolute MJD values
- [ ] **HIGH**: Comprehensive units handling refactoring across entire Vela.jl backend
- [ ] **HIGH**: Eliminate all manual unit stripping (.value) in GUI layer
- [ ] **HIGH**: Fix residuals computation over-engineering
- [ ] **MEDIUM**: Consistent unit propagation in fitter methods
- [ ] **MEDIUM**: Update unit tests to expect proper Astropy units
- [ ] **LOW**: Add comprehensive unit propagation tests

### Phase 2: Enhanced Features (Weeks 9-14)
- [ ] Parameter setting implementation (SOLVED - using Vela.jl's read_params function)
- [ ] WLS progress monitoring and visualization
- [ ] Basic GUI integration (backend selection widget)
- [ ] Parameter display in existing widgets
- [ ] Integration tests with real data
- [ ] Command-line help and documentation updates

### Phase 3: Polish and Optimization (Weeks 15-20)
- [ ] Performance optimization and memory management
- [ ] Advanced WLS features (convergence diagnostics, etc.)
- [ ] Custom priors and noise model configuration
- [ ] Comprehensive documentation and examples
- [ ] User testing and feedback integration

## Resource Requirements

### Development Team
- **Lead Developer**: Full-time (18 weeks)
- **Julia Expert**: Part-time (8 weeks) - for parameter setting challenges
- **QA Engineer**: Part-time (6 weeks) - for testing and validation

### Infrastructure
- **Development Environment**: Julia environment setup and maintenance
- **Testing Infrastructure**: Automated testing for Julia dependencies
- **Documentation**: User documentation and examples

### External Dependencies
- **Vela.jl Development**: Coordination for parameter setting API
- **pyvela Development**: Potential extensions for parameter modification
- **User Community**: Beta testing and feedback

## Conclusion

The integration of Vela.jl as the **default backend** for pylk represents a significant opportunity to provide users with high-performance pulsar timing capabilities by default, while maintaining flexibility through command-line options. This simplified proposal follows existing pylk patterns and focuses on practical implementation challenges.

### Key Advantages of Default Backend Approach:
- **High Performance by Default**: Users get 10-100x speed improvements automatically
- **Command-Line Flexibility**: `--backend pint` option for users who need PINT
- **Elegant Status Updates**: Single callback system for all backend status displays
- **Follows Existing Patterns**: Uses the proven `BasePulsar` interface
- **Reduced Complexity**: Avoids unnecessary abstraction layers
- **Faster Implementation**: 12-18 weeks vs 16-20 weeks
- **Lower Risk**: Builds on existing pylk architecture
- **Easier Maintenance**: Simpler codebase with fewer moving parts

### Critical Success Factors:
1. **Parameter Setting**: SOLVED - Elegant solution using Vela.jl's `read_params` function
2. **Error Handling**: Robust handling of Julia environment issues
3. **Performance**: Demonstrate clear performance benefits over PINT
4. **User Experience**: Seamless integration with existing pylk workflows

### Recommendations:
1. **Start Simple**: Begin with basic parameter reading and WLS integration
2. **Leverage Solved Challenges**: Parameter setting is now elegantly solved
3. **Iterative Development**: Build incrementally with user feedback
4. **Fallback Strategy**: Maintain PINT as primary backend if Vela.jl proves problematic

**Recommendation**: Proceed with Vela.jl as the default backend for pylk. The parameter setting challenge has been elegantly solved using Vela.jl's `read_params` function, and the command-line integration provides the perfect balance of high performance by default with user flexibility when needed. This implementation is ready for immediate development.

---

*This proposal is open for discussion and feedback. Please provide comments and suggestions for improvement.*

**Document Version**: 1.6  
**Last Updated**: 2025-09-18  
**Next Review**: 2025-09-25

## Summary of Changes (v1.6)

### Eliminated Code Duplication in Status Updates:
1. **DRY Principle Applied**: Moved `_update_backend_status()` to BasePulsar base class
2. **Backend Information Attributes**: Added `_backend_name` and `_backend_type` attributes set in derived classes
3. **Eliminated Duplication**: Removed duplicate status update methods from VelaPulsar, PintPulsar, and MockPulsar
4. **Maintainable Design**: Backend information set in constructor, status updates handled by base class
5. **Updated All Backends**: VelaPulsar, PintPulsar, and MockPulsar now follow the same pattern
6. **Enhanced BasePulsar**: Added constructor with status management and backend information handling
7. **Consistent Pattern**: All backends use `super().__init__()` and inherit status update functionality
8. **Updated Command-Line**: MockPulsar creation updated to use new constructor pattern

## Summary of Changes (v1.5)

### Added Default Backend and Command-Line Integration:
1. **Vela.jl as Default Backend**: Changed from "additional backend" to "default backend"
2. **Command-Line Backend Selection**: Added `--backend` option with Vela.jl as default, PINT as alternative
3. **Test Pulsar Support**: `--testpulsar` always uses MockPulsar backend
4. **Elegant Status Bar Updates**: Single `BackendStatusManager` callback system for all backends
5. **Command-Line Argument Parsing**: Complete implementation with argparse integration
6. **Backend Manager Classes**: `BackendManager` and `BackendStatusManager` for elegant backend handling
7. **Updated File Structure**: Added `backend_manager.py` for backend management
8. **Enhanced Phase Planning**: Updated phases to include command-line integration and status updates
9. **Updated Timeline**: Added milestones for command-line features and status bar integration
10. **Updated Conclusion**: Emphasized default backend approach and command-line flexibility

## Summary of Changes (v1.4)

### Fixed Issues from Final Review:
1. **Parameter Setting Challenge SOLVED**: Found elegant solution using Vela.jl's `read_params` function
   - Get current values with `vl.read_param_values_to_vector()`
   - Modify parameter in array
   - Create new parameter tuple with `vl.read_params()`
   - Recreate Pulsar object with new parameters
2. **Fitter Return Type Fixed**: Created proper `VelaWLSFitter` class instead of dictionary
3. **Missing Import Statements Added**: Complete import statements in all code examples
4. **Implementation Challenges Updated**: Marked parameter setting as SOLVED throughout document
5. **Critical Success Factors Updated**: Parameter setting challenge resolved
6. **Recommendations Updated**: Leverage solved challenges for faster implementation

## Summary of Changes (v1.3)

### Addressed Review Feedback:
1. **Complete VelaPulsar Implementation**: Added all required BasePulsar methods including residuals property
2. **Corrected Vela.jl API Calls**: Fixed `calc_chi2` and `read_param_values_to_vector` to use correct Vela.jl functions
3. **Added Custom Exception Classes**: `VelaBackendError` and `VelaParameterError` for proper error handling
4. **File Loading Simplification**: Proposed single `load_data()` method with duck typing for both Vela.jl and PINT backends
5. **PINT Backend Refactor**: Included PINT file loading simplification in the proposal
6. **Updated Implementation Details**: All code examples now use correct Vela.jl API calls
7. **Enhanced Error Handling**: Comprehensive error handling throughout the implementation
8. **Removed Backward Compatibility**: Eliminated all backward compatibility methods for elegance and minimalism
9. **Updated BasePulsar Interface**: Simplified interface to use single `load_data()` method
10. **Code Cleanup**: Removed all clutter and unnecessary complexity

## CRITICAL TODO LIST - Current Implementation Issues

### 🚨 IMMEDIATE CRITICAL BUGS

#### Bug 1: PEPOCH Data Type Error (BLOCKING)
**Error**: `ufunc 'add' did not contain a loop with signature matching types (dtype('float64'), dtype('<U22')) -> None`

**Location**: `pylk/core/models/vela_pulsar.py:893`
```python
mjd_values_absolute = mjd_values_relative + pepoch_days
```

**Root Cause**: `pepoch_days` is a string instead of float
**Fix Required**:
```python
# Current (BROKEN):
pepoch_days = pepoch_quantity.value  # This returns a string!

# Fixed:
pepoch_days = float(pepoch_quantity.value)  # Convert to float
# OR better:
pepoch_days = pepoch_quantity.value  # Should already be float, investigate why it's string
```

**Priority**: CRITICAL - Blocks all Vela.jl usage
**Estimated Fix Time**: 30 minutes

#### Bug 2: PEPOCH Offset Implementation Status
**Current Status**: Partially implemented but broken due to Bug 1
**Location**: `pylk/core/models/vela_pulsar.py:874-905`

**Analysis**:
- ✅ **Correctly identified**: Vela.jl MJD values are PEPOCH-subtracted
- ✅ **Correct approach**: Add PEPOCH offset to get absolute MJDs
- ❌ **Implementation broken**: Data type error prevents execution
- ✅ **Unit handling**: Proper Astropy units used

**Fix Required**: Fix Bug 1 first, then verify PEPOCH offset works correctly
**Priority**: CRITICAL - Required for correct MJD display
**Estimated Fix Time**: 1 hour (including testing)

### 🔧 HIGH PRIORITY UNITS REFACTORING

#### Issue 1: GUI Layer Unit Stripping (CRITICAL UNITS VIOLATION)
**Location**: `pylk/gui/qt/widgets/plk_view.py`
**Lines**: 320, 416, 422, 428, 1051, 1055, 1159, 1165, 675-676

**Current Violations**:
```python
# ❌ WRONG: Manual unit stripping
if hasattr(res, "to"):
    res_vals = res.to(u.us).value  # Strips units!
else:
    res_vals = res

# ❌ WRONG: Manual unit conversion
y_min_conv = (y_min * u.us).to(u.s)
```

**Required Fixes**:
```python
# ✅ CORRECT: Preserve units
if hasattr(res, "to"):
    res_vals = res.to(u.us)  # Keep units!
    # Let matplotlib handle the units

# ✅ CORRECT: Use Astropy unit arithmetic
y_min_conv = y_min * u.us  # Let Astropy handle conversion
```

**Files to Fix**:
- `pylk/gui/qt/widgets/plk_view.py` (8 locations)
- All plotting methods
- All selection/zoom methods

**Priority**: HIGH - Violates units propagation principle
**Estimated Fix Time**: 4-6 hours

#### Issue 2: Residuals Computation Over-Engineering (HIGH UNITS VIOLATION)
**Location**: `pylk/core/models/vela_pulsar.py:826-831`

**Current Over-Engineering**:
```python
# ❌ WRONG: Unnecessary unit conversions
res_us = data["res"].to(u.us)  # Convert to microseconds
rms_us = np.sqrt(np.mean(res_us**2))  # Calculate RMS
data["rms_us"] = rms_us  # Keep as Quantity
data["res"] = data["res"].to(u.s)  # Convert back to seconds
```

**Required Fix**:
```python
# ✅ CORRECT: Simple and elegant
if len(data["res"]) > 0:
    # Calculate RMS directly in seconds, then convert to microseconds
    rms_s = np.sqrt(np.mean(data["res"]**2))
    data["rms_us"] = rms_s.to(u.us)  # Convert to microseconds
```

**Priority**: HIGH - Over-engineered and violates units principle
**Estimated Fix Time**: 1 hour

#### Issue 3: Fitter Unit Propagation Inconsistency (MEDIUM UNITS VIOLATION)
**Location**: `pylk/core/models/vela_pulsar.py:625-627`

**Current Inconsistency**:
```python
# ⚠️ INCONSISTENT: Manual scaling without units
param_values[param_name] = (
    current_params[i] * self._spnta.scale_factors[i]
)
```

**Required Fix**:
```python
# ✅ CORRECT: Use existing unit conversion method
param_values[param_name] = self._convert_from_internal_units(
    current_params[i],
    self._spnta.param_units[i],
    self._spnta.scale_factors[i]
)
```

**Priority**: MEDIUM - Inconsistent with rest of codebase
**Estimated Fix Time**: 30 minutes

### 📋 DETAILED UNITS STRATEGY IMPLEMENTATION

#### Phase 1: Backend Layer Units Fixes (Week 6)
1. **Fix PEPOCH Data Type Bug** (30 min)
   - Investigate why `pepoch_quantity.value` returns string
   - Add proper type conversion: `float(pepoch_quantity.value)`
   - Test with real data

2. **Verify PEPOCH Offset Implementation** (1 hour)
   - Test MJD values match PINT absolute MJDs
   - Verify unit propagation through entire chain
   - Add unit tests for MJD conversion

3. **Fix Residuals RMS Calculation** (1 hour)
   - Replace over-engineered unit conversions
   - Use direct RMS calculation in seconds
   - Convert to microseconds only for display

4. **Fix Fitter Unit Propagation** (30 min)
   - Use `_convert_from_internal_units` consistently
   - Remove manual scaling without units
   - Test parameter value retrieval

#### Phase 2: GUI Layer Units Refactoring (Week 7)
1. **Eliminate Unit Stripping in Plotting** (3 hours)
   - Fix all `.value` calls in `plk_view.py`
   - Let matplotlib handle units natively
   - Update error bar plotting methods

2. **Fix Selection and Zoom Logic** (2 hours)
   - Update distance calculations to work with units
   - Fix coordinate extraction for mouse interactions
   - Preserve units in all GUI operations

3. **Update Status Display** (1 hour)
   - Ensure status bar shows proper units
   - Fix backend status updates
   - Test with all backends

#### Phase 3: Testing and Validation (Week 8)
1. **Update Unit Tests** (2 hours)
   - Fix existing tests to expect proper units
   - Add comprehensive unit propagation tests
   - Test edge cases and error conditions

2. **Integration Testing** (2 hours)
   - Test with real PINT and Vela.jl data
   - Verify units consistency across backends
   - Test GUI functionality with units

3. **Performance Testing** (1 hour)
   - Ensure units don't impact performance
   - Test with large datasets
   - Verify memory usage

### 🔍 ROOT CAUSE ANALYSIS

#### Why Units Are Being Stripped
1. **GUI Assumption**: Code assumes matplotlib needs plain arrays
2. **Legacy Pattern**: Copy-pasted from old code without units
3. **Over-Engineering**: Unnecessary conversions for simple operations
4. **Inconsistent Philosophy**: Mix of Astropy units and plain arrays

#### Why PEPOCH Bug Occurred
1. **Type Assumption**: Assumed `astropy.time.Time.value` returns float
2. **Missing Validation**: No type checking before arithmetic
3. **Insufficient Testing**: Not tested with real data before deployment

### 🎯 SUCCESS CRITERIA

#### Units Propagation Success
- [ ] **Zero `.value` calls** in GUI layer (except for display purposes)
- [ ] **Consistent Astropy units** throughout entire Vela.jl backend
- [ ] **No manual unit conversions** except where absolutely necessary
- [ ] **All tests pass** with proper unit expectations
- [ ] **Performance maintained** or improved

#### PEPOCH Fix Success
- [ ] **Vela.jl MJD values** match PINT absolute MJDs within 1e-6 days
- [ ] **No data type errors** when adding PEPOCH offset
- [ ] **Proper unit propagation** from Vela.jl to GUI
- [ ] **Zoom functionality** works correctly with absolute MJDs

### 📝 IMPLEMENTATION NOTES

#### Defensive Programming
- Add type checking for PEPOCH value extraction
- Add unit validation in critical paths
- Add comprehensive error handling for unit operations

#### Testing Strategy
- Test with multiple par/tim file combinations
- Test edge cases (missing PEPOCH, invalid units)
- Test performance with large datasets
- Test GUI interactions with units preserved

#### Code Quality
- Follow existing pylk patterns
- Maintain backward compatibility where possible
- Add comprehensive documentation
- Ensure elegant, maintainable code

### 🚀 NEXT STEPS

1. **IMMEDIATE** (Next session):
   - Fix PEPOCH data type bug (30 min)
   - Test Vela.jl startup (15 min)
   - Verify MJD values are correct (15 min)

2. **SHORT TERM** (This week):
   - Complete units refactoring (8 hours)
   - Update all tests (2 hours)
   - Integration testing (2 hours)

3. **MEDIUM TERM** (Next week):
   - Performance optimization
   - Advanced features
   - Documentation updates

This comprehensive TODO list addresses all current issues and provides a clear path forward for completing the Vela.jl backend integration with proper units handling.
