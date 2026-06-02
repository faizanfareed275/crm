from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from ...forms import OrganizationForm
from ...services.organization_service import OrganizationService
from ...middleware.tenant import require_role
from . import organizations_bp

org_service = OrganizationService()


def super_admin_required(f):
    from functools import wraps
    from flask import abort
    @wraps(f)
    @login_required
    def decorated(*args, **kwargs):
        if not current_user.is_super_admin:
            abort(403)
        return f(*args, **kwargs)
    return decorated


@organizations_bp.route("/")
@super_admin_required
def index():
    page = request.args.get("page", 1, type=int)
    search = request.args.get("q", "")
    pagination = org_service.get_paginated(page, 20, search or None)
    return render_template("organizations/index.html", title="Organizations",
                           pagination=pagination, search=search)


@organizations_bp.route("/new", methods=["GET", "POST"])
@super_admin_required
def create():
    form = OrganizationForm()
    form.is_active.data = True
    if form.validate_on_submit():
        try:
            org = org_service.create(
                name=form.name.data, email=form.email.data,
                phone=form.phone.data, address=form.address.data,
                website=form.website.data, industry=form.industry.data,
                plan=form.plan.data, is_active=form.is_active.data,
                max_users=int(form.max_users.data) if form.max_users.data else 50,
            )
            flash(f"Organization '{org.name}' created.", "success")
            return redirect(url_for("organizations.index"))
        except Exception as e:
            flash(str(e), "danger")
    return render_template("organizations/form.html", form=form, title="New Organization", action="Create")


@organizations_bp.route("/<int:org_id>")
@super_admin_required
def detail(org_id):
    org = org_service.get_by_id(org_id)
    if not org:
        flash("Organization not found.", "warning")
        return redirect(url_for("organizations.index"))
    return render_template("organizations/detail.html", org=org, title=org.name)


@organizations_bp.route("/<int:org_id>/edit", methods=["GET", "POST"])
@super_admin_required
def edit(org_id):
    org = org_service.get_by_id(org_id)
    if not org:
        flash("Organization not found.", "warning")
        return redirect(url_for("organizations.index"))
    form = OrganizationForm(obj=org)
    if form.validate_on_submit():
        org_service.update(
            org, name=form.name.data, email=form.email.data,
            phone=form.phone.data, address=form.address.data,
            website=form.website.data, industry=form.industry.data,
            plan=form.plan.data, is_active=form.is_active.data,
            max_users=int(form.max_users.data) if form.max_users.data else org.max_users,
        )
        flash("Organization updated.", "success")
        return redirect(url_for("organizations.detail", org_id=org.id))
    return render_template("organizations/form.html", form=form, title="Edit Organization", org=org, action="Update")


@organizations_bp.route("/<int:org_id>/toggle", methods=["POST"])
@super_admin_required
def toggle(org_id):
    org = org_service.get_by_id(org_id)
    if org:
        if org.is_active:
            org_service.deactivate(org)
            flash(f"Organization '{org.name}' deactivated.", "warning")
        else:
            org_service.activate(org)
            flash(f"Organization '{org.name}' activated.", "success")
    return redirect(url_for("organizations.index"))
