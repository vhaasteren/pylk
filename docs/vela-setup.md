# Vela.jl Development Setup

This document describes how to set up the development environment for Vela.jl integration with pylk.

## Prerequisites

- Docker and Docker Compose
- VS Code with Dev Containers extension
- Git

## Quick Start

1. **Clone the repository** (if not already done):
   ```bash
   git clone <repository-url>
   cd pylk
   ```

2. **Open in Dev Container**:
   - Open VS Code
   - Open the pylk directory
   - Press `Ctrl+Shift+P` and select "Dev Containers: Reopen in Container"
   - Wait for the container to build and start

3. **Verify Installation**:
   ```bash
   # Check Julia installation
   julia --version
   
   # Check Python packages
   python -c "import pyvela; print('pyvela version:', pyvela.__version__)"
   
   # Check Vela.jl
   julia -e "using Vela; println(\"Vela.jl loaded successfully\")"
   ```

## Manual Installation

If you prefer to install manually or troubleshoot issues:

### 1. Install Julia
```bash
# Download and install Julia 1.10.0
wget -qO- https://julialang-s3.julialang.org/bin/linux/x64/1.10/julia-1.10.0-linux-x86_64.tar.gz | tar -xz -C /opt/
sudo ln -s /opt/julia-1.10.0/bin/julia /usr/local/bin/julia
```

### 2. Install Julia Packages
```bash
julia -e "
using Pkg
Pkg.add([
    \"Vela\",
    \"Distributions\",
    \"DoubleFloats\",
    \"GeometricUnits\",
    \"JLSO\",
    \"LinearAlgebra\",
    \"LocalRegistry\",
    \"PkgVersion\",
    \"Unrolled\"
])
"
```

### 3. Install Python Packages
```bash
# Activate virtual environment
source .venv/bin/activate

# Install pyvela and dependencies
pip install pyvela juliacall emcee corner h5py nestle dynesty ptemcee
```

### 4. Install Vela.jl from Local Directory
```bash
# Install Vela.jl from local project directory
julia -e "using Pkg; Pkg.develop(path=\"Vela.jl\")"

# Install pyvela from local directory
cd Vela.jl
pip install -e .
cd ..
```

## Development Workflow

### Working with Vela.jl

1. **Make changes to Vela.jl**:
   - Edit files in `Vela.jl/src/`
   - The changes will be automatically available in Julia

2. **Test changes**:
   ```bash
   julia -e "using Vela; # test your changes"
   ```

3. **Update pyvela** (if needed):
   ```bash
   cd Vela.jl
   pip install -e .
   cd ..
   ```

### Working with pylk

1. **Run pylk**:
   ```bash
   source .venv/bin/activate
   python -m pylk
   ```

2. **Test Vela.jl integration**:
   ```python
   from pylk.core.models.vela_pulsar import VelaPulsar
   # Test your Vela.jl backend
   ```

## Troubleshooting

### Common Issues

1. **Julia not found**:
   - Check if Julia is installed: `julia --version`
   - Verify PATH includes Julia: `which julia`

2. **Vela.jl package not found**:
   - Check if Vela.jl is installed: `julia -e "using Vela"`
   - Reinstall from local directory: `julia -e "using Pkg; Pkg.develop(path=\"Vela.jl\")"`

3. **pyvela import error**:
   - Check if pyvela is installed: `python -c "import pyvela"`
   - Reinstall pyvela: `pip install -e Vela.jl/`

4. **MCMC sampling issues**:
   - Check emcee installation: `python -c "import emcee"`
   - Verify Julia-Python interface: `python -c "import juliacall"`

### Debug Commands

```bash
# Check Julia environment
julia -e "using Pkg; Pkg.status()"

# Check Python environment
pip list | grep -E "(pyvela|juliacall|emcee)"

# Test Vela.jl functionality
julia -e "
using Vela
println(\"Vela.jl version: \", Vela.pkg_version())
"

# Test pyvela functionality
python -c "
import pyvela
print('pyvela version:', pyvela.__version__)
"
```

## File Structure

```
pylk/
├── Vela.jl/                    # Local Vela.jl installation
│   ├── src/                    # Julia source code
│   ├── pyvela/                 # Python interface
│   └── Project.toml           # Julia project file
├── tools/
│   ├── install-julia.sh       # Julia installation script
│   └── install-vela-local.sh  # Local Vela.jl installation
├── .devcontainer/
│   ├── Dockerfile             # Container with Julia support
│   └── devcontainer.json      # Dev container configuration
└── docs/
    └── vela-setup.md          # This file
```

## Next Steps

1. **Implement VelaPulsar class** in `pylk/core/models/`
2. **Create VelaFitter wrapper** in `pylk/core/fitters/`
3. **Add prior management** in `pylk/core/priors/`
4. **Update GUI components** to support Vela.jl features
5. **Add comprehensive tests** for Vela.jl integration

## Resources

- [Vela.jl Documentation](https://abhisrkckl.github.io/Vela.jl/dev)
- [Julia Documentation](https://docs.julialang.org/)
- [pyvela GitHub](https://github.com/abhisrkckl/Vela.jl)
- [JuliaCall Documentation](https://github.com/JuliaPy/PythonCall.jl)

