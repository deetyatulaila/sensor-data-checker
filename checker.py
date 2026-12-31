import pandas as pd


def load_readings(path):
    """Read a CSV of sensor readings and return it as a DataFrame."""
    data = pd.read_csv(path, parse_dates=["time"])
    return data


if __name__ == "__main__":
    readings = load_readings("simulated_readings.csv")
    print(readings)
    print(readings.dtypes)