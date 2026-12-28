BLOOD ?= blood
PATH_ARG ?= .
FIXTURE ?= .tmp/bloodkill-fixture

.PHONY: check lint test build cli json tui dry-run fixture clean-fixture

check:
	$(BLOOD) check

lint:
	$(BLOOD) lint main.blood config.blood scanner.blood tui.blood cleanup.blood

test:
	$(BLOOD) test --engine vm

build:
	$(BLOOD) build

cli:
	$(BLOOD) run --release -- --path "$(PATH_ARG)" --no-tui

json:
	$(BLOOD) run --release -- --path "$(PATH_ARG)" --no-tui --json

tui:
	$(BLOOD) run --release -- --path "$(PATH_ARG)"

dry-run:
	$(BLOOD) run --release -- --path "$(PATH_ARG)" --dry-run

fixture:
	mkdir -p "$(FIXTURE)/project/node_modules/pkg" "$(FIXTURE)/project/venv/bin" "$(FIXTURE)/project/.venv/bin"
	printf 'node dependency\n' > "$(FIXTURE)/project/node_modules/pkg/file.txt"
	printf 'venv file\n' > "$(FIXTURE)/project/venv/bin/python"
	printf 'hidden venv file\n' > "$(FIXTURE)/project/.venv/bin/python"

clean-fixture:
	rm -rf "$(FIXTURE)"
