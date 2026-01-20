#!/usr/bin/env python3
import subprocess, sys

def run(cmd):
    print("\n▶", " ".join(cmd))
    subprocess.check_call(cmd)

def main():
    run([sys.executable, "scripts/persona_generator.py", "--count", "50"])
    run([sys.executable, "scripts/market_runner.py", "--product", "UPI credit line: 0% for 30 days RBI regulated", "--target", "all", "--rounds", "3"])
    run([sys.executable, "scripts/privatevault_layer.py"])
    run([sys.executable, "scripts/uaal_layer.py"])
    run([sys.executable, "scripts/intent_engine.py"])
    run([sys.executable, "scripts/persona_generator_v2.py", "--count", "30", "--vault-id", "client_demo", "--encryption", "true", "--compliance", "RBI"])
    run([sys.executable, "scripts/market_runner_v2.py", "--product", "UPI credit line: 0% for 30 days RBI regulated", "--vault-id", "client_demo", "--rounds", "3", "--personas", "30"])
    print("\n✅ QUICK TEST COMPLETE")

if __name__ == "__main__":
    main()
