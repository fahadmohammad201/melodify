#!/usr/bin/env python
import os
import sys


def main():
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Django ইনস্টল করা নেই। venv চালু করে `pip install -r requirements.txt` চালাও।"
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()
