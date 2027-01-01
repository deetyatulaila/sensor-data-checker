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


def load_readings(path):
    """Read a CSV of sensor readings and return it as a DataFrame."""
    data = pd.read_csv(path, parse_dates=["time"])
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


if __name__ == "__main__":
    readings = load_readings("simulated_readings.csv")
    problems = find_problems(readings)
    print(problems)

    clean = remove_flagged(readings, problems)
    smoothed = smooth(clean["pm25"], SMOOTH_WINDOW)
    comparison = pd.DataFrame({"raw": readings["pm25"], "smoothed": smoothed})
    print(comparison.round(2))