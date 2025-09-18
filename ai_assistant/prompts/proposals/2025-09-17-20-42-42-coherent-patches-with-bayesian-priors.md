# Draft Feature Proposal: Coherent Patches with Bayesian Priors

---

**Title**: Coherent Patches with Bayesian Priors for Robust Pulsar Timing Analysis  
**Date**: 2025-09-17  
**Proposal Type**: Major Feature Implementation  
**Priority**: High  
**Estimated Effort**: 12-16 weeks  
**Complexity**: High  
**Development Approach**: Collaborative (Human-AI team) with Manual Coding Input  

---

## Executive Summary

Transform Pylk into a next-generation pulsar timing analysis platform by implementing coherent patch merging with Bayesian priors. This system will use standard PAR files for prior storage (ensuring full compatibility), leverage the `psrqpy` package for ATNF catalog integration, and employ coordinate transformations to handle bounded parameters with Gaussian priors. The result will be a robust, physically-motivated analysis tool that eliminates arbitrary JUMP parameters and prevents parameter explosion.

**Key Innovation**: Standard PAR files as prior containers, enabling seamless integration with existing pulsar timing workflows while adding modern Bayesian capabilities through coordinate transformations.

---

## ⚠️ **IMPORTANT NOTE: PINT-Level Prior Implementation**

**This proposal should ideally be implemented once Bayesian priors are properly implemented at the PINT level.** 

While PINT currently has a `BayesianTiming` class that provides basic Bayesian functionality, a comprehensive prior system with coordinate transformations, prior PAR file support, and ATNF catalog integration would be most effectively implemented as core PINT features rather than Pylk-specific extensions.

**Recommended Implementation Strategy:**
1. **Phase 1**: Implement coherent patch merging and TOA masking in Pylk (can be done immediately)
2. **Phase 2**: Contribute prior system improvements to PINT core
3. **Phase 3**: Integrate enhanced PINT prior system into Pylk

This approach ensures:
- **Community Benefit**: Prior improvements benefit all PINT users, not just Pylk
- **Maintenance**: Core PINT team maintains prior system
- **Compatibility**: Standard prior PAR files work across all PINT-based tools
- **Long-term Sustainability**: Prior system evolves with PINT development

**Alternative**: If PINT-level implementation is not feasible, this proposal can be implemented as Pylk-specific extensions, but the long-term goal should be upstreaming the prior system to PINT.

---

## Problem Statement

### Current Limitations
1. **Arbitrary JUMP Parameters**: Manual placement of JUMP parameters lacks physical motivation
2. **Parameter Explosion**: Traditional fitting can produce unphysical parameter values
3. **Data Loss**: TOA deletion permanently removes potentially useful data
4. **No Prior Knowledge**: Fitting ignores published parameter constraints from ATNF catalog
5. **Bounded Parameter Issues**: Fixed limits (e.g., parallax ≥ 0) cause fitting problems

### Scientific Impact
- **Reproducibility**: Inconsistent analysis approaches across research groups
- **Physical Validity**: Solutions can violate physical constraints
- **Data Utilization**: Poor TOAs mask useful information
- **Literature Integration**: Disconnect from published ATNF catalog results

---

## Proposed Solution

### 1. Prior PAR File System

#### A. Standard PAR File Format for Priors
```par
# PSR J1234+5678_priors.par
# Standard PAR file containing Bayesian prior information
# All parameters use standard PAR file format (no PRIOR_ prefix)
# Additional metadata in comments

# Basic timing parameters with uncertainties as priors
F0 123.4567890123456789 0.0000000000000001
F1 -1.2345678901234567e-15 1.0e-16

# Astrometric parameters
RAJ 12.3456789 0.001
DECJ 56.7890123 0.001
PMRA -14.7 0.8
PMDEC 2.1 0.3
PLX 0.123 0.01

# Binary parameters
PB 1.2345678901234567 0.0000000000000001
E 0.1234567890123456 0.01
T0 50000.0 0.1
OM 90.0 5.0
A1 1.2345678901234567 0.0000000000000001

# Additional metadata (in comments)
# PRIOR_SOURCE: ATNF_CATALOG
# PRIOR_DATE: 2025-09-17
# PRIOR_VERSION: 1.59
# COORDINATE_TRANSFORM: LOGIT  # For bounded parameters
```

