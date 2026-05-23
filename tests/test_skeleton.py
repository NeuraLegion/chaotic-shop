"""Tests for the chaos mutation engine."""

from __future__ import annotations

import pytest

from core import ADJECTIVES
from core.skeleton import (
    DEFAULT_SECTIONS,
    AddSectionId,
    ChangeText,
    FlagTarget,
    FlipFlag,
    ReorderSections,
    Section,
    Skeleton,
    TextTarget,
    choose_mutation,
    generate_mutations,
)


def test_zero_chaos_leaves_skeleton_canonical():
    s = Skeleton(chaos_degree=0, category=ADJECTIVES[0], product_id=0)
    assert s.sections == list(DEFAULT_SECTIONS)
    assert s.section_ids == {}
    assert s.checkout_text is None
    assert s.leave_review_text is None
    assert s.last_name is False
    assert s.email is False


def test_skeleton_is_deterministic():
    a = Skeleton(chaos_degree=5, category="Advanced", product_id=0)
    b = Skeleton(chaos_degree=5, category="Advanced", product_id=0)
    assert a.sections == b.sections
    assert a.section_ids == b.section_ids


def test_high_chaos_eventually_reorders_sections():
    s = Skeleton(chaos_degree=20, category=ADJECTIVES[3], product_id=0)
    assert s.sections != list(DEFAULT_SECTIONS)
    assert set(s.sections) == set(DEFAULT_SECTIONS)


def test_invalid_category_raises():
    with pytest.raises(ValueError, match="Invalid category"):
        Skeleton(chaos_degree=1, category="NotACategory", product_id=0)


def test_negative_chaos_raises():
    with pytest.raises(ValueError, match="non-negative"):
        Skeleton(chaos_degree=-1, category="Advanced", product_id=0)


def test_choose_mutation_returns_a_mutation():
    mutation = choose_mutation(step=0, category="Advanced", product_id=0)
    assert isinstance(mutation, ReorderSections | AddSectionId | ChangeText | FlipFlag)


def test_choose_mutation_is_deterministic():
    a = choose_mutation(step=3, category="Compact", product_id=7)
    b = choose_mutation(step=3, category="Compact", product_id=7)
    assert a == b


def test_generate_mutations_lengths():
    mutations = generate_mutations(
        category_chaos=4, category="Advanced", product_chaos=3, product_id=5
    )
    assert len(mutations) == 7


def test_change_text_renders_distinct_strings():
    checkout = ChangeText(step=0, product_id=42, target=TextTarget.CHECKOUT).render()
    review = ChangeText(step=0, product_id=42, target=TextTarget.LEAVE_REVIEW).render()
    assert "42" in checkout
    assert "42" in review
    assert checkout != review


def test_flip_flag_is_step_parity():
    assert FlipFlag(step=0, target=FlagTarget.EMAIL).value() is True
    assert FlipFlag(step=1, target=FlagTarget.LAST_NAME).value() is False


def test_add_section_id_includes_category():
    mutation = AddSectionId(step=0, category="Advanced", section=Section.PRICE)
    assert mutation.make_id().startswith("advanced_")


def test_skeleton_section_id_lookup_matches_internal_map():
    s = Skeleton(chaos_degree=20, category="Advanced", product_id=0)
    for section, expected in s.section_ids.items():
        assert s.section_id(section) == expected
    # Sections that weren't assigned an id return None.
    untouched = next((sec for sec in Section if sec not in s.section_ids), None)
    if untouched is not None:
        assert s.section_id(untouched) is None
