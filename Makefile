RITEBOOK_VERSION ?= 0.1.63
RITEBOOK ?= uvx ritebook@$(RITEBOOK_VERSION)
RITEBOOK_PYTHON ?= uvx --from ritebook==$(RITEBOOK_VERSION) python
SKILLS_ROOT ?= skills
INDEX_NAME ?= ondrej-winter-ritebook-shelf
INDEX_ALIAS ?= $(INDEX_NAME)
FABRICA ?= uvx fabrica@latest

.PHONY: publish-index update-index update-indexes sync-skills check-ritebook-state commit

publish-index:
	$(RITEBOOK) indexes publish --skills-root $(SKILLS_ROOT) --name $(INDEX_NAME)

update-index:
	$(RITEBOOK) indexes update "$(INDEX_ALIAS)"

update-indexes:
	$(RITEBOOK) indexes update --all

sync-skills:
	$(RITEBOOK) skills sync --force

check-ritebook-state:
	$(RITEBOOK_PYTHON) -B scripts/check_ritebook_state.py

commit:
	$(FABRICA) commit \
		--skill conventional-commits \
		--skill-root .agents/skills \
		--model gpt-6-luna \
		--reasoning-effort low
