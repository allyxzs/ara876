.PHONY: test demo grafico serve assets check clean

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara876 demo

grafico:
	./bin/ara876 grafico assets/grafico.svg

serve:
	./bin/ara876 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara876 grafico /tmp/grafico-876.svg
	diff assets/grafico.svg /tmp/grafico-876.svg
	./bin/ara876 demo > /dev/null
	./bin/ara876 analisar exemplo/roteiro-demo.json > /dev/null

clean:
	find . -name __pycache__ -type d -exec rm -rf {} + 2>/dev/null || true
