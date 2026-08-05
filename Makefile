# **************************************************************************** #
#                                                                              #
#                                                         :::      ::::::::    #
#    Makefile                                           :+:      :+:    :+:    #
#                                                     +:+ +:+         +:+      #
#    By: kri- <kri-@student.42.fr>                  +#+  +:+       +#+         #
#                                                 +#+#+#+#+#+   +#+            #
#    Created: 2026/07/28 14:03:33 by kri-              #+#    #+#              #
#    Updated: 2026/08/05 15:16:57 by kri-             ###   ########.fr        #
#                                                                              #
# **************************************************************************** #

PYTHON := python3
VENV := mazeenv
VENV_PYTHON := $(VENV)/bin/python3

MAIN := a_maze_ing.py
CONFIG ?= config.txt
REQUIREMENTS := requirements.txt

PACKAGE_NAME := mazegen
PACKAGE_VERSION := 1.0.0
WHEEL := $(PACKAGE_NAME)-$(PACKAGE_VERSION)-py3-none-any.whl
TEST_ENV := /tmp/mazegen-test-env

install:
	$(PYTHON) -m venv $(VENV)
	$(VENV_PYTHON) -m pip install --upgrade pip
	$(VENV_PYTHON) -m pip install -r $(REQUIREMENTS)

run: 
	$(VENV_PYTHON) $(MAIN) $(CONFIG)

debug:
	$(VENV_PYTHON) -m pdb $(MAIN) $(CONFIG)

build-pkg: clean-pkg install
	rm -f mazegen-*.whl mazegen-*.tar.gz
	$(VENV_PYTHON) -m build --outdir .

install-pkg:
	$(VENV_PYTHON) -m pip install --force-reinstall "$(WHEEL)"

test-pkg:
	rm -rf "$(TEST_ENV)"
	$(PYTHON) -m venv "$(TEST_ENV)"
	$(TEST_ENV)/bin/python3 -m pip install "$(WHEEL)"
	cd /tmp && $(TEST_ENV)/bin/python3 -c \
		"from mazegen import MazeGenerator; print(f'\033[32m Package import successful: {MazeGenerator}\033[0m')"

clean: clean-venv clean-pkg
	find . -type d -name "__pycache__" -prune -exec rm -rf {} +
	find . -type d -name ".mypy_cache" -prune -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -prune -exec rm -rf {} +
	find . -type f \( -name "*.pyc" -o -name "*.pyo" \) -delete

clean-venv:
	test -n "$(VENV)" && test "$(VENV)" != "/" && rm -rf "$(VENV)"

clean-pkg:
	rm -rf build dist *.egg-info
	rm -rf "$(TEST_ENV)"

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


.PHONY: install run debug lint lint-strict build-pkg \
install-pkg test-pkg clean clean-venv clean-pkg