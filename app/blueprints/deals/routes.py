from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from ...forms import DealForm, NoteForm
from ...services.deal_service import DealService
from ...services.customer_service import CustomerService
from ...services.user_service import UserService
from ...repositories.note_repository import NoteRepository
from ...models.deal import DealStage
from . import deals_bp

deal_service = DealService()
customer_service = CustomerService()
user_service = UserService()
note_repo = NoteRepository()


@deals_bp.route("/")
@login_required
def index():
    org_id = current_user.organization_id
    page = request.args.get("page", 1, type=int)
    search = request.args.get("q", "")
    stage_filter = request.args.get("stage", "")
    assigned_filter = request.args.get("assigned_to", 0, type=int)
    pagination = deal_service.get_paginated(
        org_id, page, 20,
        search=search or None,
        stage=stage_filter or None,
        assigned_to=assigned_filter or None,
    )
    agents = user_service.get_agents(org_id)
    stages = [(s.value, s.value.replace("_", " ").title()) for s in DealStage]
    return render_template("deals/index.html", title="Deals", pagination=pagination,
                           agents=agents, stages=stages, search=search,
                           stage_filter=stage_filter, assigned_filter=assigned_filter)


@deals_bp.route("/pipeline")
@login_required
def pipeline():
    org_id = current_user.organization_id
    pipeline_deals = deal_service.get_pipeline(org_id)
    stage_summary = deal_service.get_stage_summary(org_id)
    from collections import defaultdict
    by_stage = defaultdict(list)
    for deal in pipeline_deals:
        by_stage[deal.stage.value].append(deal)
    stages = [s for s in DealStage if s not in (DealStage.CLOSED_WON, DealStage.CLOSED_LOST)]
    return render_template("deals/pipeline.html", title="Deal Pipeline",
                           by_stage=by_stage, stages=stages, stage_summary=stage_summary)


@deals_bp.route("/new", methods=["GET", "POST"])
@login_required
def create():
    form = DealForm()
    org_id = current_user.organization_id
    customers = customer_service.get_all(org_id)
    agents = user_service.get_agents(org_id)
    form.customer_id.choices = [(c.id, c.full_name + (" — " + c.company if c.company else "")) for c in customers]
    form.assigned_to_id.choices = [(0, "— Unassigned —")] + [(a.id, a.full_name) for a in agents]
    if form.validate_on_submit():
        deal_service.create(
            org_id=org_id, user_id=current_user.id,
            title=form.title.data,
            customer_id=form.customer_id.data,
            assigned_to_id=form.assigned_to_id.data or None,
            stage=form.stage.data,
            value=form.value.data,
            probability=form.probability.data or 0,
            expected_close_date=form.expected_close_date.data,
            description=form.description.data,
        )
        flash("Deal created.", "success")
        return redirect(url_for("deals.index"))
    return render_template("deals/form.html", form=form, title="New Deal", action="Create")


@deals_bp.route("/<int:deal_id>")
@login_required
def detail(deal_id):
    org_id = current_user.organization_id
    deal = deal_service.get_by_id(org_id, deal_id)
    if not deal:
        flash("Deal not found.", "warning")
        return redirect(url_for("deals.index"))
    notes = note_repo.get_by_deal(org_id, deal_id)
    note_form = NoteForm()
    return render_template("deals/detail.html", deal=deal, notes=notes,
                           note_form=note_form, title=deal.title)


@deals_bp.route("/<int:deal_id>/edit", methods=["GET", "POST"])
@login_required
def edit(deal_id):
    org_id = current_user.organization_id
    deal = deal_service.get_by_id(org_id, deal_id)
    if not deal:
        flash("Deal not found.", "warning")
        return redirect(url_for("deals.index"))
    customers = customer_service.get_all(org_id)
    agents = user_service.get_agents(org_id)
    form = DealForm(obj=deal)
    form.customer_id.choices = [(c.id, c.full_name + (" — " + c.company if c.company else "")) for c in customers]
    form.assigned_to_id.choices = [(0, "— Unassigned —")] + [(a.id, a.full_name) for a in agents]
    form.stage.data = deal.stage.value
    if form.validate_on_submit():
        deal_service.update(
            deal, current_user.id,
            title=form.title.data,
            customer_id=form.customer_id.data,
            assigned_to_id=form.assigned_to_id.data or None,
            stage=form.stage.data,
            value=form.value.data,
            probability=form.probability.data or 0,
            expected_close_date=form.expected_close_date.data,
            description=form.description.data,
        )
        flash("Deal updated.", "success")
        return redirect(url_for("deals.detail", deal_id=deal.id))
    return render_template("deals/form.html", form=form, title="Edit Deal", deal=deal, action="Update")


@deals_bp.route("/<int:deal_id>/delete", methods=["POST"])
@login_required
def delete(deal_id):
    org_id = current_user.organization_id
    deal = deal_service.get_by_id(org_id, deal_id)
    if deal:
        deal_service.delete(deal, current_user.id)
        flash("Deal deleted.", "info")
    return redirect(url_for("deals.index"))


@deals_bp.route("/<int:deal_id>/notes", methods=["POST"])
@login_required
def add_note(deal_id):
    org_id = current_user.organization_id
    deal = deal_service.get_by_id(org_id, deal_id)
    if not deal:
        return redirect(url_for("deals.index"))
    form = NoteForm()
    if form.validate_on_submit():
        from ...models.note import Note
        from ...extensions import db
        note = Note(organization_id=org_id, deal_id=deal_id,
                    content=form.content.data, created_by_id=current_user.id)
        db.session.add(note)
        db.session.commit()
        flash("Note added.", "success")
    return redirect(url_for("deals.detail", deal_id=deal_id))
