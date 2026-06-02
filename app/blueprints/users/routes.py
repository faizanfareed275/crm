from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from ...forms import UserCreateForm, UserEditForm
from ...services.user_service import UserService
from ...models.user import UserRole
from . import users_bp

user_service = UserService()


def admin_required(f):
    from functools import wraps
    from flask import abort
    @wraps(f)
    @login_required
    def decorated(*args, **kwargs):
        if not current_user.is_org_admin:
            abort(403)
        return f(*args, **kwargs)
    return decorated


def get_org_id():
    return current_user.organization_id


@users_bp.route("/")
@admin_required
def index():
    org_id = get_org_id()
    page = request.args.get("page", 1, type=int)
    search = request.args.get("q", "")
    role_filter = request.args.get("role", "")
    pagination = user_service.get_paginated(org_id, page, 20, search or None, role_filter or None)
    roles = [(r.value, r.value.replace("_", " ").title()) for r in UserRole if r != UserRole.SUPER_ADMIN]
    return render_template("users/index.html", title="Users", pagination=pagination,
                           search=search, role_filter=role_filter, roles=roles)


@users_bp.route("/new", methods=["GET", "POST"])
@admin_required
def create():
    form = UserCreateForm()
    if form.validate_on_submit():
        try:
            user_service.create_user(
                org_id=get_org_id(),
                first_name=form.first_name.data,
                last_name=form.last_name.data,
                email=form.email.data,
                password=form.password.data,
                role=UserRole(form.role.data),
                phone=form.phone.data or None,
            )
            flash("User created successfully.", "success")
            return redirect(url_for("users.index"))
        except ValueError as e:
            flash(str(e), "danger")
    return render_template("users/form.html", form=form, title="New User", action="Create")


@users_bp.route("/<int:user_id>/edit", methods=["GET", "POST"])
@admin_required
def edit(user_id):
    from ...repositories.user_repository import UserRepository
    user_repo = UserRepository()
    user = user_repo.get_by_id(user_id)
    if not user or (user.organization_id != get_org_id() and not current_user.is_super_admin):
        flash("User not found.", "warning")
        return redirect(url_for("users.index"))
    form = UserEditForm(obj=user)
    form.role.data = user.role.value
    if form.validate_on_submit():
        user_service.update_user(
            user,
            first_name=form.first_name.data,
            last_name=form.last_name.data,
            phone=form.phone.data,
            role=UserRole(form.role.data),
            is_active=form.is_active.data,
        )
        flash("User updated.", "success")
        return redirect(url_for("users.index"))
    return render_template("users/form.html", form=form, title="Edit User", user=user, action="Update")


@users_bp.route("/<int:user_id>/toggle", methods=["POST"])
@admin_required
def toggle(user_id):
    from ...repositories.user_repository import UserRepository
    user_repo = UserRepository()
    user = user_repo.get_by_id(user_id)
    if user and (user.organization_id == get_org_id() or current_user.is_super_admin):
        if user.is_active:
            user_service.deactivate(user)
            flash(f"{user.full_name} deactivated.", "warning")
        else:
            user_service.activate(user)
            flash(f"{user.full_name} activated.", "success")
    return redirect(url_for("users.index"))
