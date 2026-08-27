"""Flask CLI commands for documentation maintenance."""

import click
from flask import Flask
from flask.cli import AppGroup

from .i18n_catalog import catalog_message_count, compile_catalogs, update_catalogs, validate_catalogs

translate_cli = AppGroup("translate", help="Update, compile, and validate documentation translations.")


@translate_cli.command("update")
def update_translations() -> None:
    """Update locale catalogs from docs.pot."""
    update_catalogs()
    click.echo("Updated documentation translation catalogs.")


@translate_cli.command("compile")
def compile_translations() -> None:
    """Compile locale catalogs to MO files."""
    compile_catalogs()
    click.echo("Compiled documentation translation catalogs.")


@translate_cli.command("check")
def check_translations() -> None:
    """Validate PO catalogs and their compiled MO files."""
    errors = validate_catalogs()
    if errors:
        raise click.ClickException("\n".join(errors))
    click.echo(f"Validated {catalog_message_count()} messages.")


def register_commands(app: Flask) -> None:
    """Register documentation maintenance commands."""
    app.cli.add_command(translate_cli)
