"""Тесты Pydantic-валидации входных схем (/analyze и /estimate)."""
import pytest
from pydantic import ValidationError

from app import schemas


# ------------------------------ /estimate ------------------------------

def test_estimate_item_rejects_nonpositive_quantity():
    with pytest.raises(ValidationError):
        schemas.EstimateItem(name="tulip", quantity=0)


def test_estimate_item_rejects_negative_price():
    with pytest.raises(ValidationError):
        schemas.EstimateItem(name="tulip", quantity=1, unit_price=-1)


def test_estimate_request_rejects_empty_items():
    with pytest.raises(ValidationError):
        schemas.EstimateRequest(items=[])


def test_estimate_request_commission_bounds():
    with pytest.raises(ValidationError):
        schemas.EstimateRequest(
            items=[{"name": "tulip", "quantity": 1}], commission_percent=101
        )
    with pytest.raises(ValidationError):
        schemas.EstimateRequest(
            items=[{"name": "tulip", "quantity": 1}], commission_percent=-1
        )


def test_estimate_request_defaults():
    req = schemas.EstimateRequest(items=[{"name": "tulip", "quantity": 1}])
    assert req.currency == "MDL"
    assert req.tax_percent == 0.0
    assert req.commission_percent == 14.0
    assert req.items[0].unit_price == 0.0


def test_estimate_request_tax_bounds():
    with pytest.raises(ValidationError):
        schemas.EstimateRequest(
            items=[{"name": "tulip", "quantity": 1}], tax_percent=-1
        )


def test_estimate_request_currency_length():
    with pytest.raises(ValidationError):
        schemas.EstimateRequest(
            items=[{"name": "tulip", "quantity": 1}], currency="USDX"
        )


# ------------------------------ /analyze ------------------------------

def test_analyze_request_requires_nonempty_image():
    with pytest.raises(ValidationError):
        schemas.AnalyzeRequest(image_base64="")


def test_analyze_request_bounds():
    with pytest.raises(ValidationError):
        schemas.AnalyzeRequest(image_base64="aGk=", min_contour_area=0)
    with pytest.raises(ValidationError):
        schemas.AnalyzeRequest(image_base64="aGk=", min_circularity=1.5)


def test_analyze_request_defaults():
    req = schemas.AnalyzeRequest(image_base64="aGk=")
    assert req.min_contour_area == 800
    assert req.max_contour_area is None
    assert req.min_circularity == 0.2
