import os
from app import create_app
from app.extensions import db
from app.models import (Organization, User, Lead, Customer, Deal, Task, Note, ActivityLog)

app = create_app(os.environ.get("FLASK_ENV", "development"))


@app.cli.command("init-db")
def init_db():
    with app.app_context():
        db.create_all()
        print("Database tables created.")


@app.cli.command("seed-db")
def seed_db():
    """Seed the database with demo data."""
    with app.app_context():
        from app.extensions import bcrypt
        from app.models.user import UserRole
        from app.models.lead import LeadStatus, LeadSource
        from app.models.deal import DealStage
        from app.models.task import TaskStatus, TaskPriority
        import random
        from datetime import datetime, timezone, timedelta

        # Check if already seeded
        if db.session.execute(db.select(User).limit(1)).scalar_one_or_none():
            print("Database already has data. Skipping seed.")
            return

        # Create Super Admin
        super_admin = User(
            first_name="Super", last_name="Admin",
            email="admin@nexuscrm.com",
            password_hash=bcrypt.generate_password_hash("Admin@1234").decode("utf-8"),
            role=UserRole.SUPER_ADMIN, is_active=True,
        )
        db.session.add(super_admin)

        # Create demo organization
        org = Organization(name="Acme Corp", slug="acme-corp", email="info@acme.com",
                           phone="+1-555-0100", industry="Technology", plan="professional",
                           is_active=True, max_users=50)
        db.session.add(org)
        db.session.flush()

        # Org admin
        org_admin = User(
            organization_id=org.id, first_name="Alice", last_name="Johnson",
            email="alice@acme.com",
            password_hash=bcrypt.generate_password_hash("Password@1234").decode("utf-8"),
            role=UserRole.ORG_ADMIN, is_active=True,
        )
        # Sales manager
        manager = User(
            organization_id=org.id, first_name="Bob", last_name="Smith",
            email="bob@acme.com",
            password_hash=bcrypt.generate_password_hash("Password@1234").decode("utf-8"),
            role=UserRole.SALES_MANAGER, is_active=True,
        )
        # Sales agent
        agent = User(
            organization_id=org.id, first_name="Carol", last_name="Davis",
            email="carol@acme.com",
            password_hash=bcrypt.generate_password_hash("Password@1234").decode("utf-8"),
            role=UserRole.SALES_AGENT, is_active=True,
        )
        db.session.add_all([org_admin, manager, agent])
        db.session.flush()

        # Leads
        lead_data = [
            ("John", "Williams", "john.williams@gmail.com", "SaaS Corp", LeadStatus.NEW, LeadSource.WEBSITE, agent.id, 15000),
            ("Sarah", "Brown", "sarah.b@startup.io", "Startup IO", LeadStatus.CONTACTED, LeadSource.REFERRAL, manager.id, 25000),
            ("Mike", "Jones", "mike.j@enterprise.com", "Enterprise Ltd", LeadStatus.QUALIFIED, LeadSource.COLD_CALL, agent.id, 50000),
            ("Emma", "Wilson", "emma@techco.com", "TechCo", LeadStatus.NEW, LeadSource.SOCIAL_MEDIA, agent.id, 8000),
            ("David", "Taylor", "david.t@agency.com", "Digital Agency", LeadStatus.UNQUALIFIED, LeadSource.EMAIL_CAMPAIGN, manager.id, 5000),
            ("Lisa", "Anderson", "lisa.a@consultfirm.com", "ConsultFirm", LeadStatus.CONTACTED, LeadSource.EVENT, agent.id, 30000),
        ]
        leads = []
        for fn, ln, em, co, st, src, ass, val in lead_data:
            lead = Lead(organization_id=org.id, first_name=fn, last_name=ln,
                        email=em, company=co, status=st, source=src,
                        assigned_to_id=ass, estimated_value=val)
            db.session.add(lead)
            leads.append(lead)
        db.session.flush()

        # Customers
        customer_data = [
            ("Robert", "Martinez", "robert.m@bigclient.com", "+1-555-0200", "Big Client Inc", "CTO", agent.id),
            ("Jennifer", "Garcia", "jennifer.g@midmarket.com", "+1-555-0201", "MidMarket Co", "CEO", manager.id),
            ("William", "Lee", "william.l@growth.co", "+1-555-0202", "Growth Co", "VP Sales", agent.id),
        ]
        customers = []
        for fn, ln, em, ph, co, jt, ass in customer_data:
            customer = Customer(organization_id=org.id, first_name=fn, last_name=ln,
                                email=em, phone=ph, company=co, job_title=jt,
                                assigned_to_id=ass, is_active=True, total_revenue=random.randint(10000, 150000))
            db.session.add(customer)
            customers.append(customer)
        db.session.flush()

        # Deals
        deal_data = [
            ("Enterprise License Q1", customers[0].id, DealStage.NEGOTIATION, 75000, 80, agent.id),
            ("Annual Subscription", customers[1].id, DealStage.PROPOSAL, 36000, 60, manager.id),
            ("Consulting Package", customers[2].id, DealStage.CLOSED_WON, 28000, 100, agent.id),
            ("Support Contract", customers[0].id, DealStage.QUALIFICATION, 15000, 40, manager.id),
            ("Expansion Deal", customers[1].id, DealStage.CLOSED_LOST, 45000, 0, agent.id),
        ]
        for title, cid, stage, value, prob, ass in deal_data:
            deal = Deal(organization_id=org.id, title=title, customer_id=cid,
                        stage=stage, value=value, probability=prob, assigned_to_id=ass,
                        expected_close_date=(datetime.now(timezone.utc) + timedelta(days=random.randint(7, 60))).date())
            db.session.add(deal)
        db.session.flush()

        # Tasks
        task_data = [
            ("Follow up with John Williams", TaskStatus.PENDING, TaskPriority.HIGH, agent.id),
            ("Send proposal to Sarah Brown", TaskStatus.IN_PROGRESS, TaskPriority.URGENT, manager.id),
            ("Demo call with Enterprise Ltd", TaskStatus.PENDING, TaskPriority.HIGH, agent.id),
            ("Contract review", TaskStatus.COMPLETED, TaskPriority.MEDIUM, manager.id),
            ("Q1 pipeline review meeting", TaskStatus.PENDING, TaskPriority.MEDIUM, org_admin.id),
        ]
        for title, status, priority, ass in task_data:
            task = Task(organization_id=org.id, title=title, status=status, priority=priority,
                        assigned_to_id=ass,
                        due_date=datetime.now(timezone.utc) + timedelta(days=random.randint(1, 14)))
            db.session.add(task)

        db.session.commit()
        print("✓ Demo data seeded successfully!")
        print("  Super Admin: admin@nexuscrm.com / Admin@1234")
        print("  Org Admin:   alice@acme.com / Password@1234")
        print("  Manager:     bob@acme.com / Password@1234")
        print("  Agent:       carol@acme.com / Password@1234")


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
