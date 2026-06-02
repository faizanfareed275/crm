from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from ...forms import ChangePasswordForm
from ...services.auth_service import AuthService
from ...services.organization_service import OrganizationService
from . import settings_bp

auth_service = AuthService()
org_service = OrganizationService()


@settings_bp.route("/")
@login_required
def index():
    return render_template("settings/index.html", title="Settings")


@settings_bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    from ...extensions import db
    if request.method == "POST":
        first_name = request.form.get("first_name", "").strip()
        last_name = request.form.get("last_name", "").strip()
        phone = request.form.get("phone", "").strip()
        if first_name and last_name:
            current_user.first_name = first_name
            current_user.last_name = last_name
            current_user.phone = phone or None
            db.session.commit()
            flash("Profile updated.", "success")
        else:
            flash("Name fields are required.", "danger")
    return render_template("settings/profile.html", title="My Profile")


@settings_bp.route("/password", methods=["GET", "POST"])
@login_required
def password():
    form = ChangePasswordForm()
    if form.validate_on_submit():
        if auth_service.change_password(current_user, form.old_password.data, form.new_password.data):
            flash("Password changed.", "success")
            return redirect(url_for("settings.index"))
        flash("Current password is incorrect.", "danger")
    return render_template("settings/password.html", form=form, title="Change Password")


@settings_bp.route("/organization", methods=["GET", "POST"])
@login_required
def organization():
    if not current_user.is_org_admin:
        flash("Access denied.", "danger")
        return redirect(url_for("settings.index"))
    org = current_user.organization
    if request.method == "POST" and org:
        from ...extensions import db
        org.name = request.form.get("name", org.name).strip()
        org.email = request.form.get("email", "").strip() or None
        org.phone = request.form.get("phone", "").strip() or None
        org.website = request.form.get("website", "").strip() or None
        org.address = request.form.get("address", "").strip() or None
        org.industry = request.form.get("industry", "").strip() or None
        db.session.commit()
        flash("Organization settings saved.", "success")
    return render_template("settings/organization.html", title="Organization Settings", org=org)
