# **************************************************************************** #
#                                                                              #
#                                                         :::      ::::::::    #
#    Makefile                                           :+:      :+:    :+:    #
#                                                     +:+ +:+         +:+      #
#    By: kri- <kri-@student.42.fr>                  +#+  +:+       +#+         #
#                                                 +#+#+#+#+#+   +#+            #
#    Created: 2026/07/28 14:03:33 by kri-              #+#    #+#              #
#    Updated: 2026/08/02 22:19:13 by kri-             ###   ########.fr        #
#                                                                              #
# **************************************************************************** #

PYTHON := python3
VENV := mazeenv
VENV_PYTHON := $(VENV)/bin/python3

MAIN := a_maze_ing.py
CONFIG ?= config.txt
REQUIREMENTS := requirements.txt
#WHEEL = mazegen-1.0.0-py3-none-any.whl

install:
	$(PYTHON) -m venv $(VENV)
	$(VENV_PYTHON) -m pip install --upgrade pip
	$(VENV_PYTHON) -m pip install -r $(REQUIREMENTS)
#	@if [ -x mazegen ]; then \
#		printf "Run mazegen\n"; \
#	else \
#		printf "Installed wheel local\n"; \
#		pip install "$(WHEEL)"; \
#	fi

run: 
	$(VENV_PYTHON) $(MAIN) $(CONFIG)

debug:
	$(VENV_PYTHON) -m pdb $(MAIN) $(CONFIG)

clean: clean-venv
	find . -type d -name "__pycache__" -prune -exec rm -rf {} +
	find . -type d -name ".mypy_cache" -prune -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -prune -exec rm -rf {} +
	find . -type d -name ".ruff_cache" -prune -exec rm -rf {} +
	find . -type f \( -name "*.pyc" -o -name "*.pyo" \) -delete

clean-venv:
	test -n "$(VENV)" && test "$(VENV)" != "/" && rm -rf "$(VENV)"

lint:
	$(VENV_PYTHON) -m flake8 . --exclude=$(VENV)
	$(VENV_PYTHON) -m mypy . --exclude '^$(VENV)/' \
							--warn-return-any \
							--warn-unused-ignores \
							--ignore-missing-imports \
							--disallow-untyped-defs \
							--check-untyped-defs

lint-strict:
	$(VENV_PYTHON) -m flake8 . --exclude=$(VENV)
	$(VENV_PYTHON) -m mypy . --exclude '^$(VENV)/' --strict

# build-pkg:
# 	$(PYTHON) -m build

.PHONY: install run debug clean clean-venv lint lint-strict