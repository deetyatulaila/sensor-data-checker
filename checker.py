import pandas as pd


def load_readings(path):
    """Read a CSV of sensor readings and return it as a DataFrame."""
    data = pd.read_csv(path, parse_dates=["time"])
    return data


def find_missing(values):
    """Return True for each reading that is missing."""
    return values.isna()


if __name__ == "__main__":
    readings = load_readings("simulated_readings.csv")
    missing = find_missing(readings["pm25"])
    print(readings[missing])