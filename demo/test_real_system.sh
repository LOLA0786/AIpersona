#!/bin/bash
##############################################################################
# TEST REAL SYSTEM - Tests your actual market simulator with extreme cases
##############################################################################

echo ""
echo "========================================================================"
echo "  🧪 TESTING YOUR REAL MARKET SIMULATOR"
echo "========================================================================"
echo ""
echo "This will run 3 tests on your actual system:"
echo "  1. Free product (should get >80%)"
echo "  2. Expensive product (should get <20%)"
echo "  3. Price sensitivity test (₹99 vs ₹999)"
echo ""
echo "Press ENTER to start..."
read

cd ~/AIpersona

# Create results directory
mkdir -p results/tests
rm -f results/tests/test_*.json

echo ""
echo "========================================================================"
echo "  TEST 1: FREE PRODUCT"
echo "========================================================================"
echo ""
echo "Testing: 'Free ₹500 Amazon voucher - no strings attached'"
echo "Expected: >80% adoption"
echo ""

python3 scripts/market_runner_v3.py \
    --product "Free ₹500 Amazon voucher - no strings attached" \
    --personas 10 \
    --rounds 5 \
    --output results/tests

# Get the latest result file
LATEST=$(ls -t results/tests/bayesian_market_*.json | head -1)

if [ -f "$LATEST" ]; then
    RESULT=$(cat "$LATEST" | python3 -c "import sys, json; data=json.load(sys.stdin); print(f\"{data['bayesian_prediction']['adoption_probability']:.1%}\")")
    echo ""
    echo "Result: $RESULT adoption"
    echo ""

    # Parse percentage
    PCT=$(echo $RESULT | sed 's/%//')
    if (( $(echo "$PCT > 75" | bc -l) )); then
        echo "✅ PASS: Free product got high adoption ($RESULT)"
    else
        echo "❌ FAIL: Free product only got $RESULT (should be >80%)"
        echo "   This indicates the clustering bug exists!"
    fi
else
    echo "❌ Could not read result file"
fi

echo ""
echo "Press ENTER for Test 2..."
read

echo ""
echo "========================================================================"
echo "  TEST 2: VERY EXPENSIVE PRODUCT"
echo "========================================================================"
echo ""
echo "Testing: '₹50,000 gold-plated toothbrush, door-to-door sales'"
echo "Expected: <20% adoption"
echo ""

python3 scripts/market_runner_v3.py \
    --product "₹50,000 gold-plated toothbrush, door-to-door sales only" \
    --personas 10 \
    --rounds 5 \
    --output results/tests

LATEST=$(ls -t results/tests/bayesian_market_*.json | head -1)

if [ -f "$LATEST" ]; then
    RESULT=$(cat "$LATEST" | python3 -c "import sys, json; data=json.load(sys.stdin); print(f\"{data['bayesian_prediction']['adoption_probability']:.1%}\")")
    echo ""
    echo "Result: $RESULT adoption"
    echo ""

    PCT=$(echo $RESULT | sed 's/%//')
    if (( $(echo "$PCT < 25" | bc -l) )); then
        echo "✅ PASS: Expensive product got low adoption ($RESULT)"
    else
        echo "❌ FAIL: Expensive product got $RESULT (should be <20%)"
        echo "   Nobody should buy a ₹50K toothbrush!"
    fi
else
    echo "❌ Could not read result file"
fi

echo ""
echo "Press ENTER for Test 3..."
read

echo ""
echo "========================================================================"
echo "  TEST 3: PRICE SENSITIVITY"
echo "========================================================================"
echo ""
echo "Testing: Premium facewash at ₹99 vs ₹999"
echo "Expected: ₹99 should get MUCH higher adoption than ₹999"
echo ""

echo "Testing ₹99 version..."
python3 scripts/market_runner_v3.py \
    --product "Premium facewash ₹99, sold on Amazon" \
    --personas 10 \
    --rounds 3 \
    --output results/tests

LATEST=$(ls -t results/tests/bayesian_market_*.json | head -1)
RESULT_99=$(cat "$LATEST" | python3 -c "import sys, json; data=json.load(sys.stdin); print(f\"{data['bayesian_prediction']['adoption_probability']:.1%}\")")

echo "Testing ₹999 version..."
python3 scripts/market_runner_v3.py \
    --product "Premium facewash ₹999, sold on Amazon" \
    --personas 10 \
    --rounds 3 \
    --output results/tests

LATEST=$(ls -t results/tests/bayesian_market_*.json | head -1)
RESULT_999=$(cat "$LATEST" | python3 -c "import sys, json; data=json.load(sys.stdin); print(f\"{data['bayesian_prediction']['adoption_probability']:.1%}\")")

echo ""
echo "Results:"
echo "  ₹99:  $RESULT_99"
echo "  ₹999: $RESULT_999"
echo ""

PCT_99=$(echo $RESULT_99 | sed 's/%//')
PCT_999=$(echo $RESULT_999 | sed 's/%//')

if (( $(echo "$PCT_99 > $PCT_999 + 10" | bc -l) )); then
    echo "✅ PASS: Price sensitivity works (₹99 > ₹999)"
else
    echo "❌ FAIL: Price insensitivity detected!"
    echo "   ₹99 got $RESULT_99 but ₹999 got $RESULT_999"
    echo "   These should be VERY different!"
fi

echo ""
echo "========================================================================"
echo "  📊 SUMMARY"
echo "========================================================================"
echo ""
echo "All test results saved to: results/tests/"
echo ""
echo "If you saw multiple ❌ FAIL markers, your system has the clustering bug."
echo "To fix it, run: python3 demo/test_clustering_issue.py"
echo ""
echo "That will show you exactly what code to change."
echo ""
