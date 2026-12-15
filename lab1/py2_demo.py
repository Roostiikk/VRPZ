# -*- coding: ascii -*-
"""Demonstration of 10 key Python 2 behaviors (compatible with Python 2.6 / 2.7)."""

import sys


def main():
    print "=== Python 2 Behavior Demo ==="
    print "Interpreter:", sys.version.splitlines()[0]

    # 1. print is a statement (no parentheses needed)
    print "1. print statement: works without parentheses"

    # 2. Classic division of two ints truncates toward minus infinity
    print "2. 7 / 2 =", 7 / 2

    # 3. Default string literal is byte string (str), separate from unicode
    sample = "hello"
    u_sample = u"hello"
    print "3. type('hello'):", type(sample), "| type(u'hello'):", type(u_sample)

    # 4. range() eagerly builds a list; xrange() is the lazy sequence
    print "4. type(range(5)):", type(range(5)), "| type(xrange(5)):", type(xrange(5))

    # 5. map() and zip() return lists directly
    doubled = map(lambda v: v * 2, [1, 2, 3])
    paired = zip(["x", "y"], [10, 20])
    print "5. map ->", type(doubled), doubled, "| zip ->", type(paired)

    # 6. dict.keys() and dict.items() return concrete list objects
    mapping = {"alpha": 1, "beta": 2}
    print "6. mapping.keys():", type(mapping.keys()), mapping.keys()

    # 7. Exception catching supports comma syntax: except ExcType, var
    try:
        int("not_a_number")
    except ValueError, exc:
        print "7. caught with comma syntax:", type(exc).__name__

    # 8. round(2.5) rounds half away from zero -> 3.0
    print "8. round(2.5) =", round(2.5), "| round(3.5) =", round(3.5)

    # 9. Iterators expose .next() method
    it = iter(["first", "second"])
    print "9. it.next() ->", it.next()

    # 10. Distinct int and long types + old-style octal literal 010 == 8
    big_num = 10 ** 25
    octal_val = 010
    print "10. type(10**25):", type(big_num), "| octal 010 =", octal_val


if __name__ == "__main__":
    main()
