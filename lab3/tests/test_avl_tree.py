"""Unit tests for BalancedAVLTree."""

import math
import random

from avl_tree import BalancedAVLTree


def test_right_rotation_ll() -> None:
    tree = BalancedAVLTree()
    for key in (30, 20, 10):
        tree.insert(key)
    assert tree.root is not None
    assert tree.root.key == 20
    assert tree.root.left.key == 10
    assert tree.root.right.key == 30
    assert tree.right_rotations == 1
    assert tree.left_rotations == 0
    assert tree.validate_invariants()


def test_left_rotation_rr() -> None:
    tree = BalancedAVLTree()
    for key in (10, 20, 30):
        tree.insert(key)
    assert tree.root is not None
    assert tree.root.key == 20
    assert tree.root.left.key == 10
    assert tree.root.right.key == 30
    assert tree.left_rotations == 1
    assert tree.right_rotations == 0
    assert tree.validate_invariants()


def test_left_right_double_rotation() -> None:
    tree = BalancedAVLTree()
    for key in (30, 10, 20):
        tree.insert(key)
    assert tree.root is not None
    assert tree.root.key == 20
    assert tree.left_rotations == 1
    assert tree.right_rotations == 1
    assert tree.validate_invariants()


def test_right_left_double_rotation() -> None:
    tree = BalancedAVLTree()
    for key in (10, 30, 20):
        tree.insert(key)
    assert tree.root is not None
    assert tree.root.key == 20
    assert tree.left_rotations == 1
    assert tree.right_rotations == 1
    assert tree.validate_invariants()


def test_duplicate_key_updates_value_without_growing() -> None:
    tree = BalancedAVLTree()
    tree.insert(15, "first")
    tree.insert(7, "left")
    tree.insert(15, "updated")
    assert len(tree) == 2
    found = tree.search(15)
    assert found is not None
    assert found.value == "updated"
    assert tree.search(999) is None
    assert tree.validate_invariants()


def test_subtree_height_and_random_stress() -> None:
    tree = BalancedAVLTree()
    rng = random.Random(42)
    keys = rng.sample(range(10000), 1000)
    for k in keys:
        tree.insert(k)

    assert len(tree) == 1000
    assert tree.inorder() == sorted(keys)
    assert tree.validate_invariants()
    cached_h = tree.subtree_height(tree.root)
    recursive_h = tree.compute_height_recursive(tree.root)
    assert cached_h == recursive_h
    assert cached_h <= math.floor(1.44 * math.log2(1002))
