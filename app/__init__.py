from flask import Flask
from .config import config_by_name
from .extensions import db, login_manager, migrate, mail, bcrypt, limiter, csrf
from .middleware.tenant import TenantMiddleware


def create_app(config_name: str = "development") -> Flask:
    app = Flask(__name__)
    app.config.from_object(config_by_name[config_name])

    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)
    mail.init_app(app)
    bcrypt.init_app(app)
    limiter.init_app(app)
    csrf.init_app(app)

    TenantMiddleware(app)

    from .blueprints.auth import auth_bp
    from .blueprints.dashboard import dashboard_bp
    from .blueprints.organizations import organizations_bp
    from .blueprints.users import users_bp
    from .blueprints.leads import leads_bp
    from .blueprints.customers import customers_bp
    from .blueprints.deals import deals_bp
    from .blueprints.tasks import tasks_bp
    from .blueprints.notes import notes_bp
    from .blueprints.reports import reports_bp
    from .blueprints.settings import settings_bp

    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(dashboard_bp, url_prefix="/dashboard")
    app.register_blueprint(organizations_bp, url_prefix="/organizations")
    app.register_blueprint(users_bp, url_prefix="/users")
    app.register_blueprint(leads_bp, url_prefix="/leads")
    app.register_blueprint(customers_bp, url_prefix="/customers")
    app.register_blueprint(deals_bp, url_prefix="/deals")
    app.register_blueprint(tasks_bp, url_prefix="/tasks")
    app.register_blueprint(notes_bp, url_prefix="/notes")
    app.register_blueprint(reports_bp, url_prefix="/reports")
    app.register_blueprint(settings_bp, url_prefix="/settings")

    from .blueprints.errors import errors_bp
    app.register_blueprint(errors_bp)

    @app.route("/")
    def index():
        from flask import redirect, url_for
        from flask_login import current_user
        if current_user.is_authenticated:
            return redirect(url_for("dashboard.index"))
        return redirect(url_for("auth.login"))

    @app.route("/deploy-guide")
    def deploy_guide():
        from flask import render_template
        return render_template("deploy_guide.html")

    return app
