import matplotlib.pyplot as plt
import pandas as pd

# Lowest and highest believable value for each sensor
LIMITS = {
    "pm25": (0, 500),
    "co2": (0, 5000),
    "temperature": (-40, 60),
}

# How far a reading may sit from its neighbours before it counts as a spike
MAX_JUMP = {
    "pm25": 30,
    "co2": 200,
    "temperature": 5,
}

# How many identical readings in a row count as a stuck sensor
STUCK_COUNT = 5

# How many readings to average together when smoothing
SMOOTH_WINDOW = 3

# Chart label for each sensor, and marker shape for each kind of problem
LABELS = {
    "pm25": "PM2.5 (µg/m³)",
    "co2": "CO2 (ppm)",
    "temperature": "Temperature (°C)",
}
MARKERS = {"missing": "s", "out of range": "v", "spike": "^", "stuck": "X"}


def load_readings(path):
    """Read a CSV of sensor readings and return it as a DataFrame."""
    data = pd.read_csv(path, parse_dates=["time"])
    if data.empty:
        raise ValueError("The file has no readings in it")
    return data


def find_missing(values):
    """Return True for each reading that is missing."""
    return values.isna()


def find_out_of_range(values, low, high):
    """Return True for each reading below low or above high."""
    return (values < low) | (values > high)


def find_spikes(values, max_jump):
    """Return True for each reading far from the median of its neighbours."""
    typical = values.rolling(5, center=True, min_periods=3).median()
    return (values - typical).abs() > max_jump


def find_stuck(values, count):
    """Return True for each reading in a run of count or more equal values."""
    changed = values != values.shift()
    run_number = changed.cumsum()
    run_length = values.groupby(run_number).transform("size")
    return run_length >= count


def find_problems(data):
    """Run all four checks on every sensor and return a table of problems."""
    rows = []
    for sensor in LIMITS:
        values = data[sensor]
        low, high = LIMITS[sensor]
        out_of_range = find_out_of_range(values, low, high)
        believable = values.where(~out_of_range)
        checks = {
            "missing": find_missing(values),
            "out of range": out_of_range,
            "spike": find_spikes(believable, MAX_JUMP[sensor]),
            "stuck": find_stuck(values, STUCK_COUNT),
        }
        for problem, flagged in checks.items():
            for row in data.index[flagged]:
                rows.append([data["time"][row], sensor, values[row], problem])
    return pd.DataFrame(rows, columns=["time", "sensor", "value", "problem"])


def remove_flagged(data, problems):
    """Return a copy of the data with every flagged reading blanked out."""
    clean = data.copy()
    for sensor in LIMITS:
        bad_times = problems.loc[problems["sensor"] == sensor, "time"]
        is_bad = data["time"].isin(bad_times)
        clean[sensor] = data[sensor].where(~is_bad)
    return clean


def smooth(values, window):
    """Return the moving average of a column of readings."""
    return values.rolling(window, center=True, min_periods=1).mean()


def save_chart(data, problems, path):
    """Save a chart of each sensor with its flagged readings marked."""
    clean = remove_flagged(data, problems)
    fig, axes = plt.subplots(len(LIMITS), 1, figsize=(9, 9), sharex=True)
    for ax, sensor in zip(axes, LIMITS):
        smoothed = smooth(clean[sensor], SMOOTH_WINDOW)
        ax.plot(data["time"], clean[sensor], "o", color="silver", label="good reading")
        ax.plot(data["time"], smoothed, color="tab:blue", label="moving average")
        for problem, marker in MARKERS.items():
            matches = (problems["sensor"] == sensor) & (problems["problem"] == problem)
            flagged = data["time"].isin(problems.loc[matches, "time"])
            if flagged.any():
                heights = data[sensor].fillna(smoothed)
                ax.plot(data["time"][flagged], heights[flagged], marker,
                        color="tab:red", markersize=8, label=problem)
        ax.set_ylabel(LABELS[sensor])
        ax.grid(alpha=0.3)
        ax.legend(loc="center left", bbox_to_anchor=(1, 0.5))
    axes[0].set_title("Simulated air-quality readings with problems marked")
    axes[-1].set_xlabel("Day and time")
    fig.autofmt_xdate()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)


def save_report(data, problems, path):
    """Save a short text summary of the problems found."""
    lines = ["Sensor data report (simulated data)", ""]
    lines.append(f"Rows checked: {len(data)}")
    lines.append(f"Readings flagged: {len(problems)}")
    for problem in MARKERS:
        count = (problems["problem"] == problem).sum()
        lines.append(f"  {problem}: {count}")
    lines.append("")
    lines.append(problems.to_string(index=False))
    with open(path, "w") as file:
        file.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    readings = load_readings("simulated_readings.csv")
    problems = find_problems(readings)
    save_chart(readings, problems, "chart.png")
    save_report(readings, problems, "report.txt")
    print(f"Found {len(problems)} problems. Saved chart.png and report.txt.")