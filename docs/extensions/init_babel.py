"""Flask-Babel extension registration."""

from flask import Flask, request
from flask_babel import Babel

from ..i18n import DEFAULT_LOCALE, LOCALE_NAMES, normalize_locale

babel = Babel(configure_jinja=False)


def _select_locale() -> str:
    locale = request.accept_languages.best_match(tuple(LOCALE_NAMES), default=DEFAULT_LOCALE)
    return LOCALE_NAMES[normalize_locale(locale)]


def init_babel(app: Flask) -> None:
    """Bind the documentation translation catalogs to a Flask app."""
    babel.init_app(
        app,
        default_locale=app.config["BABEL_DEFAULT_LOCALE"],
        default_domain=app.config["BABEL_DOMAIN"],
        default_translation_directories=app.config["BABEL_TRANSLATION_DIRECTORIES"],
        locale_selector=_select_locale,
    )
