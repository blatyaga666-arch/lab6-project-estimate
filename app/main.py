"""API for calculating a small project's budget estimate."""

from decimal import Decimal

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field


class EstimateItemInput(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    quantity: int = Field(gt=0, le=1_000_000)
    unit_price: Decimal = Field(ge=0, max_digits=12, decimal_places=2)


class EstimateRequest(BaseModel):
    project_name: str = Field(min_length=1, max_length=120)
    items: list[EstimateItemInput] = Field(min_length=1, max_length=500)


class EstimateItemResult(EstimateItemInput):
    line_total: Decimal


class EstimateResult(BaseModel):
    project_name: str
    items: list[EstimateItemResult]
    total: Decimal


def calculate_estimate(request: EstimateRequest) -> EstimateResult:
    """Calculate line totals and the grand total using exact decimal arithmetic."""
    calculated_items = [
        EstimateItemResult(
            name=item.name,
            quantity=item.quantity,
            unit_price=item.unit_price,
            line_total=item.unit_price * item.quantity,
        )
        for item in request.items
    ]
    total = sum((item.line_total for item in calculated_items), Decimal("0.00"))
    return EstimateResult(
        project_name=request.project_name,
        items=calculated_items,
        total=total,
    )


app = FastAPI(
    title="Смета небольшого проекта",
    description="API для расчёта стоимости работ и материалов по позициям сметы.",
    version="1.0.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


@app.get("/health", tags=["Сервис"])
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/v1/estimates/calculate", response_model=EstimateResult, tags=["Смета"])
def create_estimate(request: EstimateRequest) -> EstimateResult:
    return calculate_estimate(request)
