from __future__ import annotations

import argparse
import json
import random
from itertools import product
from pathlib import Path
from typing import Any

import yaml

DEFAULT_TOP_P_VALUES = [0.88, 0.95]
DEFAULT_NUM_INTENSITY_POLYPHONY_SAMPLES = 5
DEFAULT_RANDOM_SEED = 0

MONOPHONIC_INSTRUMENTS = {"Flute", "Electric Bass (finger)"}
DRUM_INSTRUMENTS = {"Drums"}


def read_yaml(path: str | Path) -> Any:
    with Path(path).open("r", encoding="utf-8") as file:
        return yaml.safe_load(file)


def get_number_of_output_instruments(genre: str) -> int:
    """Return the max number of output instruments for a genre."""
    if genre in {"punk", "classical"}:
        return 4
    return 5


def generate_intensity_polyphony(instrument: str) -> tuple[int, int]:
    """Generate intensity/polyphony settings for one output instrument."""
    values = [0, 1, 2, 3, 4]

    if instrument in DRUM_INSTRUMENTS:
        return -1, -1

    if instrument in MONOPHONIC_INSTRUMENTS:
        return random.choice(values), 0

    return random.choice(values), random.choice(values)


def process_input(
    input_item: dict[str, str],
    genre_instr_output: dict[str, dict[str, Any]],
    top_p_values: list[float],
    num_intensity_polyphony_samples: int,
) -> list[dict[str, Any]]:
    input_instrument = input_item["instrument"]
    input_filename = input_item["filename"]

    result = []
    for genre, top_p, sample_index in product(
        genre_instr_output,
        top_p_values,
        range(num_intensity_polyphony_samples),
    ):
        output_dict = genre_instr_output[genre]
        output_instruments = list(output_dict.keys())
        output_instruments = output_instruments[: get_number_of_output_instruments(genre)]

        params: dict[str, Any] = {
            "input_filename": input_filename,
            "genre": genre,
            "i_int_pol": sample_index,
            "input_instrument": input_instrument,
            "top_p": top_p,
            "output_instruments": [],
        }

        for output_instrument in output_instruments:
            if output_instrument == input_instrument:
                continue

            intensity, polyphony = generate_intensity_polyphony(output_instrument)
            params["output_instruments"].append(
                {
                    "instrument": output_instrument,
                    "intensity": intensity,
                    "polyphony": polyphony,
                }
            )

        result.append(params)

    return result


def build_benchmark_table(
    genre_instr_output_path: str | Path,
    inputs_path: str | Path,
    top_p_values: list[float],
    num_intensity_polyphony_samples: int,
    random_seed: int,
) -> list[dict[str, Any]]:
    random.seed(random_seed)

    genre_instr_output = read_yaml(genre_instr_output_path)
    config_inputs = read_yaml(inputs_path)

    result = []
    for input_item in config_inputs:
        result.extend(
            process_input(
                input_item,
                genre_instr_output,
                top_p_values,
                num_intensity_polyphony_samples,
            )
        )

    return result


def parse_top_p_values(raw_values: str) -> list[float]:
    return [float(value.strip()) for value in raw_values.split(",") if value.strip()]


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate a MIDI benchmark table.")
    parser.add_argument("--genre-instr-output", required=True)
    parser.add_argument("--inputs", required=True)
    parser.add_argument("--result", required=True)
    parser.add_argument("--top-p-values", default=",".join(map(str, DEFAULT_TOP_P_VALUES)))
    parser.add_argument("--num-samples", type=int, default=DEFAULT_NUM_INTENSITY_POLYPHONY_SAMPLES)
    parser.add_argument("--random-seed", type=int, default=DEFAULT_RANDOM_SEED)
    args = parser.parse_args()

    result = build_benchmark_table(
        genre_instr_output_path=args.genre_instr_output,
        inputs_path=args.inputs,
        top_p_values=parse_top_p_values(args.top_p_values),
        num_intensity_polyphony_samples=args.num_samples,
        random_seed=args.random_seed,
    )

    result_path = Path(args.result)
    result_path.parent.mkdir(parents=True, exist_ok=True)
    with result_path.open("w", encoding="utf-8") as file:
        json.dump(result, file, indent=2, ensure_ascii=False)

    print(f"Table length: {len(result)}")
    print(f"Saved to: {result_path}")


if __name__ == "__main__":
    main()
