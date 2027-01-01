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


if __name__ == "__main__":
    readings = load_readings("simulated_readings.csv")
    for sensor in LIMITS:
        values = readings[sensor]
        low, high = LIMITS[sensor]
        out_of_range = find_out_of_range(values, low, high)
        believable = values.where(~out_of_range)
        spikes = find_spikes(believable, MAX_JUMP[sensor])
        print(sensor, "spikes:", spikes.sum())
        if spikes.any():
            print(readings[spikes])