# MIDI Generation Benchmark Tools

Small Python utilities for preparing benchmark configurations for MIDI generation experiments.

This public repository intentionally does **not** include any private model backend, trained model files, datasets, or company-specific code.

## What is included

- `scripts/generate_benchmark_table.py` — builds a JSON benchmark table from YAML configs.
- `scripts/generate_midis.py` — public backend-agnostic template for running generation from a benchmark table.
- `configs/` — small example config files.

## What is not included

- model checkpoints;
- private backend code;
- private datasets;
- generated MIDI outputs.

## Installation

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

On Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Generate a benchmark table

```bash
python scripts/generate_benchmark_table.py \
  --genre-instr-output configs/example_genre_instr_output.yaml \
  --inputs configs/example_inputs.yaml \
  --result results/benchmark_table.json
```

## Generate MIDI files

The public version of `generate_midis.py` contains a placeholder backend. To use it with an actual model, implement the `ModelBackend.generate(...)` interface with your own generation code.

```bash
python scripts/generate_midis.py \
  --benchmark-table results/benchmark_table.json \
  --folder-output outputs
```

## Notes

This project was cleaned for public release. The original private backend integration was removed.
