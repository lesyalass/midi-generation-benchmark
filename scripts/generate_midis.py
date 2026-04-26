from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
from typing import Any, Protocol

import yaml


class ModelBackend(Protocol):
    """Minimal interface expected from a MIDI generation backend."""

    def generate(
        self,
        input_filename: str,
        input_instrument: str,
        output_instruments: list[dict[str, Any]],
        genre: str,
        temperature: float,
        top_k: int,
        top_p: float,
        varspeed: int,
        repeat: float,
    ) -> bytes:
        """Return generated MIDI file bytes."""
        ...


class NotImplementedBackend:
    """Placeholder backend for the public repository."""

    def generate(self, *args: Any, **kwargs: Any) -> bytes:
        raise NotImplementedError(
            "This repository does not include a model backend. "
            "Implement ModelBackend.generate(...) for your own MIDI generation model."
        )


def read_yaml(path: str | Path) -> Any:
    with Path(path).open("r", encoding="utf-8") as file:
        return yaml.safe_load(file)


def read_json(path: str | Path) -> Any:
    with Path(path).open("r", encoding="utf-8") as file:
        return json.load(file)


def generate_folder_save(params: dict[str, Any], folder_output: str | Path) -> Path:
    input_filename = params["input_filename"]
    genre = params["genre"]
    top_p = params["top_p"]
    input_filename_short = Path(input_filename).stem
    folder_save = Path(folder_output) / input_filename_short / genre / str(top_p)
    return Path(str(folder_save).replace(" ", "_"))


def generate_midi(
    params: dict[str, Any],
    backend: ModelBackend,
    temperature: float,
    top_k: int,
    varspeed: int,
    repeat: float,
) -> bytes:
    return backend.generate(
        input_filename=params["input_filename"],
        input_instrument=params["input_instrument"],
        output_instruments=params["output_instruments"],
        genre=params["genre"],
        temperature=temperature,
        top_k=top_k,
        top_p=params["top_p"],
        varspeed=varspeed,
        repeat=repeat,
    )


def run_generation(
    benchmark_table_path: str | Path,
    folder_output: str | Path,
    backend: ModelBackend,
    temperature: float,
    top_k: int,
    varspeed: int,
    repeat: float,
) -> None:
    benchmark_table = read_json(benchmark_table_path)

    for params in benchmark_table:
        folder_save = generate_folder_save(params, folder_output)
        sample_index = params["i_int_pol"]
        filename_midi = folder_save / f"{sample_index}.mid"
        filename_metadata = folder_save / f"metadata-{sample_index}.json"

        if filename_midi.is_file():
            print(f"Skipping existing file: {filename_midi}")
            continue

        print(f"Generating: {filename_midi}")
        midi_bytes = generate_midi(
            params=params,
            backend=backend,
            temperature=temperature,
            top_k=top_k,
            varspeed=varspeed,
            repeat=repeat,
        )

        os.makedirs(folder_save, exist_ok=True)
        filename_midi.write_bytes(midi_bytes)
        with filename_metadata.open("w", encoding="utf-8") as file:
            json.dump(params, file, indent=2, ensure_ascii=False)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate MIDI files from a benchmark table.")
    parser.add_argument("--benchmark-table", required=True)
    parser.add_argument("--folder-output", required=True)
    parser.add_argument("--temperature", type=float, default=0.975)
    parser.add_argument("--top-k", type=int, default=0)
    parser.add_argument("--varspeed", type=int, default=2)
    parser.add_argument("--repeat", type=float, default=0.5)
    args = parser.parse_args()

    backend = NotImplementedBackend()
    run_generation(
        benchmark_table_path=args.benchmark_table,
        folder_output=args.folder_output,
        backend=backend,
        temperature=args.temperature,
        top_k=args.top_k,
        varspeed=args.varspeed,
        repeat=args.repeat,
    )


if __name__ == "__main__":
    main()
