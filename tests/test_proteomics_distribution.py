import pandas as pd
import numpy as np
import pytest

from definitions.datadive_page_proteomics_backend import (
    get_distribution_note
)

# Test when both ages have data
def test_both_ages_available():
    hist = pd.DataFrame({
        "Count_age_9": [10, 20, 30],
        "Count_age_17": [5, 10, 15]
    })

    assert get_distribution_note(hist, "Both") == ""

# Test when age 9 is missing
def test_age_9_missing():
    hist = pd.DataFrame({
        "Count_age_9": [None, None, None],
        "Count_age_17": [10, 20, 30]
    })

    assert get_distribution_note(hist, "age_9") == ("No NPX data available for Age 9.")

# Test when age 17 is missing
def test_age_17_missing():
    hist = pd.DataFrame({
        "Count_age_9": [10, 20, 30],
        "Count_age_17": [None, None, None]
    })

    assert get_distribution_note(hist, "age_17") == ("No NPX data available for Age 17.")

# Test when missing values are represented as NaN
def test_nan_values():
    hist = pd.DataFrame({
        "Count_age_9": [np.nan, np.nan, np.nan],
        "Count_age_17": [10, 20, 30]
    })

    assert get_distribution_note(hist, "Both") == ("No NPX data available for Age 9.")

# Test when both ages have no data
def test_both_ages_missing():
    hist = pd.DataFrame({
            "Count_age_9": [None, None, None],
            "Count_age_17": [None, None, None]
        })

    assert get_distribution_note(hist, "Both") == ("No NPX data available for Age 9 and Age 17.")

# Test when histogram is empty
def test_empty_histogram():
    hist = pd.DataFrame()

    assert get_distribution_note(hist, "Both") == ("No NPX data available for Age 9 and Age 17.")

# Test when histogram rows are missing
def test_hist_rows_missing():
    hist = pd.DataFrame({
        "Count_age_9": [],
        "Count_age_17": []
    })

    assert get_distribution_note(hist, "Both") == ("No NPX data available for Age 9 and Age 17.")

# Test column age 9 missing
def test_hist_column_age_9_missing():
    hist = pd.DataFrame({
        "Count_age_17": [10, 20, 30]
    })

    assert get_distribution_note(hist, "age_9") == ("No NPX data available for Age 9.")

# Test column age 17 missing
def test_hist_column_age_17_missing():
    hist = pd.DataFrame({
        "Count_age_9": [10, 20, 30]
    })

    assert get_distribution_note(hist, "age_17") == ("No NPX data available for Age 17.")

# Test when both ages are selected and age 9 is missing
def test_both_selected_age_9_missing():
    hist = pd.DataFrame({
        "Count_age_9": [None, None, None],
        "Count_age_17": [10, 20, 30]
    })

    assert get_distribution_note(hist, "Both") == ("No NPX data available for Age 9.")

# Test when both ages are selected and age 17 is missing
def test_both_selected_age_17_missing():
    hist = pd.DataFrame({
        "Count_age_9": [10, 20, 30],
        "Count_age_17": [None, None, None]
    })

    assert get_distribution_note(hist, "Both") == ("No NPX data available for Age 17.")

# Test when histogram contains bins with zero counts
def test_zero_counts():
    hist = pd.DataFrame({
        "Count_age_9": [0, 20, 0],
        "Count_age_17": [0, 0, 30]
    })

    assert get_distribution_note(hist, "Both") == ""

# Test when histogram contains partially missing values
def test_partially_missing_values():
    hist = pd.DataFrame({
        "Count_age_9": [None, 20, 30],
        "Count_age_17": [10, None, 30]
    })

    assert get_distribution_note(hist, "Both") == ""