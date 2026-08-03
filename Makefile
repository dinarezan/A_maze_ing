# **************************************************************************** #
#                                                                              #
#                                                         :::      ::::::::    #
#    Makefile                                           :+:      :+:    :+:    #
#                                                     +:+ +:+         +:+      #
#    By: kri- <kri-@student.42.fr>                  +#+  +:+       +#+         #
#                                                 +#+#+#+#+#+   +#+            #
#    Created: 2026/07/28 14:03:33 by kri-              #+#    #+#              #
#    Updated: 2026/08/03 18:29:54 by kri-             ###   ########.fr        #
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
WHEEL_IN := dist/$(PACKAGE_NAME)-$(PACKAGE_VERSION)-py3-none-any.whl
WHEEL_OUT := $(PACKAGE_NAME)-$(PACKAGE_VERSION)-py3-none-any.whl

install:
	$(PYTHON) -m venv $(VENV)
	$(VENV_PYTHON) -m pip install --upgrade pip
	$(VENV_PYTHON) -m pip install -r $(REQUIREMENTS)

run: 
	$(VENV_PYTHON) $(MAIN) $(CONFIG)

debug:
	$(VENV_PYTHON) -m pdb $(MAIN) $(CONFIG)

build-pkg: clean-pkg
	$(VENV_PYTHON) -m build
	cp "$(WHEEL_IN)" "$(WHEEL_OUT)"

install-pkg: build-pkg
	$(VENV_PYTHON) -m pip install --force-reinstall "$(WHEEL_OUT)"

test-pkg: install-pkg
	cd /tmp && $(CURDIR)/$(VENV_PYTHON) -c \
		"from maze_package import MazeGenerator; print(MazeGenerator)"

clean:
	find . -type d -name "__pycache__" -prune -exec rm -rf {} +
	find . -type d -name ".mypy_cache" -prune -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -prune -exec rm -rf {} +
	find . -type d -name ".ruff_cache" -prune -exec rm -rf {} +
	find . -type f \( -name "*.pyc" -o -name "*.pyo" \) -delete

clean-venv:
	test -n "$(VENV)" && test "$(VENV)" != "/" && rm -rf "$(VENV)"

clean-pkg:
	rm -rf build dist *.egg-info
	rm -f mazegen-*.whl mazegen-*.tar.gz

fclean: clean clean-pkg clean-venv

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
install-pkg test-pkg clean clean-venv clean-pkg fclean