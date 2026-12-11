"""
EV Battery Monitoring and SOC Estimator
Educational CSV-based demonstration using coulomb counting.
"""

import argparse
import csv
from datetime import datetime
from pathlib import Path

try:
    import matplotlib.pyplot as plt
except ImportError:
    plt = None


def load_measurements(csv_path):
    """Load and validate battery measurements from a CSV file."""
    rows = []
    with open(csv_path, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        required = {"timestamp", "voltage_v", "current_a", "temperature_c"}
        if not reader.fieldnames or not required.issubset(reader.fieldnames):
            raise ValueError(
                "CSV must contain: timestamp, voltage_v, current_a, temperature_c"
            )

        for line_number, row in enumerate(reader, start=2):
            try:
                timestamp = datetime.fromisoformat(row["timestamp"].strip())
                voltage = float(row["voltage_v"])
                current = float(row["current_a"])
                temperature = float(row["temperature_c"])
            except (ValueError, AttributeError) as exc:
                raise ValueError(f"Invalid value on CSV line {line_number}: {exc}") from exc

            if voltage <= 0:
                raise ValueError(f"Voltage must be positive (line {line_number}).")

            rows.append({
                "timestamp": timestamp,
                "voltage_v": voltage,
                "current_a": current,
                "temperature_c": temperature,
            })

    if not rows:
        raise ValueError("The CSV file contains no measurement rows.")

    rows.sort(key=lambda item: item["timestamp"])
    return rows


def estimate_soc(rows, capacity_ah, initial_soc):
    """Estimate SOC by coulomb counting. Positive current means discharge."""
    if capacity_ah <= 0:
        raise ValueError("Battery capacity must be greater than zero.")

    soc = max(0.0, min(100.0, initial_soc))
    results = []
    previous_time = rows[0]["timestamp"]

    for index, measurement in enumerate(rows):
        if index > 0:
            elapsed_hours = (
                measurement["timestamp"] - previous_time
            ).total_seconds() / 3600.0

            if elapsed_hours < 0:
                raise ValueError("Timestamps must be in chronological order.")

            charge_used_ah = measurement["current_a"] * elapsed_hours
            soc -= (charge_used_ah / capacity_ah) * 100.0
            soc = max(0.0, min(100.0, soc))

        previous_time = measurement["timestamp"]

        alerts = []
        # Example demonstration thresholds only; choose limits for the actual chemistry.
        if measurement["voltage_v"] < 10.5:
            alerts.append("LOW_VOLTAGE")
        elif measurement["voltage_v"] > 14.8:
            alerts.append("HIGH_VOLTAGE")
        if measurement["temperature_c"] > 45:
            alerts.append("HIGH_TEMPERATURE")

        results.append({
            **measurement,
            "soc_percent": round(soc, 2),
            "status": "NORMAL" if not alerts else "|".join(alerts),
        })

    return results


def save_results(results, output_path):
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fields = [
        "timestamp", "voltage_v", "current_a", "temperature_c",
        "soc_percent", "status"
    ]
    with open(output_path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        for row in results:
            output = dict(row)
            output["timestamp"] = row["timestamp"].isoformat(sep=" ")
            writer.writerow({key: output[key] for key in fields})


def save_plot(results, output_path):
    if plt is None:
        print("Matplotlib is not installed; skipping SOC graph.")
        return

    output_path.parent.mkdir(parents=True, exist_ok=True)
    times = [row["timestamp"] for row in results]
    soc_values = [row["soc_percent"] for row in results]

    plt.figure(figsize=(10, 5))
    plt.plot(times, soc_values, marker="o", label="Estimated SOC")
    plt.xlabel("Time")
    plt.ylabel("State of Charge (%)")
    plt.title("EV Battery State-of-Charge Estimate")
    plt.ylim(0, 100)
    plt.grid(True)
    plt.legend()
    plt.xticks(rotation=25)
    plt.tight_layout()
    plt.savefig(output_path, dpi=150)
    plt.close()


def main():
    parser = argparse.ArgumentParser(
        description="Estimate EV battery SOC from CSV measurements."
    )
    parser.add_argument(
        "--input", default="data/sample_battery_data.csv",
        help="Input CSV path (default: data/sample_battery_data.csv)"
    )
    parser.add_argument(
        "--capacity", type=float, default=40.0,
        help="Battery capacity in Ah (default: 40)"
    )
    parser.add_argument(
        "--initial-soc", type=float, default=100.0,
        help="Starting SOC percentage (default: 100)"
    )
    parser.add_argument(
        "--output-dir", default="outputs",
        help="Folder for generated results (default: outputs)"
    )
    args = parser.parse_args()

    input_path = Path(args.input)
    output_dir = Path(args.output_dir)

    try:
        measurements = load_measurements(input_path)
        results = estimate_soc(measurements, args.capacity, args.initial_soc)
        csv_output = output_dir / "soc_results.csv"
        plot_output = output_dir / "soc_plot.png"

        save_results(results, csv_output)
        save_plot(results, plot_output)

        print("\nEV BATTERY MONITORING SUMMARY")
        print("-----------------------------")
        print(f"Measurements processed : {len(results)}")
        print(f"Initial SOC            : {args.initial_soc:.1f}%")
        print(f"Final estimated SOC    : {results[-1]['soc_percent']:.2f}%")
        print(f"CSV report             : {csv_output}")
        if plt is not None:
            print(f"SOC graph              : {plot_output}")

        alerts = [row for row in results if row["status"] != "NORMAL"]
        print(f"Rows with alerts       : {len(alerts)}")
        for row in alerts:
            print(
                f"  {row['timestamp']} - {row['status']} "
                f"(V={row['voltage_v']:.2f} V, "
                f"T={row['temperature_c']:.1f} °C)"
            )

    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
