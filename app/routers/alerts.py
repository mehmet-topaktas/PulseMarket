from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from app.services.alert_service import alert_service
from app.db.models import Alert, AlertHistory
from app.db.session import AsyncSessionLocal

router = APIRouter(prefix="/alerts", tags=["alerts"])

class AlertCreate(BaseModel):
    symbol: str
    market: str
    condition: str
    target_value: float
    message: str | None = None

class AlertResponse(BaseModel):
    id: int
    symbol: str
    market: str
    condition: str
    target_value: float
    is_active: bool
    message: str | None = None

    class Config:
        from_attributes = True

@router.post("/", response_model=AlertResponse)
async def create_alert(data: AlertCreate):
    alert = await alert_service.create_alert(
        symbol=data.symbol,
        market=data.market,
        condition=data.condition,
        target_value=data.target_value,
        message=data.message,
    )
    return alert

@router.get("/", response_model=list[AlertResponse])
async def list_active_alerts():
    alerts = await alert_service.get_active_alerts()
    return alerts

@router.get("/history", response_model=list[AlertResponse])
async def list_history():
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(AlertHistory).order_by(AlertHistory.triggered_at.desc()).limit(50)
        )
        histories = result.scalars().all()
        return [
            AlertResponse(
                id=h.id,
                symbol=h.symbol,
                market=h.market,
                condition=h.condition,
                target_value=h.target_value,
                is_active=False,
                message=h.message,
            )
            for h in histories
        ]

@router.get("/{alert_id}", response_model=AlertResponse)
async def get_alert(alert_id: int):
    alerts = await alert_service.get_active_alerts()
    for a in alerts:
        if a.id == alert_id:
            return a
    raise HTTPException(status_code=404, detail="Alert bulunamadı")

@router.delete("/{alert_id}")
async def delete_alert(alert_id: int):
    async with AsyncSessionLocal() as session:
        alert = await session.get(Alert, alert_id)
        if not alert:
            raise HTTPException(status_code=404, detail="Alert bulunamadı")
        await session.delete(alert)
        await session.commit()
    return {"status": "deleted"}