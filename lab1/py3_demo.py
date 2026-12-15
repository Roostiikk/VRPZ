"""Demonstration of the same 10 behaviors in Python 3."""

import sys


def main() -> None:
    print("=== Python 3 Behavior Demo ===")
    print("Interpreter:", sys.version.splitlines()[0])

    # 1. print() is a built-in function
    print("1. print() function: parentheses are required")

    # 2. '/' performs true float division; '//' performs floor division
    print("2. 7 / 2 =", 7 / 2, "| 7 // 2 =", 7 // 2)

    # 3. Default str is Unicode; byte literals require b"" prefix
    sample = "привіт"
    b_sample = b"hello"
    print("3. type('привіт'):", type(sample), "| type(b'hello'):", type(b_sample))

    # 4. range() returns a lazy range object; xrange() no longer exists
    print("4. type(range(5)):", type(range(5)), "| list(range(5)):", list(range(5)))

    # 5. map() and zip() return lazy iterators
    doubled = map(lambda v: v * 2, [1, 2, 3])
    paired = zip(["x", "y"], [10, 20])
    print("5. map ->", type(doubled), list(doubled), "| zip ->", type(paired))

    # 6. dict.keys() and dict.items() return dynamic view objects
    mapping = {"alpha": 1, "beta": 2}
    print("6. mapping.keys():", type(mapping.keys()), list(mapping.keys()))

    # 7. Exception catching requires 'as' keyword
    try:
        int("not_a_number")
    except ValueError as exc:
        print("7. caught with 'as' syntax:", type(exc).__name__)

    # 8. round(2.5) uses round-half-to-even (banker's rounding) -> 2
    print("8. round(2.5) =", round(2.5), "| round(3.5) =", round(3.5))

    # 9. Built-in next(it) replaces it.next() (__next__)
    it = iter(["first", "second"])
    print("9. next(it) ->", next(it))

    # 10. Unified int type (arbitrary precision) + 0o10 octal literal
    big_num = 10 ** 25
    octal_val = 0o10
    print("10. type(10**25):", type(big_num), "| octal 0o10 =", octal_val)


if __name__ == "__main__":
    main()
