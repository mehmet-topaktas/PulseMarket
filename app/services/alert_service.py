from datetime import datetime
from sqlalchemy import select
from app.db.models import Alert, AlertHistory
from app.db.session import AsyncSessionLocal

class AlertService:
    async def create_alert(
        self,
        symbol: str,
        market: str,
        condition: str,
        target_value: float,
        message: str | None = None,
    ) -> Alert:
        async with AsyncSessionLocal() as session:
            alert = Alert(
                symbol=symbol.upper(),
                market=market,
                condition=condition,
                target_value=target_value,
                message=message,
            )
            session.add(alert)
            await session.commit()
            await session.refresh(alert)
            return alert

    async def get_active_alerts(self) -> list[Alert]:
        async with AsyncSessionLocal() as session:
            result = await session.execute(
                select(Alert).where(Alert.is_active == True)
            )
            return list(result.scalars().all())

    async def mark_triggered(self, alert_id: int, triggered_price: float) -> None:
        async with AsyncSessionLocal() as session:
            alert = await session.get(Alert, alert_id)
            if alert:
                alert.is_active = False
                alert.triggered_at = datetime.utcnow()

                history = AlertHistory(
                    alert_id=alert.id,
                    symbol=alert.symbol,
                    market=alert.market,
                    condition=alert.condition,
                    target_value=alert.target_value,
                    triggered_price=triggered_price,
                    message=alert.message,
                )
                session.add(history)
                await session.commit()

alert_service = AlertService()