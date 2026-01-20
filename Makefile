install:
	python3 -m pip install --upgrade pip
	pip install -r requirements.txt

fmt:
	python -m compileall scripts utils tests

test:
	python tests/quick_test.py

lint:
	python -m compileall scripts utils tests

vault-check:
	python scripts/privatevault_layer.py

run-demo:
	python scripts/persona_generator.py --count 50
	python scripts/market_runner.py --product "UPI credit line: 0% for 30 days RBI regulated" --target all --rounds 3
