from flask import render_template, redirect, url_for, flash, send_file, request
from flask_login import login_required, current_user
from ...services.report_service import ReportService
from ...services.dashboard_service import DashboardService
import io
from . import reports_bp

report_service = ReportService()
dashboard_service = DashboardService()


@reports_bp.route("/")
@login_required
def index():
    org_id = current_user.organization_id
    kpis = dashboard_service.get_kpis(org_id)
    lead_status = dashboard_service.get_lead_status_chart(org_id)
    deal_stages = dashboard_service.get_deal_stage_summary(org_id)
    return render_template("reports/index.html", title="Reports", kpis=kpis,
                           lead_status=lead_status, deal_stages=deal_stages)


@reports_bp.route("/leads/csv")
@login_required
def leads_csv():
    org_id = current_user.organization_id
    data = report_service.leads_to_csv(org_id)
    return send_file(io.BytesIO(data), mimetype="text/csv",
                     as_attachment=True, download_name="leads_export.csv")


@reports_bp.route("/customers/csv")
@login_required
def customers_csv():
    org_id = current_user.organization_id
    data = report_service.customers_to_csv(org_id)
    return send_file(io.BytesIO(data), mimetype="text/csv",
                     as_attachment=True, download_name="customers_export.csv")


@reports_bp.route("/deals/csv")
@login_required
def deals_csv():
    org_id = current_user.organization_id
    data = report_service.deals_to_csv(org_id)
    return send_file(io.BytesIO(data), mimetype="text/csv",
                     as_attachment=True, download_name="deals_export.csv")


@reports_bp.route("/leads/excel")
@login_required
def leads_excel():
    org_id = current_user.organization_id
    data = report_service.leads_to_excel(org_id)
    return send_file(io.BytesIO(data),
                     mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                     as_attachment=True, download_name="leads_export.xlsx")


@reports_bp.route("/deals/excel")
@login_required
def deals_excel():
    org_id = current_user.organization_id
    data = report_service.deals_to_excel(org_id)
    return send_file(io.BytesIO(data),
                     mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                     as_attachment=True, download_name="deals_export.xlsx")


@reports_bp.route("/summary/pdf")
@login_required
def summary_pdf():
    org_id = current_user.organization_id
    kpis = dashboard_service.get_kpis(org_id)
    data = report_service.summary_to_pdf(org_id, kpis)
    return send_file(io.BytesIO(data), mimetype="application/pdf",
                     as_attachment=True, download_name="crm_summary_report.pdf")
