from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from ...forms import CustomerForm, NoteForm
from ...services.customer_service import CustomerService
from ...services.user_service import UserService
from ...repositories.note_repository import NoteRepository
from . import customers_bp

customer_service = CustomerService()
user_service = UserService()
note_repo = NoteRepository()


@customers_bp.route("/")
@login_required
def index():
    org_id = current_user.organization_id
    page = request.args.get("page", 1, type=int)
    search = request.args.get("q", "")
    assigned_filter = request.args.get("assigned_to", 0, type=int)
    pagination = customer_service.get_paginated(
        org_id, page, 20,
        search=search or None,
        assigned_to=assigned_filter or None,
    )
    agents = user_service.get_agents(org_id)
    return render_template("customers/index.html", title="Customers", pagination=pagination,
                           agents=agents, search=search, assigned_filter=assigned_filter)


@customers_bp.route("/new", methods=["GET", "POST"])
@login_required
def create():
    form = CustomerForm()
    org_id = current_user.organization_id
    agents = user_service.get_agents(org_id)
    form.assigned_to_id.choices = [(0, "— Unassigned —")] + [(a.id, a.full_name) for a in agents]
    form.is_active.data = True
    if form.validate_on_submit():
        customer_service.create(
            org_id=org_id, user_id=current_user.id,
            first_name=form.first_name.data, last_name=form.last_name.data,
            email=form.email.data or None, phone=form.phone.data or None,
            company=form.company.data or None, job_title=form.job_title.data or None,
            address=form.address.data or None, website=form.website.data or None,
            tags=form.tags.data or None,
            assigned_to_id=form.assigned_to_id.data or None,
            is_active=form.is_active.data,
        )
        flash("Customer created.", "success")
        return redirect(url_for("customers.index"))
    return render_template("customers/form.html", form=form, title="New Customer", action="Create")


@customers_bp.route("/<int:customer_id>")
@login_required
def detail(customer_id):
    org_id = current_user.organization_id
    customer = customer_service.get_by_id(org_id, customer_id)
    if not customer:
        flash("Customer not found.", "warning")
        return redirect(url_for("customers.index"))
    notes = note_repo.get_by_customer(org_id, customer_id)
    note_form = NoteForm()
    return render_template("customers/detail.html", customer=customer, notes=notes,
                           note_form=note_form, title=customer.full_name)


@customers_bp.route("/<int:customer_id>/edit", methods=["GET", "POST"])
@login_required
def edit(customer_id):
    org_id = current_user.organization_id
    customer = customer_service.get_by_id(org_id, customer_id)
    if not customer:
        flash("Customer not found.", "warning")
        return redirect(url_for("customers.index"))
    agents = user_service.get_agents(org_id)
    form = CustomerForm(obj=customer)
    form.assigned_to_id.choices = [(0, "— Unassigned —")] + [(a.id, a.full_name) for a in agents]
    if form.validate_on_submit():
        customer_service.update(
            customer, current_user.id,
            first_name=form.first_name.data, last_name=form.last_name.data,
            email=form.email.data or None, phone=form.phone.data or None,
            company=form.company.data or None, job_title=form.job_title.data or None,
            address=form.address.data or None, website=form.website.data or None,
            tags=form.tags.data or None,
            assigned_to_id=form.assigned_to_id.data or None,
            is_active=form.is_active.data,
        )
        flash("Customer updated.", "success")
        return redirect(url_for("customers.detail", customer_id=customer.id))
    return render_template("customers/form.html", form=form, title="Edit Customer",
                           customer=customer, action="Update")


@customers_bp.route("/<int:customer_id>/delete", methods=["POST"])
@login_required
def delete(customer_id):
    org_id = current_user.organization_id
    customer = customer_service.get_by_id(org_id, customer_id)
    if customer:
        customer_service.delete(customer, current_user.id)
        flash("Customer deleted.", "info")
    return redirect(url_for("customers.index"))


@customers_bp.route("/<int:customer_id>/notes", methods=["POST"])
@login_required
def add_note(customer_id):
    org_id = current_user.organization_id
    customer = customer_service.get_by_id(org_id, customer_id)
    if not customer:
        return redirect(url_for("customers.index"))
    form = NoteForm()
    if form.validate_on_submit():
        from ...models.note import Note
        from ...extensions import db
        note = Note(organization_id=org_id, customer_id=customer_id,
                    content=form.content.data, created_by_id=current_user.id)
        db.session.add(note)
        db.session.commit()
        flash("Note added.", "success")
    return redirect(url_for("customers.detail", customer_id=customer_id))
