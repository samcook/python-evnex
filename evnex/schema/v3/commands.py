from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class EvnexCommandResponse(BaseModel):
    message: Optional[str] = None
    status: str  # Accepted


class EvnexEnergyMeterReadingData(BaseModel):
    timestamp: datetime
    chargingActivePower: float
    supplyActivePower: float


class EvnexEnergyMeterReadingResponse(BaseModel):
    data: EvnexEnergyMeterReadingData
    status: str
