.PHONY: install test example-monitoring example-game clean

install:
	python -m pip install -e .

test:
	python -m unittest discover -s tests -v

example-monitoring:
	python -m cfg25 --output monitoring.toml < examples/monitoring.cfg

example-game:
	python -m cfg25 --output game_server.toml < examples/game_server.cfg

clean:
	rm -f monitoring.toml game_server.toml