#### B. Prior File Management
```python
class PriorParManager:
    """Manages prior information using standard PAR files"""
    
    def __init__(self):
        self._prior_par_path = None
        self._prior_model = None  # PINT TimingModel with priors
        self._coordinate_transforms = {}
    
    def load_prior_par(self, prior_par_path: str) -> None:
        """Load priors from standard PAR file"""
        # Parse standard PAR file
        # Extract parameter values and uncertainties
        # Create coordinate transformations for bounded parameters
        # Store as PINT TimingModel for compatibility
        pass
    
    def save_prior_par(self, output_path: str) -> None:
        """Save priors to standard PAR file"""
        # Generate standard PAR file with prior information
        # Include metadata in comments
        # Ensure full compatibility with existing tools
        pass
    
    def create_coordinate_transforms(self) -> Dict[str, Transform]:
        """Create coordinate transformations for bounded parameters"""
        transforms = {}
        
        # Logit transformation for parameters bounded [0, 1]
        transforms['SINI'] = LogitTransform(min_val=0.0, max_val=1.0)
        transforms['E'] = LogitTransform(min_val=0.0, max_val=1.0)
        
        # Log transformation for positive parameters
        transforms['PLX'] = LogTransform(min_val=0.0)
        transforms['F0'] = LogTransform(min_val=0.0)
        
        # Arctan transformation for unbounded parameters
        transforms['RAJ'] = ArctanTransform()
        transforms['DECJ'] = ArctanTransform()
        
        return transforms
```

### 2. ATNF Catalog Integration with psrqpy

#### A. ATNF Prior Fetcher
```python
import psrqpy

class ATNFPriorFetcher:
    """Fetch and convert ATNF catalog data to prior PAR files using psrqpy"""
    
    def __init__(self):
        self.query = None
        self.catalog_version = None
    
    def fetch_pulsar_priors(self, psr_name: str) -> str:
        """Generate prior PAR file from ATNF catalog data"""
        # Query ATNF for specific pulsar
        query = psrqpy.QueryATNF(psrs=[psr_name])
        
        if len(query) == 0:
            raise ValueError(f"Pulsar {psr_name} not found in ATNF catalog")
        
        # Extract parameter values and uncertainties
        pulsar_data = query.table[0]
        
        # Generate prior PAR file content
        prior_content = self._generate_prior_par_content(pulsar_data)
        
        return prior_content
    
    def _generate_prior_par_content(self, pulsar_data) -> str:
        """Generate standard PAR file content from ATNF data"""
        lines = []
        
        # Add header with metadata
        lines.append(f"# PSR {pulsar_data['JNAME']}_priors.par")
        lines.append("# Prior information from ATNF Pulsar Catalogue")
        lines.append(f"# ATNF Version: {self.query.get_version}")
        lines.append(f"# Generated: {datetime.now().strftime('%Y-%m-%d')}")
        lines.append("")
        
        # Add parameters with uncertainties
        param_mapping = {
            'F0': 'F0',
            'F1': 'F1', 
            'RAJ': 'RAJ',
            'DECJ': 'DECJ',
            'PMRA': 'PMRA',
            'PMDEC': 'PMDEC',
            'PLX': 'PLX',
            'PB': 'PB',
            'E': 'E',
            'T0': 'T0',
            'OM': 'OM',
            'A1': 'A1',
            'SINI': 'SINI',
        }
        
        for param, atnf_param in param_mapping.items():
            if atnf_param in pulsar_data.colnames:
                value = pulsar_data[atnf_param]
                error = pulsar_data.get(f'{atnf_param}_ERR', None)
                
                if not np.isnan(value) and value is not None:
                    if error is not None and not np.isnan(error):
                        lines.append(f"{param} {value} {error}")
                    else:
                        # Use default uncertainty based on parameter type
                        default_error = self._get_default_uncertainty(param)
                        lines.append(f"{param} {value} {default_error}")
        
        return '\n'.join(lines)
    
    def _get_default_uncertainty(self, param: str) -> float:
        """Get default uncertainty for parameter if not available in ATNF"""
        defaults = {
            'F0': 1e-6,
            'F1': 1e-16,
            'RAJ': 0.001,
            'DECJ': 0.001,
            'PMRA': 1.0,
            'PMDEC': 1.0,
            'PLX': 0.01,
            'PB': 1e-6,
            'E': 0.01,
            'T0': 0.1,
            'OM': 5.0,
            'A1': 1e-6,
            'SINI': 0.1,
        }
        return defaults.get(param, 0.1)
```

