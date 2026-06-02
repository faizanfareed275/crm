from flask import render_template
from flask_login import login_required, current_user
from ...services.dashboard_service import DashboardService
from . import dashboard_bp

dashboard_service = DashboardService()


@dashboard_bp.route("/")
@login_required
def index():
    org_id = current_user.organization_id
    if current_user.is_super_admin:
        from ...services.organization_service import OrganizationService
        org_service = OrganizationService()
        orgs = org_service.get_all_active()
        return render_template("dashboard/super_admin.html", title="Super Admin Dashboard", orgs=orgs)

    kpis = dashboard_service.get_kpis(org_id)
    lead_status_chart = dashboard_service.get_lead_status_chart(org_id)
    deal_stage_summary = dashboard_service.get_deal_stage_summary(org_id)
    recent_activity = dashboard_service.get_recent_activity(org_id)
    task_summary = dashboard_service.get_task_summary(org_id)
    return render_template(
        "dashboard/index.html",
        title="Dashboard",
        kpis=kpis,
        lead_status_chart=lead_status_chart,
        deal_stage_summary=deal_stage_summary,
        recent_activity=recent_activity,
        task_summary=task_summary,
    )
