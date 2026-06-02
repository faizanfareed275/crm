from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from ...forms import TaskForm
from ...services.task_service import TaskService
from ...services.user_service import UserService
from ...services.lead_service import LeadService
from ...services.customer_service import CustomerService
from ...services.deal_service import DealService
from ...models.task import TaskStatus, TaskPriority
from . import tasks_bp

task_service = TaskService()
user_service = UserService()
lead_service = LeadService()
customer_service = CustomerService()
deal_service = DealService()


def populate_task_form(form, org_id):
    agents = user_service.get_agents(org_id)
    leads = lead_service.get_all(org_id)
    customers = customer_service.get_all(org_id)
    deals_list = deal_service.get_all(org_id)
    form.assigned_to_id.choices = [(0, "— Unassigned —")] + [(a.id, a.full_name) for a in agents]
    form.related_lead_id.choices = [(0, "— None —")] + [(l.id, l.full_name) for l in leads]
    form.related_customer_id.choices = [(0, "— None —")] + [(c.id, c.full_name) for c in customers]
    form.related_deal_id.choices = [(0, "— None —")] + [(d.id, d.title) for d in deals_list]


@tasks_bp.route("/")
@login_required
def index():
    org_id = current_user.organization_id
    page = request.args.get("page", 1, type=int)
    search = request.args.get("q", "")
    status_filter = request.args.get("status", "")
    priority_filter = request.args.get("priority", "")
    assigned_filter = request.args.get("assigned_to", 0, type=int)
    pagination = task_service.get_paginated(
        org_id, page, 20,
        search=search or None,
        status=status_filter or None,
        priority=priority_filter or None,
        assigned_to=assigned_filter or None,
    )
    agents = user_service.get_agents(org_id)
    statuses = [(s.value, s.value.replace("_", " ").title()) for s in TaskStatus]
    priorities = [(p.value, p.value.title()) for p in TaskPriority]
    return render_template("tasks/index.html", title="Tasks", pagination=pagination,
                           agents=agents, statuses=statuses, priorities=priorities,
                           search=search, status_filter=status_filter,
                           priority_filter=priority_filter, assigned_filter=assigned_filter)


@tasks_bp.route("/new", methods=["GET", "POST"])
@login_required
def create():
    form = TaskForm()
    org_id = current_user.organization_id
    populate_task_form(form, org_id)
    if form.validate_on_submit():
        task_service.create(
            org_id=org_id, user_id=current_user.id,
            title=form.title.data,
            description=form.description.data,
            assigned_to_id=form.assigned_to_id.data or None,
            status=form.status.data,
            priority=form.priority.data,
            due_date=form.due_date.data,
            related_lead_id=form.related_lead_id.data or None,
            related_customer_id=form.related_customer_id.data or None,
            related_deal_id=form.related_deal_id.data or None,
        )
        flash("Task created.", "success")
        return redirect(url_for("tasks.index"))
    return render_template("tasks/form.html", form=form, title="New Task", action="Create")


@tasks_bp.route("/<int:task_id>/edit", methods=["GET", "POST"])
@login_required
def edit(task_id):
    org_id = current_user.organization_id
    task = task_service.get_by_id(org_id, task_id)
    if not task:
        flash("Task not found.", "warning")
        return redirect(url_for("tasks.index"))
    form = TaskForm(obj=task)
    populate_task_form(form, org_id)
    form.status.data = task.status.value
    form.priority.data = task.priority.value
    if form.validate_on_submit():
        task_service.update(
            task, current_user.id,
            title=form.title.data, description=form.description.data,
            assigned_to_id=form.assigned_to_id.data or None,
            status=form.status.data, priority=form.priority.data,
            due_date=form.due_date.data,
            related_lead_id=form.related_lead_id.data or None,
            related_customer_id=form.related_customer_id.data or None,
            related_deal_id=form.related_deal_id.data or None,
        )
        flash("Task updated.", "success")
        return redirect(url_for("tasks.index"))
    return render_template("tasks/form.html", form=form, title="Edit Task", task=task, action="Update")


@tasks_bp.route("/<int:task_id>/complete", methods=["POST"])
@login_required
def complete(task_id):
    org_id = current_user.organization_id
    task = task_service.get_by_id(org_id, task_id)
    if task:
        task_service.update(task, current_user.id, status="completed")
        flash("Task marked as complete.", "success")
    return redirect(url_for("tasks.index"))


@tasks_bp.route("/<int:task_id>/delete", methods=["POST"])
@login_required
def delete(task_id):
    org_id = current_user.organization_id
    task = task_service.get_by_id(org_id, task_id)
    if task:
        task_service.delete(task, current_user.id)
        flash("Task deleted.", "info")
    return redirect(url_for("tasks.index"))