### 3. Coordinate Transformations for Bounded Parameters

#### A. Transformation Framework
```python
class CoordinateTransform:
    """Base class for coordinate transformations"""
    
    def __init__(self, min_val: float = None, max_val: float = None):
        self.min_val = min_val
        self.max_val = max_val
    
    def forward(self, x: float) -> float:
        """Transform from physical space to Gaussian space"""
        raise NotImplementedError
    
    def backward(self, y: float) -> float:
        """Transform from Gaussian space to physical space"""
        raise NotImplementedError
    
    def jacobian(self, x: float) -> float:
        """Jacobian of the transformation"""
        raise NotImplementedError

class LogitTransform(CoordinateTransform):
    """Logit transformation for parameters bounded [0, 1]"""
    
    def forward(self, x: float) -> float:
        """x in [0, 1] -> y in (-∞, ∞)"""
        if x <= 0 or x >= 1:
            raise ValueError(f"x must be in (0, 1), got {x}")
        return np.log(x / (1 - x))
    
    def backward(self, y: float) -> float:
        """y in (-∞, ∞) -> x in (0, 1)"""
        return 1 / (1 + np.exp(-y))
    
    def jacobian(self, x: float) -> float:
        """Jacobian: dx/dy = x(1-x)"""
        return x * (1 - x)

class LogTransform(CoordinateTransform):
    """Log transformation for positive parameters"""
    
    def forward(self, x: float) -> float:
        """x in (0, ∞) -> y in (-∞, ∞)"""
        if x <= 0:
            raise ValueError(f"x must be positive, got {x}")
        return np.log(x)
    
    def backward(self, y: float) -> float:
        """y in (-∞, ∞) -> x in (0, ∞)"""
        return np.exp(y)
    
    def jacobian(self, x: float) -> float:
        """Jacobian: dx/dy = x"""
        return x

class ArctanTransform(CoordinateTransform):
    """Arctan transformation for unbounded parameters"""
    
    def forward(self, x: float) -> float:
        """x in (-∞, ∞) -> y in (-∞, ∞)"""
        return np.arctan(x)
    
    def backward(self, y: float) -> float:
        """y in (-∞, ∞) -> x in (-∞, ∞)"""
        return np.tan(y)
    
    def jacobian(self, x: float) -> float:
        """Jacobian: dx/dy = 1 + x²"""
        return 1 + x**2
```

### 4. Coherent Patch System

