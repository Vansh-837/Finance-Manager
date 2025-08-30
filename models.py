# models.py

from pydantic import BaseModel

class FinanceRequest(BaseModel):
    message: str
