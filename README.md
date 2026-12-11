# EV Battery Monitoring and State-of-Charge (SOC) Estimator

A beginner-friendly Python mini-project for Electrical and Electronics Engineering students.
It reads battery voltage, current, and temperature measurements from a CSV file, estimates
State of Charge (SOC) using coulomb counting, flags unusual readings, and creates a report.

> **Important:** This is an educational simulation, not a certified Battery Management System (BMS).
> Real battery SOC estimation needs cell-level measurements, calibration, chemistry-specific models,
> temperature compensation, and independent protection hardware.

## Features
- Reads timestamped battery measurements from CSV.
- Estimates SOC using coulomb counting.
- Flags low/high voltage and high-temperature readings.
- Exports processed data to `outputs/soc_results.csv`.
- Creates an SOC graph at `outputs/soc_plot.png` (requires Matplotlib).

## Project structure
```text
EV_Battery_Monitor/
├── data/
│   └── sample_battery_data.csv
├── outputs/
├── src/
│   └── battery_monitor.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Requirements
- Python 3.9 or newer
- Matplotlib (optional, only for the graph)

## Run the project
1. Install Python.
2. Open this folder in VS Code.
3. Open Terminal and optionally install Matplotlib:
   ```bash
   python -m pip install -r requirements.txt
   ```
4. Run:
   ```bash
   python src/battery_monitor.py
   ```
5. Check the generated files in the `outputs` folder.

To use your own measurements:
```bash
python src/battery_monitor.py --input data/your_data.csv --capacity  Ah
```
Replace `Ah` with your battery capacity, for example `--capacity 40`.

## CSV format
The input CSV must contain these columns:
- `timestamp`: date and time, such as `2026-01-01 10:00:00`
- `voltage_v`: pack voltage in volts
- `current_a`: current in amperes; **positive = discharging**, negative = charging
- `temperature_c`: battery temperature in °C

The sample data is simulated.

## How SOC estimation works
Coulomb counting tracks the charge removed from or added to the battery:

`SOC_new = SOC_old - (Current × elapsed_time_in_hours / Capacity_Ah) × 100`

With this project's sign convention, positive current reduces SOC and negative current increases SOC.
The estimate is clamped between 0% and 100%.

## Safety and limitations
- The voltage and temperature alert limits in the code are example values, not universal limits.
- Do not connect this software directly to a real battery or use it to control charging.
- Use a properly designed BMS and manufacturer-approved limits for real hardware.

## Suggested future improvements
- Add live sensor readings using an Arduino or ESP32.
- Add cell-wise voltage monitoring.
- Add chemistry-specific SOC calibration and State of Health estimation.
- Build a web dashboard for live plots.