#### A. TOA Management with Patches
```python
class CoherentPatchManager:
    """Manages TOA masking and coherent patch merging"""
    
    def __init__(self, toas: TOAs):
        self._toas = toas
        self._masked_indices = set()
        self._patches = []
        self._jump_parameters = {}
        self._quality_scores = {}
    
    def mask_toa(self, index: int, reason: str = "user_masked") -> None:
        """Mask a TOA instead of deleting it"""
        self._masked_indices.add(index)
        self._recompute_patches()
        self._update_jump_parameters()
    
    def _recompute_patches(self) -> None:
        """Recompute coherent patches after masking changes"""
        # Algorithm:
        # 1. Group consecutive TOAs into initial patches
        # 2. Check for gaps, frequency jumps, observatory changes
        # 3. Merge patches where no JUMP needed
        # 4. Update jump parameters between remaining patches
        pass
    
    def merge_coherent_patches(self) -> List[CoherentPatch]:
        """Iteratively merge patches until fully coherent"""
        patches = self._create_initial_patches()
        
        while True:
            mergeable_pairs = self._find_mergeable_patches(patches)
            if not mergeable_pairs:
                break
                
            patches = self._merge_patches(patches, mergeable_pairs)
            self._update_jump_parameters()
        
        return patches
    
    def get_fitting_toas(self) -> TOAs:
        """Get TOAs for fitting (excluding masked ones)"""
        mask = np.ones(len(self._toas), dtype=bool)
        mask[list(self._masked_indices)] = False
        return self._toas[mask]
```

### 5. Fitting Backbone with Priors and Patches

#### A. Bayesian Fitting Integration
```python
class BayesianFittingBackbone:
    """Core fitting system integrating priors and coherent patches"""
    
    def __init__(self, model: PulsarModel, prior_manager: PriorParManager, 
                 patch_manager: CoherentPatchManager):
        self.model = model
        self.prior_manager = prior_manager
        self.patch_manager = patch_manager
        self._coordinate_transforms = prior_manager.create_coordinate_transforms()
    
    def fit_with_priors_and_patches(self, selected_parameters: List[str], 
                                   fitting_options: Dict[str, Any]) -> Dict[str, Any]:
        """Perform Bayesian fitting with priors and coherent patches"""
        
        # Get fitting TOAs (excluding masked ones)
        fitting_toas = self.patch_manager.get_fitting_toas()
        
        # Apply coordinate transformations to bounded parameters
        transformed_params = self._apply_coordinate_transforms(selected_parameters)
        
        # Create Bayesian fitter with transformed parameters
        bayesian_fitter = self._create_bayesian_fitter(
            fitting_toas, transformed_params, fitting_options
        )
        
        # Perform Bayesian fit
        results = bayesian_fitter.fit()
        
        # Transform results back to physical space
        physical_results = self._transform_results_back(results)
        
        # Update model with fitted parameters
        self._update_model_parameters(physical_results)
        
        return physical_results
    
    def _apply_coordinate_transforms(self, parameters: List[str]) -> List[str]:
        """Apply coordinate transformations to bounded parameters"""
        transformed = []
        for param in parameters:
            if param in self._coordinate_transforms:
                # Transform parameter to Gaussian space
                transform = self._coordinate_transforms[param]
                # Implementation details for transformation
                transformed.append(f"{param}_transformed")
            else:
                transformed.append(param)
        return transformed
    
    def _create_bayesian_fitter(self, toas: TOAs, parameters: List[str], 
                               options: Dict[str, Any]) -> Any:
        """Create Bayesian fitter with transformed parameters"""
        # Create PINT BayesianTiming fitter
        # Set up priors from prior_manager
        # Configure coordinate transformations
        # Return configured fitter
        pass
```

### 6. GUI Integration

