from flask import Blueprint

leads_bp = Blueprint("leads", __name__, template_folder="../../templates/leads")

from . import routes
