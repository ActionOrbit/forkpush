PYTHON ?= python3
export MPLCONFIGDIR := $(CURDIR)/build/matplotlib

.PHONY: help verify fetch smoke primary extended reproduce compare paper paper-from-results replay serve
help:
	@echo "verify | smoke | primary | extended | reproduce | compare | paper | paper-from-results | replay | serve"

verify:
	$(PYTHON) scripts/check.py published

fetch:
	$(PYTHON) scripts/fetch.py

smoke: fetch
	$(PYTHON) -m unittest discover -s tests -v

primary: fetch
	$(PYTHON) src/study.py
	$(PYTHON) src/control.py
	$(PYTHON) src/checkstep.py
	$(PYTHON) src/figures.py
	$(PYTHON) src/forcefit.py
	$(PYTHON) src/alt.py
	$(PYTHON) scripts/check.py primary

extended: fetch
	@test -s results/alternative.csv || (echo 'Run make primary first.' && exit 1)
	$(PYTHON) src/extensions.py
	$(PYTHON) src/clearance.py
	$(MAKE) compare

compare:
	$(PYTHON) scripts/check.py full
	$(PYTHON) src/extended_brief.py

reproduce: primary
	$(MAKE) extended

paper:
	mkdir -p build/reference
	cp paper/*.tex paper/*.pdf build/reference/
	cd build/reference && tectonic study.tex

paper-from-results: compare
	cp paper/study.tex paper/extra.tex build/paper/
	cd build/paper && tectonic study.tex

serve:
	$(PYTHON) -m http.server 8000 --bind 127.0.0.1 --directory docs

replay: compare
	$(PYTHON) src/export.py