#### A. Prior PAR File Editor
```python
class PriorParEditorWidget(QWidget):
    """Editor for prior PAR files using standard PAR file format"""
    
    def __init__(self, prior_manager: PriorParManager):
        super().__init__()
        self._prior_manager = prior_manager
        self._setup_ui()
    
    def _setup_ui(self):
        # Standard PAR file editor interface
        # Parameter values and uncertainties
        # Coordinate transformation indicators
        # ATNF integration buttons
        # Real-time validation
        pass

class ATNFIntegrationWidget(QWidget):
    """ATNF catalog integration interface using psrqpy"""
    
    def __init__(self, prior_manager: PriorParManager):
        super().__init__()
        self._prior_manager = prior_manager
        self._atnf_fetcher = ATNFPriorFetcher()
        self._setup_ui()
    
    def _setup_ui(self):
        # Pulsar name input
        # ATNF query interface
        # Prior preview and editing
        # Import/export functionality
        pass

class CoherentPatchWidget(QWidget):
    """Interface for TOA masking and patch management"""
    
    def __init__(self, patch_manager: CoherentPatchManager):
        super().__init__()
        self._patch_manager = patch_manager
        self._setup_ui()
    
    def _setup_ui(self):
        # TOA list with masking controls
        # Patch visualization
        # Quality score display
        # Merge/unmerge controls
        pass
```

### 7. Implementation Roadmap

#### Phase 1: Core Infrastructure (4-5 weeks)
- [ ] Implement `PriorParManager` with standard PAR file support
- [ ] Design coordinate transformation framework
- [ ] Create `ATNFPriorFetcher` using psrqpy
- [ ] Implement basic prior loading/saving
- [ ] Unit tests for prior system

#### Phase 2: Coordinate Transformations (2-3 weeks)
- [ ] Implement `LogitTransform`, `LogTransform`, `ArctanTransform`
- [ ] Create transformation application framework
- [ ] Add Jacobian calculations for proper Bayesian fitting
- [ ] Test transformations with bounded parameters
- [ ] Integration tests with PINT

#### Phase 3: Coherent Patch System (3-4 weeks)
- [ ] Implement `CoherentPatchManager` and `CoherentPatch` classes
- [ ] Develop patch merging algorithm
- [ ] Create quality scoring system for TOAs
- [ ] Replace TOA deletion with masking
- [ ] Unit tests for patch management

#### Phase 4: Fitting Backbone (4-5 weeks)
- [ ] Implement `BayesianFittingBackbone`
- [ ] Integrate coordinate transformations with PINT fitting
- [ ] Create coherent patch-aware fitting
- [ ] Add proper error handling and validation
- [ ] Integration tests with real data

#### Phase 5: GUI Integration (3-4 weeks)
- [ ] Create `PriorParEditorWidget` with standard PAR interface
- [ ] Build `ATNFIntegrationWidget` using psrqpy
- [ ] Implement `CoherentPatchWidget` for patch management
- [ ] Add visualization for patches and transformations
- [ ] End-to-end testing

#### Phase 6: Testing and Documentation (2-3 weeks)
- [ ] Comprehensive testing with real pulsar data
- [ ] Performance optimization
- [ ] User documentation and tutorials
- [ ] Migration tools for existing projects
- [ ] Community feedback integration

### 8. Success Metrics

#### Technical Metrics
- [ ] All bounded parameters use appropriate coordinate transformations
- [ ] Prior PAR files are fully compatible with existing PINT tools
- [ ] ATNF integration provides priors for 90%+ of catalog pulsars
- [ ] Coherent patch merging reduces arbitrary JUMP parameters by 80%
- [ ] Bayesian fits produce physically reasonable parameters

#### User Experience Metrics
- [ ] Prior PAR files are editable with standard PAR file tools
- [ ] ATNF integration reduces prior setup time by 90%
- [ ] TOA masking workflow is intuitive and preserves data
- [ ] Patch visualization clearly shows data coherence
- [ ] Coordinate transformations are transparent to users

#### Scientific Impact Metrics
- [ ] Solutions are robust to poor TOAs through masking
- [ ] Bounded parameters never violate physical constraints
- [ ] Analysis results are reproducible across users
- [ ] Integration with ATNF catalog is seamless
- [ ] Community adoption of prior PAR file approach

---

This comprehensive proposal addresses all your requirements while maintaining full compatibility with existing pulsar timing tools. The use of standard PAR files for priors, psrqpy for ATNF integration, and coordinate transformations for bounded parameters creates a robust, physically-motivated analysis platform.
