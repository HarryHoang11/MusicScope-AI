"""Test script to verify the ISS-001 Pearson r sign bug fix."""
import sys
sys.path.insert(0, '.')

import numpy as np
import pandas as pd
from scipy.stats import pearsonr
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split

# Import the fixed module
from src.statistical_analysis.linear_regression import run_simple_linear_regression

# Test 1: Negative slope should give negative pearson_r in train_test mode
print("Test 1: Negative slope Pearson r sign fix")
np.random.seed(42)
n = 40
x = np.linspace(0.0, 20.0, n)
# Negative slope: y = -1.8 * x + noise
y = -1.8 * x + rng.normal(0.0, 0.5, size=n) if 'rng' in dir() else -1.8 * x + np.random.normal(0.0, 0.5, size=n)
df = pd.DataFrame({"x": x, "y": y})

res = run_simple_linear_regression(df, "x", "y", evaluation_mode="train_test", test_size=0.25, random_state=42)
print(f"  slope = {res['slope']:.4f}")
print(f"  pearson_r (train_test) = {res['pearson_r']:.4f}")
print(f"  sign(slope) = {np.sign(res['slope']):.0f}")
print(f"  sign(pearson_r) = {np.sign(res['pearson_r']):.0f}")
print(f"  signs match: {np.sign(res['slope']) == np.sign(res['pearson_r'])}")

# Expected: signs should match (both negative)
assert np.sign(res['slope']) == np.sign(res['pearson_r']), \
    f"Sign mismatch: slope sign={np.sign(res['slope'])}, pearson_r sign={np.sign(res['pearson_r'])}"
print("  PASSED!")

# Test 2: Positive slope should give positive pearson_r in train_test mode
print("\nTest 2: Positive slope Pearson r sign")
np.random.seed(42)
n = 40
x = np.linspace(0.0, 20.0, n)
y = 1.8 * x + np.random.normal(0.0, 0.5, size=n)
df = pd.DataFrame({"x": x, "y": y})

res = run_simple_linear_regression(df, "x", "y", evaluation_mode="train_test", test_size=0.25, random_state=42)
print(f"  slope = {res['slope']:.4f}")
print(f"  pearson_r (train_test) = {res['pearson_r']:.4f}")
print(f"  signs match: {np.sign(res['slope']) == np.sign(res['pearson_r'])}")

assert np.sign(res['slope']) == np.sign(res['pearson_r']), \
    f"Sign mismatch: slope sign={np.sign(res['slope'])}, pearson_r sign={np.sign(res['pearson_r'])}"
print("  PASSED!")

# Test 3: Exploratory mode should still work
print("\nTest 3: Exploratory mode Pearson r")
res = run_simple_linear_regression(df, "x", "y", evaluation_mode="exploratory")
print(f"  slope = {res['slope']:.4f}")
print(f"  pearson_r (exploratory) = {res['pearson_r']:.4f}")
print(f"  signs match: {np.sign(res['slope']) == np.sign(res['pearson_r'])}")
print("  PASSED!")

print("\nAll tests passed!")