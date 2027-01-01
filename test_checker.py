import pandas as pd
import pytest

import checker


def test_normal_data_has_no_problems():
    data = pd.DataFrame({
        "time": pd.date_range("2026-01-15 09:00", periods=6, freq="10min"),
        "pm25": [8.2, 8.9, 8.5, 9.4, 9.1, 10.2],
        "co2": [452, 460, 471, 483, 495, 508],
        "temperature": [21.1, 21.2, 21.4, 21.3, 21.5, 21.6],
    })
    assert len(checker.find_problems(data)) == 0


def test_missing_value_is_flagged():
    values = pd.Series([8.2, None, 8.5])
    assert checker.find_missing(values).tolist() == [False, True, False]


def test_values_exactly_on_the_limits_are_allowed():
    values = pd.Series([0, 500])
    assert checker.find_out_of_range(values, 0, 500).tolist() == [False, False]


def test_values_just_past_the_limits_are_flagged():
    values = pd.Series([-0.1, 500.1])
    assert checker.find_out_of_range(values, 0, 500).tolist() == [True, True]


def test_only_the_spike_is_flagged():
    values = pd.Series([10, 11, 95, 12, 11])
    expected = [False, False, True, False, False]
    assert checker.find_spikes(values, 30).tolist() == expected


def test_stuck_needs_five_equal_readings():
    four_equal = pd.Series([22.3, 22.3, 22.3, 22.3, 22.4])
    five_equal = pd.Series([22.3, 22.3, 22.3, 22.3, 22.3])
    assert not checker.find_stuck(four_equal, 5).any()
    assert checker.find_stuck(five_equal, 5).all()


def test_smooth_averages_neighbours():
    values = pd.Series([1.0, 2.0, 6.0])
    assert checker.smooth(values, 3).tolist() == [1.5, 3.0, 4.0]


def test_file_with_no_readings_gives_an_error(tmp_path):
    path = tmp_path / "empty.csv"
    path.write_text("time,pm25,co2,temperature\n")
    with pytest.raises(ValueError):
        checker.load_readings(path)