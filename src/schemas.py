
from datetime import date
from pydantic import BaseModel, Field


class PurchaseDetails(BaseModel):
    product_name: str | None = None
    seller: str | None = None
    purchase_date: date | None = None
    purchase_price: float | None = None
    warranty_duration_months: int | None = Field(
        default=None,
        ge=0
    )
