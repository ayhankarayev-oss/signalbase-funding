from sqlalchemy.orm import Session
from core.database import engine, SessionLocal
from models import models

def seed_data():
    models.Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    
    # Check if we already have data
    if db.query(models.Company).count() > 0:
        print("Data already seeded.")
        return

    # Create mock companies
    companies = [
        models.Company(name="Stripe", website="https://stripe.com", description="Payment Rails", sub_sector="Payments"),
        models.Company(name="Plaid", website="https://plaid.com", description="Banking API", sub_sector="Data Aggregation"),
        models.Company(name="Chainalysis", website="https://chainalysis.com", description="Crypto investigations", sub_sector="KYC/AML"),
        models.Company(name="Fireblocks", website="https://fireblocks.com", description="Digital asset custody", sub_sector="Ledgering")
    ]
    db.add_all(companies)
    db.commit()

    # Create mock signals
    signals = [
        models.Signal(company_id=1, signal_type="funding", source="sec_form_d", content="Raised $100M Series E"),
        models.Signal(company_id=1, signal_type="hiring", source="apify", content="15 new engineering roles opened"),
        models.Signal(company_id=2, signal_type="funding", source="sec_form_d", content="Raised $50M Series C"),
        models.Signal(company_id=3, signal_type="hiring", source="apify", content="Surge in compliance positions"),
        models.Signal(company_id=4, signal_type="hiring", source="apify", content="Hiring lead cryptographers")
    ]
    db.add_all(signals)
    db.commit()
    print("Mock data seeded successfully!")

if __name__ == "__main__":
    seed_data()
