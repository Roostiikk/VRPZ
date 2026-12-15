# Лабораторна робота №3 — Самобалансуюче двійкове дерево (AVL)

## Склад проєкту
- `avl_tree.py` — реалізація вузла `AVLNode` та дерева `BalancedAVLTree` (рекурсивна вставка, підрахунок висоти піддерев `subtree_height`, обертання `rotate_left` та `rotate_right`, балансування LL/RR/LR/RL, валідація інваріантів).
- `demo_avl.py` — демонстрація всіх видів обертань та стрес-тест на 500 елементах.
- `tests/test_avl_tree.py` — модульні тести (`pytest`).

## Запуск
```powershell
py -3.12 C:\VRPZ\lab3\demo_avl.py
py -3.12 -m pytest C:\VRPZ\lab3\tests
```
