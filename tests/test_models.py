"""Compatibility coverage for the Pydantic API models."""

from datetime import datetime

import pytest
from pydantic import ValidationError

from compere.modules.models import (
    Comparison,
    ComparisonOut,
    Entity,
    EntityCreate,
    EntityOut,
    EntityUpdate,
    User,
    UserInDB,
    UserOut,
)


@pytest.mark.parametrize("schema", [EntityCreate, EntityUpdate])
@pytest.mark.parametrize(
    ("field", "value", "message"),
    [
        ("name", " \t", "Name cannot be empty"),
        ("name", "x" * 201, "Name cannot exceed 200 characters"),
        ("description", "x" * 1001, "Description cannot exceed 1000 characters"),
        ("image_urls", ["image"] * 11, "Cannot have more than 10 image URLs"),
        ("image_urls", [" \t"], "Image URLs must be non-empty strings"),
    ],
)
def test_entity_validation_messages(schema, field, value, message):
    data = {"name": "Example", "description": "", "image_urls": []}
    data[field] = value
    with pytest.raises(ValidationError) as exc_info:
        schema(**data)
    error = exc_info.value.errors()[0]
    assert error["loc"] == (field,)
    assert error["msg"] == f"Value error, {message}"


@pytest.mark.parametrize("schema", [EntityCreate, EntityUpdate])
def test_entity_normalization_and_boundaries(schema):
    data = {"name": "  " + "x" * 200 + "  ", "description": "x" * 1000, "image_urls": [" image "] * 10}
    model = schema(**data)
    assert model.model_dump() == {**data, "name": "x" * 200}
    assert schema(name=" Example ", description="", image_urls=[]).model_dump() == {
        "name": "Example",
        "description": "",
        "image_urls": [],
    }


def test_update_distinguishes_missing_and_explicit_null_fields():
    assert EntityUpdate().model_dump(exclude_unset=True) == {}
    data = {"name": None, "description": None, "image_urls": None}
    assert EntityUpdate(**data).model_dump(exclude_unset=True) == data


@pytest.mark.parametrize(
    ("schema", "orm_model", "data"),
    [
        (EntityOut, Entity, {"id": 1, "name": "Example", "description": "", "image_urls": [], "rating": 1500.0}),
        (
            ComparisonOut,
            Comparison,
            {"id": 2, "entity1_id": 1, "entity2_id": 3, "selected_entity_id": 1, "created_at": datetime(2026, 1, 1)},
        ),
        (
            UserOut,
            User,
            {"id": 4, "username": "tester", "email": None, "full_name": None, "disabled": False, "is_superuser": False},
        ),
        (
            UserInDB,
            User,
            {
                "id": 4,
                "username": "tester",
                "email": None,
                "full_name": None,
                "disabled": False,
                "is_superuser": False,
                "hashed_password": "test-hash",
            },
        ),
    ],
)
def test_response_models_read_orm_attributes(schema, orm_model, data):
    assert schema.model_validate(orm_model(**data)).model_dump() == data
