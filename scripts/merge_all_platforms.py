#!/usr/bin/env python3
"""
MERGE ALL PLATFORM DATABASES (organized)

This script now delegates to the core pipeline module so that logic is
centralized and reusable. Outputs and behavior are preserved.
"""

from pipeline.merge import main as merge_main

if __name__ == "__main__":
    merge_main()
