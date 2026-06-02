import io
import csv
from datetime import datetime
from ..repositories.lead_repository import LeadRepository
from ..repositories.customer_repository import CustomerRepository
from ..repositories.deal_repository import DealRepository


class ReportService:
    def __init__(self):
        self.lead_repo = LeadRepository()
        self.customer_repo = CustomerRepository()
        self.deal_repo = DealRepository()

    def leads_to_csv(self, org_id: int) -> bytes:
        leads = self.lead_repo.get_all_for_org(org_id)
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["ID", "First Name", "Last Name", "Email", "Phone", "Company",
                         "Job Title", "Source", "Status", "Assigned To", "Estimated Value", "Created At"])
        for lead in leads:
            writer.writerow([
                lead.id, lead.first_name, lead.last_name, lead.email or "",
                lead.phone or "", lead.company or "", lead.job_title or "",
                lead.source.value if lead.source else "", lead.status.value,
                lead.assigned_to.full_name if lead.assigned_to else "",
                str(lead.estimated_value or ""),
                lead.created_at.strftime("%Y-%m-%d %H:%M") if lead.created_at else "",
            ])
        return output.getvalue().encode("utf-8")

    def customers_to_csv(self, org_id: int) -> bytes:
        customers = self.customer_repo.get_all_for_org(org_id)
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["ID", "First Name", "Last Name", "Email", "Phone", "Company",
                         "Job Title", "Assigned To", "Total Revenue", "Created At"])
        for c in customers:
            writer.writerow([
                c.id, c.first_name, c.last_name, c.email or "", c.phone or "",
                c.company or "", c.job_title or "",
                c.assigned_to.full_name if c.assigned_to else "",
                str(c.total_revenue or "0"),
                c.created_at.strftime("%Y-%m-%d %H:%M") if c.created_at else "",
            ])
        return output.getvalue().encode("utf-8")

    def deals_to_csv(self, org_id: int) -> bytes:
        deals = self.deal_repo.get_all_for_org(org_id)
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["ID", "Title", "Customer", "Stage", "Value", "Probability",
                         "Assigned To", "Expected Close", "Created At"])
        for d in deals:
            writer.writerow([
                d.id, d.title,
                d.customer.full_name if d.customer else "",
                d.stage.value,
                str(d.value or ""),
                f"{d.probability}%",
                d.assigned_to.full_name if d.assigned_to else "",
                d.expected_close_date.strftime("%Y-%m-%d") if d.expected_close_date else "",
                d.created_at.strftime("%Y-%m-%d %H:%M") if d.created_at else "",
            ])
        return output.getvalue().encode("utf-8")

    def leads_to_excel(self, org_id: int) -> bytes:
        import openpyxl
        from openpyxl.styles import Font, PatternFill, Alignment
        leads = self.lead_repo.get_all_for_org(org_id)
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Leads"
        headers = ["ID", "First Name", "Last Name", "Email", "Phone", "Company",
                   "Source", "Status", "Assigned To", "Estimated Value", "Created At"]
        header_font = Font(bold=True, color="FFFFFF")
        header_fill = PatternFill("solid", fgColor="1e3a5f")
        for col, h in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=h)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal="center")
        for lead in leads:
            ws.append([
                lead.id, lead.first_name, lead.last_name, lead.email or "",
                lead.phone or "", lead.company or "",
                lead.source.value if lead.source else "", lead.status.value,
                lead.assigned_to.full_name if lead.assigned_to else "",
                float(lead.estimated_value) if lead.estimated_value else "",
                lead.created_at.strftime("%Y-%m-%d") if lead.created_at else "",
            ])
        for col in ws.columns:
            max_len = max(len(str(cell.value or "")) for cell in col)
            ws.column_dimensions[col[0].column_letter].width = max(12, min(max_len + 4, 40))
        buf = io.BytesIO()
        wb.save(buf)
        return buf.getvalue()

    def deals_to_excel(self, org_id: int) -> bytes:
        import openpyxl
        from openpyxl.styles import Font, PatternFill, Alignment
        deals = self.deal_repo.get_all_for_org(org_id)
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Deals"
        headers = ["ID", "Title", "Customer", "Stage", "Value", "Probability", "Assigned To", "Expected Close", "Created At"]
        header_font = Font(bold=True, color="FFFFFF")
        header_fill = PatternFill("solid", fgColor="1e3a5f")
        for col, h in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=h)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal="center")
        for d in deals:
            ws.append([
                d.id, d.title,
                d.customer.full_name if d.customer else "",
                d.stage.value, float(d.value) if d.value else "",
                d.probability,
                d.assigned_to.full_name if d.assigned_to else "",
                d.expected_close_date.strftime("%Y-%m-%d") if d.expected_close_date else "",
                d.created_at.strftime("%Y-%m-%d") if d.created_at else "",
            ])
        for col in ws.columns:
            max_len = max(len(str(cell.value or "")) for cell in col)
            ws.column_dimensions[col[0].column_letter].width = max(12, min(max_len + 4, 40))
        buf = io.BytesIO()
        wb.save(buf)
        return buf.getvalue()

    def summary_to_pdf(self, org_id: int, kpis: dict) -> bytes:
        from reportlab.lib.pagesizes import letter
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
        from reportlab.lib import colors
        from reportlab.lib.units import inch

        buf = io.BytesIO()
        doc = SimpleDocTemplate(buf, pagesize=letter, topMargin=0.75*inch, bottomMargin=0.75*inch)
        styles = getSampleStyleSheet()
        story = []

        title_style = styles["Title"]
        story.append(Paragraph("CRM Summary Report", title_style))
        story.append(Paragraph(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}", styles["Normal"]))
        story.append(Spacer(1, 0.3*inch))

        story.append(Paragraph("Key Performance Indicators", styles["Heading2"]))
        kpi_data = [
            ["Metric", "Value"],
            ["Total Leads", str(kpis.get("total_leads", 0))],
            ["Converted Leads", str(kpis.get("converted_leads", 0))],
            ["Conversion Rate", f"{kpis.get('conversion_rate', 0)}%"],
            ["Total Customers", str(kpis.get("total_customers", 0))],
            ["Open Deals", str(kpis.get("open_deals", 0))],
            ["Total Revenue (Won)", f"${kpis.get('total_revenue', 0):,.2f}"],
            ["Pending Tasks", str(kpis.get("pending_tasks", 0))],
        ]
        table = Table(kpi_data, colWidths=[3*inch, 3*inch])
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e3a5f")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.whitesmoke, colors.white]),
            ("FONTSIZE", (0, 0), (-1, -1), 11),
            ("PADDING", (0, 0), (-1, -1), 8),
        ]))
        story.append(table)
        doc.build(story)
        return buf.getvalue()
