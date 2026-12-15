#!/usr/bin/env python3
"""Verify interpreter version and launch path via shebang or py launcher."""

import platform
import sys


def main():
    print("Python version :", platform.python_version())
    print("Executable path:", sys.executable)
    print("Platform       :", platform.platform())


if __name__ == "__main__":
    main()
