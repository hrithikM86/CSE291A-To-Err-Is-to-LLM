"""Select another UCSD model for the existing single-task pilot."""
import argparse
import sys
from pathlib import Path

import run_ucsd_pilot as pilot

MODELS = {
    "glm": {
        "id": "api-glm-5.3-flash",
        "label": "GLM live",
        "input_rate": 0.15,
        "output_rate": 0.50,
    },
    "muse": {
        "id": "api-muse-glimmer-30b",
        "label": "Muse live",
        "input_rate": 0.20,
        "output_rate": 0.40,
    },
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", choices=MODELS, required=True)
    parser.add_argument("--task", type=int, default=14)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    selected = MODELS[args.model]
    output = (
        args.output
        if args.output is not None
        else pilot.ROOT / (
            f"runs/ucsd-{args.model}-pilot-task-{args.task:03d}"
        )
    )

    # The original pilot reads these globals when configuring the provider,
    # validating requests, calculating costs and writing metadata.
    pilot.MODEL = selected["id"]
    pilot.INPUT_RATE = selected["input_rate"]
    pilot.OUTPUT_RATE = selected["output_rate"]

    # Replace the original pilot's fixed display label. The underlying
    # experiment, evaluation and historical Qwen rows remain unchanged.
    original_comparison_row = pilot.comparison_row

    def comparison_row(provider, phase, output_name, evaluation):
        if provider == "DeepSeek live":
            provider = selected["label"]
        return original_comparison_row(
            provider, phase, output_name, evaluation
        )

    pilot.comparison_row = comparison_row

    # Include this model-selection entry point in the saved pilot provenance.
    original_write = pilot.write
    selector_hash = pilot.baseline.sha(Path(__file__).resolve())

    def write(path, value):
        if (
            Path(path).name == "pilot.json"
            and isinstance(value, dict)
            and value.get("schema_version") == "ucsd-hosted-pilot/v1"
        ):
            value = {
                **value,
                "model_selector": {
                    "file": Path(__file__).name,
                    "sha256": selector_hash,
                    "selected_model": selected["id"],
                },
            }
        return original_write(path, value)

    pilot.write = write

    print("Selected model:", selected["id"], flush=True)
    print(
        "Estimated USD per million tokens: "
        f"input={selected['input_rate']}, "
        f"output={selected['output_rate']}",
        flush=True,
    )
    print("Planned generation requests: 9", flush=True)

    original_argv = sys.argv
    sys.argv = [
        str(Path(pilot.__file__).resolve()),
        "--task", str(args.task),
        "--output", str(output),
    ]
    try:
        pilot.main()
    finally:
        sys.argv = original_argv
        pilot.comparison_row = original_comparison_row
        pilot.write = original_write


if __name__ == "__main__":
    main()