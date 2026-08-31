# app/utils/vite.py

from flask import current_app


def vite_dev():
    return current_app.config.get("VITE_DEV", False)
