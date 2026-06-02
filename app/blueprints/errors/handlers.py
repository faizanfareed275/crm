from flask import render_template
from . import errors_bp


@errors_bp.app_errorhandler(403)
def forbidden(e):
    return render_template("errors/403.html"), 403


@errors_bp.app_errorhandler(404)
def not_found(e):
    return render_template("errors/404.html"), 404


@errors_bp.app_errorhandler(500)
def server_error(e):
    return render_template("errors/500.html"), 500
