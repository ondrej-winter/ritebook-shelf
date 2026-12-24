APM ?= uvx --from apm-cli==1.0.1 apm
FABRICA ?= uvx fabrica@latest

.PHONY: check-apm-state sync-skills test commit

check-apm-state:
	python3 -B scripts/check_apm_state.py $(APM)

sync-skills:
	$(APM) install --no-frozen

test:
	APM="$(APM)" python3 -B -m unittest discover -s tests

commit:
	$(FABRICA) commit \
		--skill conventional-commits \
		--skill-root .agents/skills \
		--model gpt-6-luna \
		--reasoning-effort low
