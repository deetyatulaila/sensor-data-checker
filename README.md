# Sensor Data Checker

![Tests](https://github.com/deetyatulaila/sensor-data-checker/actions/workflows/tests.yml/badge.svg)

A small Python tool that finds bad readings in air-quality sensor data.

**The data in this project is simulated.** The readings are made up, and the sample file has errors put in on purpose to test whether the tool finds them.

![Chart of the sample readings with problems marked](chart.png)

## Why I built it

A faulty air-quality sensor can look like it's working, and bad readings should be caught before anyone relies on them.

## What it does

It reads a CSV of PM2.5, CO2 and temperature readings and flags:

- **Missing values**
- **Out-of-range readings**, such as a negative CO2 level
- **Sudden spikes**, by comparing each reading with the median of its neighbours
- **Stuck sensors**, which repeat the same value five or more times in a row

It then smooths the good readings with a moving average, and saves a chart (`chart.png`) and a summary (`report.txt`).

The limits are set at the top of `checker.py`. They were chosen for this sample data and are not health or safety limits.

## How to run it

Tested with Python 3.15.

1. On this page, click **Code**, then **Download ZIP**, and unzip it.
2. Open a terminal in the unzipped folder.
3. Run these commands (Mac or Linux):

```
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python checker.py
```

On Windows, use `python -m venv .venv` and `.venv\Scripts\activate` for the first two lines.

## How to test it

```
python -m pytest
```

The tests also run automatically on GitHub after every push.

## What I learned

- **Writing better Python:** splitting a program into small functions that each do one job, which makes it easier to read and test.
- **Choosing the right statistic:** a median is better than an average for catching spikes, because one extreme value barely moves it.
- **Thinking about how sensors fail:** a stuck sensor still gives believable numbers, so it needs its own check.
- **Using Git and GitHub:** saving work in small commits, and running tests automatically on every push.
