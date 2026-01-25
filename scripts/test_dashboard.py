#!/usr/bin/env python3
"""
Quick test script for dashboard functionality
Tests core functions without requiring browser interaction
"""

import json
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent))

def test_dashboard_imports():
    """Test that all required modules can be imported"""
    print("Testing dashboard imports...")
    try:
        import streamlit as st
        import plotly.express as px
        import plotly.graph_objects as go
        import pandas as pd
        from src.reports import ReportGenerator
        print("✅ All imports successful")
        return True
    except Exception as e:
        print(f"❌ Import error: {e}")
        return False

def test_data_loading():
    """Test that data can be loaded"""
    print("\nTesting data loading...")

    # Test market data
    market_file = Path("results/bayesian/bayesian_market_20260125_004441.json")
    if not market_file.exists():
        print(f"❌ Market file not found: {market_file}")
        return False

    with open(market_file, 'r') as f:
        market_data = json.load(f)
    print(f"✅ Loaded market data: {market_data.get('market_id', 'unknown')}")

    # Test personas
    personas_dir = Path("data/production_personas")
    if not personas_dir.exists():
        print(f"❌ Personas directory not found: {personas_dir}")
        return False

    persona_files = list(personas_dir.glob("IN-PER-*.json"))[:10]
    personas = []
    for pfile in persona_files:
        with open(pfile, 'r') as f:
            personas.append(json.load(f))

    print(f"✅ Loaded {len(personas)} personas")
    return True

def test_data_processing():
    """Test data processing logic"""
    print("\nTesting data processing...")

    # Load data
    with open("results/bayesian/bayesian_market_20260125_004441.json", 'r') as f:
        market_data = json.load(f)

    # Test round summaries extraction
    round_summaries = market_data.get('round_summaries', [])
    if not round_summaries:
        print("❌ No round summaries found")
        return False
    print(f"✅ Found {len(round_summaries)} rounds")

    # Test Bayesian prediction extraction
    if 'bayesian_prediction' in market_data:
        pred = market_data['bayesian_prediction']
        adoption = pred['adoption_probability'] * 100
        confidence = pred.get('confidence_label', 'MEDIUM')
        print(f"✅ Bayesian prediction: {adoption:.1f}% adoption, {confidence} confidence")
    else:
        print("⚠️  No Bayesian prediction (using standard prediction)")

    return True

def test_report_generation():
    """Test that ReportGenerator can be instantiated"""
    print("\nTesting report generation...")

    try:
        from src.reports import ReportGenerator
        generator = ReportGenerator(output_dir="reports")
        print("✅ ReportGenerator instantiated successfully")
        return True
    except Exception as e:
        print(f"❌ ReportGenerator error: {e}")
        return False

def main():
    print("=" * 70)
    print("📊 AIpersona Dashboard Functionality Test")
    print("=" * 70)

    tests = [
        ("Imports", test_dashboard_imports),
        ("Data Loading", test_data_loading),
        ("Data Processing", test_data_processing),
        ("Report Generation", test_report_generation),
    ]

    results = []
    for test_name, test_func in tests:
        try:
            success = test_func()
            results.append((test_name, success))
        except Exception as e:
            print(f"❌ Test '{test_name}' failed with exception: {e}")
            results.append((test_name, False))

    print("\n" + "=" * 70)
    print("Test Summary:")
    print("=" * 70)

    passed = sum(1 for _, success in results if success)
    total = len(results)

    for test_name, success in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} - {test_name}")

    print(f"\nTotal: {passed}/{total} tests passed")

    if passed == total:
        print("\n🎉 All tests passed! Dashboard is ready to run.")
        print("\nTo launch the dashboard:")
        print("  streamlit run dashboard/app.py")
        return 0
    else:
        print("\n⚠️  Some tests failed. Please review errors above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
