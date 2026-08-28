# app/utils/vite.py

from flask import current_app


def vite_dev():
    return current_app.debug
    # return False
