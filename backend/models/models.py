from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey
from sqlalchemy.orm import relationship
import datetime
from core.database import Base

class Company(Base):
    __tablename__ = "companies"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True, nullable=False)
    website = Column(String, nullable=True)
    description = Column(Text, nullable=True)
    sub_sector = Column(String, nullable=True) 
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    
    signals = relationship("Signal", back_populates="company")

class Signal(Base):
    __tablename__ = "signals"
    
    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(Integer, ForeignKey("companies.id"))
    signal_type = Column(String) # 'funding' or 'hiring'
    source = Column(String) # 'sec_form_d' or 'apify'
    content = Column(Text)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    
    company = relationship("Company", back_populates="signals")
