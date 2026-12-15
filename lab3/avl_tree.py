"""Self-balancing AVL binary search tree implementation."""

from collections import deque
from typing import Any, Generator, List, Optional, Tuple


class AVLNode:
    """Single node of a self-balancing AVL binary tree."""

    def __init__(self, key: Any, value: Any = None) -> None:
        self.key = key
        self.value = value
        self.left: Optional["AVLNode"] = None
        self.right: Optional["AVLNode"] = None
        self.height: int = 1

    def __repr__(self) -> str:
        return f"AVLNode(key={self.key!r}, h={self.height})"


class BalancedAVLTree:
    """AVL self-balancing binary search tree with recursive insertion and rotations."""

    def __init__(self) -> None:
        self.root: Optional[AVLNode] = None
        self.left_rotations: int = 0
        self.right_rotations: int = 0
        self._size: int = 0

    def __len__(self) -> int:
        return self._size

    @staticmethod
    def subtree_height(node: Optional[AVLNode]) -> int:
        """Return cached height of a subtree (0 for an empty subtree)."""
        if node is None:
            return 0
        return node.height

    @classmethod
    def compute_height_recursive(cls, node: Optional[AVLNode]) -> int:
        """Compute subtree height recursively directly from child links."""
        if node is None:
            return 0
        left_h = cls.compute_height_recursive(node.left)
        right_h = cls.compute_height_recursive(node.right)
        return 1 + (left_h if left_h > right_h else right_h)

    def _refresh_height(self, node: AVLNode) -> None:
        left_h = self.subtree_height(node.left)
        right_h = self.subtree_height(node.right)
        node.height = 1 + (left_h if left_h > right_h else right_h)

    def balance_factor(self, node: Optional[AVLNode]) -> int:
        """Return left-minus-right height difference for a node."""
        if node is None:
            return 0
        return self.subtree_height(node.left) - self.subtree_height(node.right)

    def rotate_right(self, pivot: AVLNode) -> AVLNode:
        """Perform a clockwise (right) rotation around pivot and return new root."""
        new_root = pivot.left
        if new_root is None:
            return pivot
        transferred = new_root.right

        new_root.right = pivot
        pivot.left = transferred

        self._refresh_height(pivot)
        self._refresh_height(new_root)
        self.right_rotations += 1
        return new_root

    def rotate_left(self, pivot: AVLNode) -> AVLNode:
        """Perform a counter-clockwise (left) rotation around pivot and return new root."""
        new_root = pivot.right
        if new_root is None:
            return pivot
        transferred = new_root.left

        new_root.left = pivot
        pivot.right = transferred

        self._refresh_height(pivot)
        self._refresh_height(new_root)
        self.left_rotations += 1
        return new_root

    def _rebalance(self, node: AVLNode) -> AVLNode:
        """Recursively restore AVL balance invariant on the current subtree."""
        self._refresh_height(node)
        bf = self.balance_factor(node)

        # Left-heavy subtree
        if bf > 1:
            if self.balance_factor(node.left) < 0:
                # Left-Right case
                assert node.left is not None
                node.left = self.rotate_left(node.left)
            return self.rotate_right(node)

        # Right-heavy subtree
        if bf < -1:
            if self.balance_factor(node.right) > 0:
                # Right-Left case
                assert node.right is not None
                node.right = self.rotate_right(node.right)
            return self.rotate_left(node)

        return node

    def _insert_recursive(
        self, node: Optional[AVLNode], key: Any, value: Any
    ) -> AVLNode:
        if node is None:
            self._size += 1
            return AVLNode(key, value)

        if key < node.key:
            node.left = self._insert_recursive(node.left, key, value)
        elif key > node.key:
            node.right = self._insert_recursive(node.right, key, value)
        else:
            node.value = value
            return node

        return self._rebalance(node)

    def insert(self, key: Any, value: Any = None) -> None:
        """Insert key/value into the tree while keeping it balanced."""
        self.root = self._insert_recursive(self.root, key, value)

    def search(self, key: Any) -> Optional[AVLNode]:
        """Find node with matching key, or None if absent."""
        return self._search_recursive(self.root, key)

    def _search_recursive(self, node: Optional[AVLNode], key: Any) -> Optional[AVLNode]:
        if node is None:
            return None
        if key == node.key:
            return node
        if key < node.key:
            return self._search_recursive(node.left, key)
        return self._search_recursive(node.right, key)

    def inorder(self) -> List[Any]:
        """Return keys in sorted ascending order."""
        result: List[Any] = []
        self._inorder_recursive(self.root, result)
        return result

    def _inorder_recursive(self, node: Optional[AVLNode], out: List[Any]) -> None:
        if node is None:
            return
        self._inorder_recursive(node.left, out)
        out.append(node.key)
        self._inorder_recursive(node.right, out)

    def preorder(self) -> List[Any]:
        """Return keys in pre-order (root, left, right)."""
        result: List[Any] = []
        self._preorder_recursive(self.root, result)
        return result

    def _preorder_recursive(self, node: Optional[AVLNode], out: List[Any]) -> None:
        if node is None:
            return
        out.append(node.key)
        self._preorder_recursive(node.left, out)
        self._preorder_recursive(node.right, out)

    def level_order(self) -> List[Tuple[Any, int, int]]:
        """Yield (key, height, balance_factor) tuples level by level."""
        if self.root is None:
            return []
        out: List[Tuple[Any, int, int]] = []
        queue: deque = deque([self.root])
        while queue:
            curr = queue.popleft()
            out.append((curr.key, curr.height, self.balance_factor(curr)))
            if curr.left is not None:
                queue.append(curr.left)
            if curr.right is not None:
                queue.append(curr.right)
        return out

    def validate_invariants(self) -> bool:
        """Verify BST ordering, exact heights, and |balance_factor| <= 1."""
        return self._check_node(self.root, None, None)

    def _check_node(
        self,
        node: Optional[AVLNode],
        low: Optional[Any],
        high: Optional[Any],
    ) -> bool:
        if node is None:
            return True
        if low is not None and node.key <= low:
            return False
        if high is not None and node.key >= high:
            return False
        expected_h = 1 + max(
            self.subtree_height(node.left),
            self.subtree_height(node.right),
        )
        if node.height != expected_h:
            return False
        if abs(self.balance_factor(node)) > 1:
            return False
        return self._check_node(node.left, low, node.key) and self._check_node(
            node.right, node.key, high
        )

    def iter_ascii_lines(self) -> Generator[str, None, None]:
        """Yield rotated-tree ASCII lines for readable terminal inspection."""
        if self.root is None:
            yield "<empty tree>"
            return
        yield from self._format_subtree(self.root, "", True, "ROOT")

    def _format_subtree(
        self,
        node: Optional[AVLNode],
        prefix: str,
        is_tail: bool,
        branch: str,
    ) -> Generator[str, None, None]:
        if node is None:
            return
        if node.right is not None:
            ext = "    " if branch == "R" else "|   "
            yield from self._format_subtree(
                node.right, prefix + (ext if branch != "ROOT" else ""), False, "R"
            )
        connector = "" if branch == "ROOT" else ("`-- " if is_tail else "+-- ")
        tag = "" if branch == "ROOT" else f"[{branch}] "
        yield f"{prefix}{connector}{tag}{node.key} (h={node.height}, bf={self.balance_factor(node)})"
        if node.left is not None:
            ext = "    " if branch == "L" else "|   "
            yield from self._format_subtree(
                node.left, prefix + (ext if branch != "ROOT" else ""), True, "L"
            )

    def render_ascii(self) -> str:
        """Return full ASCII diagram of the tree."""
        return "\n".join(self.iter_ascii_lines())
