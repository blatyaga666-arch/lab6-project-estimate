from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.main import EstimateRequest, app, calculate_estimate


client = TestClient(app)


def sample_request() -> EstimateRequest:
    return EstimateRequest(
        project_name="Ремонт комнаты",
        items=[
            {"name": "Краска", "quantity": 2, "unit_price": "1250.50"},
            {"name": "Работа мастера", "quantity": 3, "unit_price": "800.00"},
        ],
    )


def test_calculate_estimate_returns_line_totals_and_grand_total():
    result = calculate_estimate(sample_request())

    assert [item.line_total for item in result.items] == [
        Decimal("2501.00"),
        Decimal("2400.00"),
    ]
    assert result.total == Decimal("4901.00")


def test_empty_item_list_is_rejected():
    with pytest.raises(ValidationError):
        EstimateRequest(project_name="Пустая смета", items=[])


def test_zero_quantity_is_rejected():
    with pytest.raises(ValidationError):
        EstimateRequest(
            project_name="Проверка количества",
            items=[{"name": "Материал", "quantity": 0, "unit_price": "10.00"}],
        )


def test_negative_price_is_rejected():
    with pytest.raises(ValidationError):
        EstimateRequest(
            project_name="Проверка цены",
            items=[{"name": "Материал", "quantity": 1, "unit_price": "-10.00"}],
        )


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_calculate_endpoint_returns_estimate():
    response = client.post(
        "/api/v1/estimates/calculate",
        json={
            "project_name": "Ремонт комнаты",
            "items": [
                {"name": "Краска", "quantity": 2, "unit_price": "1250.50"},
                {"name": "Работа мастера", "quantity": 3, "unit_price": "800.00"},
            ],
        },
    )

    assert response.status_code == 200
    assert response.json()["total"] == "4901.00"
    assert response.json()["items"][0]["line_total"] == "2501.00"


def test_calculate_endpoint_rejects_invalid_input():
    response = client.post(
        "/api/v1/estimates/calculate",
        json={"project_name": "Некорректная смета", "items": []},
    )

    assert response.status_code == 422


def test_docs_origin_can_call_api():
    response = client.options(
        "/api/v1/estimates/calculate",
        headers={
            "Origin": "https://example.github.io",
            "Access-Control-Request-Method": "POST",
        },
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "*"
