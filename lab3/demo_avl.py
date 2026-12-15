"""Interactive console demonstration of BalancedAVLTree rotations and invariants."""

import math
import random
from typing import List

from avl_tree import BalancedAVLTree


def run_case(title: str, keys: List[int]) -> None:
    print(f"=== {title} ===")
    print("Вхідна послідовність:", keys)
    tree = BalancedAVLTree()
    for k in keys:
        tree.insert(k, f"val_{k}")

    print(
        f"Кількість вузлів: {len(tree)} | Висота дерева: {tree.subtree_height(tree.root)} | "
        f"Обертань вліво: {tree.left_rotations} | Обертань вправо: {tree.right_rotations}"
    )
    print("Симетричний обхід (in-order):", tree.inorder())
    print("Поперечний обхід (pre-order):", tree.preorder())
    print("Перевірка інваріантів AVL:", tree.validate_invariants())
    print("Візуалізація структури:")
    print(tree.render_ascii())
    print()


def main() -> None:
    # 1. Ascending sequence -> Left (RR) rotations
    run_case("Випадок 1: Висхідна послідовність (RR-обертання)", [10, 20, 30, 40, 50, 60, 70])

    # 2. Descending sequence -> Right (LL) rotations
    run_case("Випадок 2: Спадні значення (LL-обертання)", [70, 60, 50, 40, 30, 20, 10])

    # 3. Double rotations (LR and RL)
    run_case("Випадок 3a: Подвійне LR-обертання", [40, 20, 30, 10, 25, 22])
    run_case("Випадок 3b: Подвійне RL-обертання", [20, 40, 30, 50, 35, 38])

    # 4. Stress test on 500 elements
    print("=== Випадок 4: Стрес-тест на 500 випадкових ключах ===")
    rng = random.Random(2026)
    sample_keys = rng.sample(range(1, 5000), 500)
    large_tree = BalancedAVLTree()
    for key in sample_keys:
        large_tree.insert(key)

    max_avl_height = math.floor(1.44 * math.log2(len(large_tree) + 2))
    actual_height = large_tree.subtree_height(large_tree.root)
    print(f"Вставлено вузлів       : {len(large_tree)}")
    print(f"Фактична висота дерева : {actual_height}")
    print(f"Теоретична межа AVL    : <= {max_avl_height}")
    print(
        f"Обертань виконано      : вліво={large_tree.left_rotations}, "
        f"вправо={large_tree.right_rotations}"
    )
    print("Інваріанти AVL дотримані:", large_tree.validate_invariants())
    print("Впорядкованість перших 10 ключів:", large_tree.inorder()[:10])


if __name__ == "__main__":
    main()
