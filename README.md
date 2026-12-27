# tensor-forge

[![CI](https://github.com/Senku-exe/tensor-forge/actions/workflows/ci.yml/badge.svg)](https://github.com/Senku-exe/tensor-forge/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-38bdf8?style=flat-square)](LICENSE)
[![Zero Dependency](https://img.shields.io/badge/Dependencies-Zero-34d399?style=flat-square)](pyproject.toml)

Symbolic 7D SI dimensional analysis, physics equation homogeneity checker, and unit converter with zero dependencies.

Part of the [**Senku.exe**](https://github.com/Senku-exe) open-source scientific & agentic software engineering lab.

## Features

- Exact 7D SI base-dimension exponent algebra `[M, L, T, I, Θ, N, J]` covering derived units (`N`, `J`, `W`, `Pa`, `Hz`, `C`, `V`, `Ω`, `T`, `eV`, `kWh`, etc.).
- Parses compound unit expressions with `*`, `/`, `^`, and parentheses safely without `eval`.
- Checks dimensional compatibility and computes exact numeric conversion factors.
- Formats any reduced expression back to canonical SI base units.

## Quick Start

```bash
git clone https://github.com/Senku-exe/tensor-forge.git
cd tensor-forge
PYTHONPATH=src python -m tensor_forge --help
```

### Example

```bash
PYTHONPATH=src python -m tensor_forge check "kg*m/s^2" "N"
```

## Run Tests

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

## License

MIT License — see [LICENSE](LICENSE).
