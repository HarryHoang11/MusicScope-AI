#!/usr/bin/env python
"""Verify the ISS-001 Pearson r sign bug fix."""
import sys
import numpy as np
import pandas as pd

# Add the project root to the path
sys.path.insert(0, '.')

from src.statistical_analysis.linear_regression import run_simple_linear_regression

def test_negative_slope():
    """Test that negative slope gives negative pearson_r in train_test mode."""
    np.random.seed(42)
    n = 40
    x = np.linspace(0.0, 20.0, n)
    y = -1.8 * x + np.random.normal(0.0, 0.5, size=n)
    df = pd.DataFrame({"x": x, "y": y})
    
    res = run_simple_linear_regression(df, "x", "y", evaluation_mode="train_test", test_size=0.25, random_state=42)
    
    slope_sign = np.sign(res["slope"])
    pearson_r_sign = np.sign(res["pearson_r"])
    signs_match = slope_sign == pearson_r_sign
    
    print(f"Test 1: Negative slope")
    print(f"  slope = {res['slope']:.4f}")
    print(f"  pearson_r (train_test) = {res['pearson_r']:.4f}")
    print(f"  sign(slope) = {slope_sign:.0f}")
    print(f"  sign(pearson_r) = {pearson_r_sign:.0f}")
    print(f"  signs match: {signs_match}")
    
    assert signs_match, f"Sign mismatch: slope sign={slope_sign}, pearson_r sign={pearson_r_sign}"
    print("  PASSED!\n")

def test_positive_slope():
    """Test that positive slope gives positive pearson_r in train_test mode."""
    np.random.seed(42)
    n = 40
    x = np.linspace(0.0, 20.0, n)
    y = 1.8 * x + np.random.normal(0.0, 0.5, size=n)
    df = pd.DataFrame({"x": x, "y": y})
    
    res = run_simple_linear_regression(df, "x", "y", evaluation_mode="train_test", test_size=0.25, random_state=42)
    
    slope_sign = np.sign(res["slope"])
    pearson_r_sign = np.sign(res["pearson_r"])
    signs_match = slope_sign == pearson_r_sign
    
    print(f"Test 2: Positive slope")
    print(f"  slope = {res['slope']:.4f}")
    print(f"  pearson_r (train_test) = {res['pearson_r']:.4f}")
    print(f"  sign(slope) = {slope_sign:.0f}")
    print(f"  sign(pearson_r) = {pearson_r_sign:.0f}")
    print(f"  signs match: {signs_match}")
    
    assert signs_match, f"Sign mismatch: slope sign={slope_sign}, pearson_r sign={pearson_r_sign}"
    print("  PASSED!\n")

def test_exploratory_mode():
    """Test that exploratory mode still works correctly."""
    np.random.seed(42)
    n = 40
    x = np.linspace(0.0, 20.0, n)
    y = -1.8 * x + np.random.normal(0.0, 0.5, size=n)
    df = pd.DataFrame({"x": x, "y": y})
    
    res = run_simple_linear_regression(df, "x", "y", evaluation_mode="exploratory")
    
    slope_sign = np.sign(res["slope"])
    pearson_r_sign = np.sign(res["pearson_r"])
    signs_match = slope_sign == pearson_r_sign
    
    print(f"Test 3: Exploratory mode")
    print(f"  slope = {res['slope']:.4f}")
    print(f"  pearson_r (exploratory) = {res['pearson_r']:.4f}")
    print(f"  sign(slope) = {slope_sign:.0f}")
    print(f"  sign(pearson_r) = {pearson_r_sign:.0f}")
    print(f"  signs match: {signs_match}")
    
    assert signs_match, f"Sign mismatch: slope sign={slope_sign}, pearson_r sign={pearson_r_sign}"
    print("  PASSED!\n")

def test_gtzan_compatibility():
    """Test GTZAN v2 regression compatibility."""
    from src.services.backup_dataset_service import get_canonical_poc_model_status
    status = get_canonical_poc_model_status("gtzan")
    
    print(f"Test 4: GTZAN model status")
    print(f"  canonical_model_id = {status['canonical_model_id']}")
    print(f"  policy_disposition = {status['policy_disposition']}")
    print(f"  model_status_code = {status['model_status_code']}")
    print(f"  bundle_available = {status['bundle_available']}")
    print(f"  available = {status['available']}")
    
    # The model should be INTERNAL_POC_ONLY and bundle should be available after fix
    assert status["policy_disposition"] == "INTERNAL_POC_ONLY"
    print("  PASSED!\n")

if __name__ == "__main__":
    test_negative_slope()
    test_positive_slope()
    test_exploratory_mode()
    test_gtzan_compatibility()
    print("All tests passed!")