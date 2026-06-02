from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from ...forms import LoginForm, RegisterForm, ForgotPasswordForm, ResetPasswordForm, ChangePasswordForm
from ...services.auth_service import AuthService
from ...extensions import limiter
from . import auth_bp

auth_service = AuthService()


@auth_bp.route("/login", methods=["GET", "POST"])
@limiter.limit("20 per minute")
def login():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard.index"))
    form = LoginForm()
    if form.validate_on_submit():
        user, error = auth_service.authenticate(form.email.data, form.password.data, form.remember_me.data)
        if user:
            next_page = request.args.get("next")
            flash(f"Welcome back, {user.first_name}!", "success")
            return redirect(next_page or url_for("dashboard.index"))
        flash(error, "danger")
    return render_template("auth/login.html", form=form, title="Sign In")


@auth_bp.route("/logout")
@login_required
def logout():
    auth_service.logout()
    flash("You have been logged out.", "info")
    return redirect(url_for("auth.login"))


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    from ...extensions import db
    from ...models.user import User
    has_superadmin = db.session.execute(db.select(User).limit(1)).scalar_one_or_none() is not None
    if has_superadmin:
        flash("Registration is closed.", "warning")
        return redirect(url_for("auth.login"))
    form = RegisterForm()
    if form.validate_on_submit():
        try:
            auth_service.register_super_admin(
                form.first_name.data, form.last_name.data,
                form.email.data, form.password.data
            )
            flash("Super Admin account created. Please log in.", "success")
            return redirect(url_for("auth.login"))
        except ValueError as e:
            flash(str(e), "danger")
    return render_template("auth/register.html", form=form, title="Create Account")


@auth_bp.route("/forgot-password", methods=["GET", "POST"])
@limiter.limit("5 per minute")
def forgot_password():
    form = ForgotPasswordForm()
    if form.validate_on_submit():
        token = auth_service.generate_password_reset_token(form.email.data)
        if token:
            reset_url = url_for("auth.reset_password", token=token, _external=True)
            flash(f"Password reset link: {reset_url}", "info")
        else:
            flash("If that email is registered, you will receive a reset link.", "info")
        return redirect(url_for("auth.login"))
    return render_template("auth/forgot_password.html", form=form, title="Forgot Password")


@auth_bp.route("/reset-password/<token>", methods=["GET", "POST"])
def reset_password(token):
    form = ResetPasswordForm()
    if form.validate_on_submit():
        if auth_service.reset_password(token, form.password.data):
            flash("Password reset successful. Please log in.", "success")
            return redirect(url_for("auth.login"))
        flash("Invalid or expired reset link.", "danger")
    return render_template("auth/reset_password.html", form=form, title="Reset Password", token=token)


@auth_bp.route("/change-password", methods=["GET", "POST"])
@login_required
def change_password():
    form = ChangePasswordForm()
    if form.validate_on_submit():
        if auth_service.change_password(current_user, form.old_password.data, form.new_password.data):
            flash("Password changed successfully.", "success")
            return redirect(url_for("dashboard.index"))
        flash("Current password is incorrect.", "danger")
    return render_template("auth/change_password.html", form=form, title="Change Password")
