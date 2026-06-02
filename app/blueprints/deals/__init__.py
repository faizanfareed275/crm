from flask import Blueprint

deals_bp = Blueprint("deals", __name__, template_folder="../../templates/deals")

from . import routes
