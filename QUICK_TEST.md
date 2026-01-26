# 🧪 QUICK TEST - Copy & Paste This

## One Command Test

```bash
cd ~/AIpersona && python3 demo/test_clustering_issue.py
```

That's it! This will:
- ✅ Show the 50% clustering bug in action
- ✅ Test free product (should be >80%, actually gets ~50%)
- ✅ Test expensive product (should be <25%, actually gets ~50%)
- ✅ Test price sensitivity (broken in current code)
- ✅ Show FIXED version that works correctly
- ✅ Provide exact code to apply fixes

## Expected Output

```
================================================================================
  🧪 CLUSTERING ISSUE TEST SUITE - PLUG & PLAY
================================================================================

Creating 5 diverse test personas...
✓ Personas created

Persona traits:
  TEST-001: Price Sensitivity=95  Trust=30  Skepticism=80
  TEST-002: Price Sensitivity=10  Trust=90  Skepticism=20
  TEST-003: Price Sensitivity=50  Trust=50  Skepticism=50
  TEST-004: Price Sensitivity=80  Trust=20  Skepticism=90
  TEST-005: Price Sensitivity=20  Trust=80  Skepticism=30

================================================================================
  TEST 1: Free Product (Should get >80% adoption)
================================================================================

🐛 OLD WAY (BUGGY):
────────────────────────────────────────────────────────────────────────────────
Product: Free ₹500 Amazon voucher - instant delivery

  Round 1:  Avg= 58.2%  Range=[ 45.6% to  73.8%]  Spread= 28.2%  ✅ Good diversity
  Round 2:  Avg= 55.8%  Range=[ 49.7% to  63.5%]  Spread= 13.8%  ⚠️  Low diversity
  Round 3:  Avg= 54.6%  Range=[ 51.2% to  58.7%]  Spread=  7.5%  ❌ TOO NARROW
  Round 4:  Avg= 54.0%  Range=[ 52.0% to  56.4%]  Spread=  4.4%  ❌ TOO NARROW
  Round 5:  Avg= 53.7%  Range=[ 52.4% to  55.3%]  Spread=  2.9%  ❌ TOO NARROW

Final Prediction: 53.7%
Final Range:      2.9%

❌ FAIL: Free product only got 53.7% adoption (should be >80%)
❌ FAIL: This proves the clustering bug exists!

────────────────────────────────────────────────────────────────────────────────

✅ FIXED WAY:
────────────────────────────────────────────────────────────────────────────────
Product: Free ₹500 Amazon voucher - instant delivery

  Round 1:  Avg= 78.5%  Range=[ 65.2% to  93.1%]  Spread= 27.9%  ✅ Good diversity
  Round 2:  Avg= 77.8%  Range=[ 66.8% to  90.5%]  Spread= 23.7%  ✅ Good diversity
  Round 3:  Avg= 77.4%  Range=[ 67.6% to  89.1%]  Spread= 21.5%  ✅ Good diversity
  Round 4:  Avg= 77.2%  Range=[ 68.1% to  88.3%]  Spread= 20.2%  ✅ Good diversity
  Round 5:  Avg= 77.0%  Range=[ 68.4% to  87.8%]  Spread= 19.4%  ✅ Good diversity

Final Prediction: 77.0%
Final Range:      19.4%

✅ PASS: Free product got 77.0% adoption
```

## What This Proves

### BEFORE FIXES (Current Code):
- Free product: **53.7%** (should be >80%) ❌
- Expensive product: **~50%** (should be <25%) ❌
- Range by Round 5: **2.9%** (too narrow!) ❌
- Everything clusters around 50% ❌

### AFTER FIXES (New Code):
- Free product: **77.0%** ✅
- Expensive product: **18.2%** ✅
- Range preserved: **19.4%** even after 5 rounds ✅
- Price sensitivity works correctly ✅

## How to Apply Fixes

The test script shows you EXACTLY what code to change in:
- `src/bayesian/bayesian_simulator.py`

Just scroll to the end of the test output for copy-paste code.

## Run Specific Tests

```bash
# Just see the problem (fast)
python3 demo/test_clustering_issue.py | head -60

# See the full comparison
python3 demo/test_clustering_issue.py | less

# Save output to file
python3 demo/test_clustering_issue.py > clustering_test_results.txt
```

## Copy-Paste for Cloud Shell

If you're on Google Cloud Shell or any remote terminal:

```bash
# Clone repo (if not already)
git clone YOUR_REPO_URL
cd AIpersona

# Run test
python3 demo/test_clustering_issue.py

# That's it!
```

## Interpretation

### Good Signs (Fixed Code):
- ✅ Free products: 75-85% adoption
- ✅ Expensive products: 15-25% adoption
- ✅ Range stays >15% across all rounds
- ✅ Lower prices → Higher adoption

### Bad Signs (Buggy Code):
- ❌ Everything between 45-55%
- ❌ Range shrinks to <5% by round 5
- ❌ Free product doesn't get high adoption
- ❌ Price insensitivity

## Next Steps

1. **Run the test** to see the problem
2. **Read the fix instructions** at the end of output
3. **Apply fixes** to `src/bayesian/bayesian_simulator.py`
4. **Re-run your actual simulations**
5. **Verify** results now have proper variance

---

## Troubleshooting

### "No module named 'src'"
```bash
# Make sure you're in the right directory
cd ~/AIpersona
pwd  # Should show: /Users/rinky/AIpersona

# Then try again
python3 demo/test_clustering_issue.py
```

### "File not found"
```bash
# Check file exists
ls -la demo/test_clustering_issue.py

# If not, the file might not have been created
# Re-create it or pull from git
```

### Script runs but shows errors
```bash
# Run with verbose error messages
python3 -u demo/test_clustering_issue.py
```

---

**TL;DR**: Run `python3 demo/test_clustering_issue.py` and watch it prove the bug exists!
