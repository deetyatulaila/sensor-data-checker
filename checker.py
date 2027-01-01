import pandas as pd

# Lowest and highest believable value for each sensor
LIMITS = {
    "pm25": (0, 500),
    "co2": (0, 5000),
    "temperature": (-40, 60),
}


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


if __name__ == "__main__":
    readings = load_readings("simulated_readings.csv")
    for sensor in LIMITS:
        low, high = LIMITS[sensor]
        bad = find_out_of_range(readings[sensor], low, high)
        print(sensor, "out of range:", bad.sum())
        if bad.any():
            print(readings[bad])