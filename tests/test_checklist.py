import pytest

from src.core.checklist import (
    get_checklist,
    get_slot_rule,
    get_applicable_slot_ids,
)


def test_website_has_eight_slots():
    checklist = get_checklist("website")

    assert len(checklist) == 8
    assert "product_catalogue" not in get_applicable_slot_ids("website")
    assert "payment_provider" not in get_applicable_slot_ids("website")
    assert "shipping" not in get_applicable_slot_ids("website")


def test_online_store_has_twelve_slots():
    checklist = get_checklist("online_store")

    assert len(checklist) == 12


def test_online_store_includes_ecommerce_slots():
    slots = get_applicable_slot_ids("online_store")

    assert "product_catalogue" in slots
    assert "payment_provider" in slots
    assert "currency" in slots
    assert "shipping" in slots


def test_website_and_online_store_share_common_slots():
    website_slots = set(get_applicable_slot_ids("website"))
    store_slots = set(get_applicable_slot_ids("online_store"))

    assert website_slots.issubset(store_slots)


def test_payment_provider_is_blocker():
    rule = get_slot_rule("payment_provider")

    assert rule.criticality == "blocker"
    assert rule.title == "Payment provider"


def test_unsupported_project_type_raises_error():
    with pytest.raises(ValueError):
        get_checklist("unsupported")


def test_checklist_has_no_duplicate_slots():
    slots = [rule.slot_id for rule in get_checklist("online_store")]

    assert len(slots) == len(set(slots))