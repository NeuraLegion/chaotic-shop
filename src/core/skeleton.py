"""Chaos engine for product pages.

A :class:`Skeleton` describes how a product page is laid out and labelled.
It starts from a canonical baseline and applies a deterministic sequence of
``Mutation`` instances chosen from a seed derived from the category, the
product id, and the mutation step.

The mutation set is intentionally small and orthogonal:

* :class:`ReorderSections` swaps two adjacent sections.
* :class:`AddSectionId` injects a stable DOM id on one of the page sections.
* :class:`ChangeText` swaps a call-to-action label.
* :class:`FlipFlag` toggles a boolean attribute (e.g. show ``last_name``).

This module deliberately keeps RNG state local (``random.Random`` instances)
so importing or constructing a :class:`Skeleton` never mutates global state.
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field
from enum import StrEnum

from .names import ADJECTIVES


class Section(StrEnum):
    """Sections of a product page, in their canonical order."""

    IMAGE = "image"
    PRICE = "price"
    DESCRIPTION = "description"
    CHECKOUT = "checkout"
    LEAVE_REVIEW = "leave_review"
    BACK_TO_PRODUCTS = "back_to_products"
    NAVIGATION = "navigation"


class TextTarget(StrEnum):
    CHECKOUT = "checkout"
    LEAVE_REVIEW = "leave_review"


class FlagTarget(StrEnum):
    LAST_NAME = "last_name"
    EMAIL = "email"


DEFAULT_SECTIONS: tuple[Section, ...] = tuple(Section)


@dataclass(frozen=True, slots=True)
class ReorderSections:
    step: int


@dataclass(frozen=True, slots=True)
class AddSectionId:
    step: int
    category: str
    section: Section

    def make_id(self) -> str:
        category_index = ADJECTIVES.index(self.category)
        suffix = _seeded_int(category_index * 1000, 1000)
        return f"{self.category.lower()}_{suffix}"


@dataclass(frozen=True, slots=True)
class ChangeText:
    step: int
    product_id: int
    target: TextTarget

    def render(self) -> str:
        match self.target:
            case TextTarget.CHECKOUT:
                return f"Checkout now! (only {self.product_id} items left!)"
            case TextTarget.LEAVE_REVIEW:
                return f"Share your thoughts about product #{self.product_id}!"


@dataclass(frozen=True, slots=True)
class FlipFlag:
    step: int
    target: FlagTarget

    def value(self) -> bool:
        return self.step % 2 == 0


Mutation = ReorderSections | AddSectionId | ChangeText | FlipFlag


# Weighted lottery used by ``choose_mutation``. Each ``(weight, builder)`` pair
# contributes ``weight`` slots; the remainder is filled by ``ReorderSections``.
# Keeping this declarative makes the chaos distribution easy to audit and tune.
_MUTATION_TABLE: tuple[tuple[int, str], ...] = (
    *((1, f"add_section:{s.name}") for s in Section),
    (1, f"change_text:{TextTarget.CHECKOUT.name}"),
    (1, f"change_text:{TextTarget.LEAVE_REVIEW.name}"),
    (1, f"flip_flag:{FlagTarget.LAST_NAME.name}"),
    (1, f"flip_flag:{FlagTarget.EMAIL.name}"),
)
_REORDER_WEIGHT = 5  # 5/16 chance of a Reorder, matches historical behavior.
_TOTAL_WEIGHTS = sum(w for w, _ in _MUTATION_TABLE) + _REORDER_WEIGHT


def _seeded_int(seed: int, end: int) -> int:
    """Return a deterministic integer in ``[0, end)``."""
    return random.Random(seed).randrange(end)


def choose_mutation(step: int, category: str, product_id: int = 0) -> Mutation:
    """Pick a mutation deterministically from (category, product_id, step)."""
    category_index = ADJECTIVES.index(category)
    roll = _seeded_int(category_index * 1000 + product_id + step, _TOTAL_WEIGHTS)

    cursor = 0
    for weight, key in _MUTATION_TABLE:
        cursor += weight
        if roll < cursor:
            return _build(key, step, category, product_id)
    return ReorderSections(step)


def _build(key: str, step: int, category: str, product_id: int) -> Mutation:
    kind, _, name = key.partition(":")
    match kind:
        case "add_section":
            return AddSectionId(step, category, Section[name])
        case "change_text":
            return ChangeText(step, product_id, TextTarget[name])
        case "flip_flag":
            return FlipFlag(step, FlagTarget[name])
    raise AssertionError(f"Unknown mutation key: {key}")


def generate_mutations(
    category_chaos: int,
    category: str,
    product_chaos: int = 0,
    product_id: int = 0,
) -> list[Mutation]:
    """Build the full mutation sequence for a product page.

    Category-level mutations are applied first (they are shared across every
    product in the same category) and per-product mutations follow.
    """
    if category_chaos < 0 or product_chaos < 0:
        raise ValueError("Chaos parameters must be non-negative")
    return [choose_mutation(i, category) for i in range(category_chaos)] + [
        choose_mutation(i, category, product_id) for i in range(product_chaos)
    ]


def reorder(step: int, sections: list[Section], category: str) -> list[Section]:
    """Swap two adjacent sections in a deterministic, seeded position."""
    moved = list(sections)
    category_index = ADJECTIVES.index(category)
    position = _seeded_int(category_index * 1000 + step, len(moved) - 1)
    moved[position], moved[position + 1] = moved[position + 1], moved[position]
    return moved


@dataclass(slots=True)
class Skeleton:
    """The mutated layout for one product page.

    Construct with the chaos parameters for the request and the page renders
    against the resulting :attr:`sections` order plus the various optional
    overrides (``*_id``, ``checkout_text``, etc.).
    """

    chaos_degree: int
    category: str
    product_id: int
    product_chaos: int = 0
    sections: list[Section] = field(init=False)
    section_ids: dict[Section, str] = field(init=False, default_factory=dict)
    checkout_text: str | None = field(init=False, default=None)
    leave_review_text: str | None = field(init=False, default=None)
    last_name: bool = field(init=False, default=False)
    email: bool = field(init=False, default=False)
    mutations: list[Mutation] = field(init=False)

    def __post_init__(self) -> None:
        if self.category not in ADJECTIVES:
            raise ValueError(f"Invalid category: {self.category}")
        if self.chaos_degree < 0:
            raise ValueError(f"Chaos degree must be non-negative, got {self.chaos_degree}")
        self.sections = list(DEFAULT_SECTIONS)
        self.mutations = generate_mutations(
            self.chaos_degree, self.category, self.product_chaos, self.product_id
        )
        self._apply_mutations()

    def section_id(self, section: Section) -> str | None:
        """Return the DOM id for a section, if any mutation assigned one."""
        return self.section_ids.get(section)

    def _apply_mutations(self) -> None:
        for mutation in self.mutations:
            match mutation:
                case ReorderSections(step):
                    self.sections = reorder(step, self.sections, self.category)
                case AddSectionId():
                    self.section_ids[mutation.section] = mutation.make_id()
                case ChangeText():
                    match mutation.target:
                        case TextTarget.CHECKOUT:
                            self.checkout_text = mutation.render()
                        case TextTarget.LEAVE_REVIEW:
                            self.leave_review_text = mutation.render()
                case FlipFlag():
                    match mutation.target:
                        case FlagTarget.LAST_NAME:
                            self.last_name = mutation.value()
                        case FlagTarget.EMAIL:
                            self.email = mutation.value()
