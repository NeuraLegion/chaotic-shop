import core
import core.skeleton as skeleton
from core.skeleton import SECTIONS, Skeleton


def test_skeleton_initialization():
    category = core.ADJECTIVES[3]
    s = Skeleton(chaos_degree=4, category=category, product_id=0)
    assert s.sections != SECTIONS


def test_skeleton_multiple_mutations():
    category = core.ADJECTIVES[2]
    skeleton_a = Skeleton(chaos_degree=5, category=category, product_id=0)
    assert skeleton_a.sections != SECTIONS
    assert set(skeleton_a.sections) == set(SECTIONS)
    skeleton_b = Skeleton(chaos_degree=5, category=category, product_id=0)
    assert skeleton_b.sections == skeleton_a.sections


def test_random_based_on_category():
    seed = 10
    random_number = skeleton.random_based_on_seed(seed)
    assert 0 <= random_number < 100
    assert skeleton.random_based_on_seed(seed) == random_number
