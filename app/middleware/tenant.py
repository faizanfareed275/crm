from flask import g, abort
from flask_login import current_user


class TenantMiddleware:
    def __init__(self, app=None):
        if app is not None:
            self.init_app(app)

    def init_app(self, app):
        app.before_request(self._set_tenant)

    @staticmethod
    def _set_tenant():
        g.current_org = None
        if current_user.is_authenticated:
            if current_user.role.value == "super_admin":
                g.current_org = None
            else:
                g.current_org = current_user.organization
                if not g.current_org or not g.current_org.is_active:
                    from flask import redirect, url_for
                    from flask_login import logout_user
                    logout_user()
                    return redirect(url_for("auth.login"))


def require_org(f):
    from functools import wraps
    from flask_login import login_required

    @wraps(f)
    @login_required
    def decorated(*args, **kwargs):
        if not current_user.is_super_admin and not current_user.organization_id:
            abort(403)
        return f(*args, **kwargs)
    return decorated


def require_role(*roles):
    from functools import wraps
    from flask_login import login_required

    def decorator(f):
        @wraps(f)
        @login_required
        def decorated(*args, **kwargs):
            if current_user.role.value not in roles and "super_admin" not in roles:
                if not current_user.is_super_admin:
                    abort(403)
            return f(*args, **kwargs)
        return decorated
    return decorator
