"""Run once to seed a few demo HCPs and a rep for testing the chat/form flows.

    python seed.py
"""
from app.db import Base, engine, SessionLocal
from app.models.models import HCP, Rep

Base.metadata.create_all(bind=engine)

db = SessionLocal()

demo_hcps = [
    HCP(name="Dr. Ananya Sharma", specialty="Cardiologist", hospital="Ruby Hall Clinic"),
    HCP(name="Dr. Rajiv Menon", specialty="Endocrinologist", hospital="Apollo Hospitals"),
    HCP(name="Dr. Priya Nair", specialty="Oncologist", hospital="Tata Memorial"),
]

demo_rep = Rep(name="Aditi Kulkarni", territory="Pune West", email="aditi.k@example.com")

if not db.query(HCP).first():
    db.add_all(demo_hcps)
if not db.query(Rep).first():
    db.add(demo_rep)

db.commit()
print("Seed complete.")
db.close()
