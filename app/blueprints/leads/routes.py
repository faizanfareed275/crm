from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from ...forms import LeadForm, NoteForm
from ...services.lead_service import LeadService
from ...services.user_service import UserService
from ...models.lead import LeadStatus, LeadSource
from ...repositories.note_repository import NoteRepository
from ...repositories.activity_repository import ActivityRepository
from . import leads_bp

lead_service = LeadService()
user_service = UserService()
note_repo = NoteRepository()
activity_repo = ActivityRepository()


@leads_bp.route("/")
@login_required
def index():
    org_id = current_user.organization_id
    page = request.args.get("page", 1, type=int)
    search = request.args.get("q", "")
    status_filter = request.args.get("status", "")
    assigned_filter = request.args.get("assigned_to", 0, type=int)
    pagination = lead_service.get_paginated(
        org_id, page, 20,
        search=search or None,
        status=status_filter or None,
        assigned_to=assigned_filter or None,
    )
    agents = user_service.get_agents(org_id)
    statuses = [(s.value, s.value.replace("_", " ").title()) for s in LeadStatus]
    return render_template("leads/index.html", title="Leads", pagination=pagination,
                           agents=agents, statuses=statuses, search=search,
                           status_filter=status_filter, assigned_filter=assigned_filter)


@leads_bp.route("/new", methods=["GET", "POST"])
@login_required
def create():
    form = LeadForm()
    org_id = current_user.organization_id
    agents = user_service.get_agents(org_id)
    form.assigned_to_id.choices = [(0, "— Unassigned —")] + [(a.id, a.full_name) for a in agents]
    if form.validate_on_submit():
        lead_service.create(
            org_id=org_id, user_id=current_user.id,
            first_name=form.first_name.data, last_name=form.last_name.data,
            email=form.email.data or None, phone=form.phone.data or None,
            company=form.company.data or None, job_title=form.job_title.data or None,
            source=form.source.data, status=form.status.data,
            assigned_to_id=form.assigned_to_id.data or None,
            estimated_value=form.estimated_value.data,
            notes=form.notes.data,
        )
        flash("Lead created.", "success")
        return redirect(url_for("leads.index"))
    return render_template("leads/form.html", form=form, title="New Lead", action="Create")


@leads_bp.route("/<int:lead_id>")
@login_required
def detail(lead_id):
    org_id = current_user.organization_id
    lead = lead_service.get_by_id(org_id, lead_id)
    if not lead:
        flash("Lead not found.", "warning")
        return redirect(url_for("leads.index"))
    notes = note_repo.get_by_lead(org_id, lead_id)
    activities = activity_repo.get_recent_by_org(org_id, 10)
    note_form = NoteForm()
    return render_template("leads/detail.html", lead=lead, notes=notes,
                           activities=activities, note_form=note_form, title=lead.full_name)


@leads_bp.route("/<int:lead_id>/edit", methods=["GET", "POST"])
@login_required
def edit(lead_id):
    org_id = current_user.organization_id
    lead = lead_service.get_by_id(org_id, lead_id)
    if not lead:
        flash("Lead not found.", "warning")
        return redirect(url_for("leads.index"))
    agents = user_service.get_agents(org_id)
    form = LeadForm(obj=lead)
    form.assigned_to_id.choices = [(0, "— Unassigned —")] + [(a.id, a.full_name) for a in agents]
    form.source.data = lead.source.value if lead.source else "other"
    form.status.data = lead.status.value
    if form.validate_on_submit():
        lead_service.update(
            lead, current_user.id,
            first_name=form.first_name.data, last_name=form.last_name.data,
            email=form.email.data or None, phone=form.phone.data or None,
            company=form.company.data or None, job_title=form.job_title.data or None,
            source=form.source.data, status=form.status.data,
            assigned_to_id=form.assigned_to_id.data or None,
            estimated_value=form.estimated_value.data,
        )
        flash("Lead updated.", "success")
        return redirect(url_for("leads.detail", lead_id=lead.id))
    return render_template("leads/form.html", form=form, title="Edit Lead", lead=lead, action="Update")


@leads_bp.route("/<int:lead_id>/delete", methods=["POST"])
@login_required
def delete(lead_id):
    org_id = current_user.organization_id
    lead = lead_service.get_by_id(org_id, lead_id)
    if lead:
        lead_service.delete(lead, current_user.id)
        flash("Lead deleted.", "info")
    return redirect(url_for("leads.index"))


@leads_bp.route("/<int:lead_id>/convert", methods=["POST"])
@login_required
def convert(lead_id):
    org_id = current_user.organization_id
    lead = lead_service.get_by_id(org_id, lead_id)
    if lead:
        customer = lead_service.convert_to_customer(lead, current_user.id)
        flash(f"Lead converted to customer: {customer.full_name}", "success")
        return redirect(url_for("customers.detail", customer_id=customer.id))
    flash("Lead not found.", "warning")
    return redirect(url_for("leads.index"))


@leads_bp.route("/<int:lead_id>/notes", methods=["POST"])
@login_required
def add_note(lead_id):
    org_id = current_user.organization_id
    lead = lead_service.get_by_id(org_id, lead_id)
    if not lead:
        flash("Lead not found.", "warning")
        return redirect(url_for("leads.index"))
    form = NoteForm()
    if form.validate_on_submit():
        from ...models.note import Note
        from ...extensions import db
        note = Note(
            organization_id=org_id,
            lead_id=lead_id,
            content=form.content.data,
            created_by_id=current_user.id,
        )
        db.session.add(note)
        db.session.commit()
        flash("Note added.", "success")
    return redirect(url_for("leads.detail", lead_id=lead_id))
