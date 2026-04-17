from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class SignalBase(BaseModel):
    signal_type: str
    source: str
    content: str

class SignalCreate(SignalBase):
    company_id: int

class Signal(SignalBase):
    id: int
    company_id: int
    created_at: datetime
    class Config:
        from_attributes = True

class CompanyBase(BaseModel):
    name: str
    website: Optional[str] = None
    description: Optional[str] = None
    sub_sector: Optional[str] = None

class CompanyCreate(CompanyBase):
    pass

class Company(CompanyBase):
    id: int
    created_at: datetime
    signals: List[Signal] = []
    class Config:
        from_attributes = True
