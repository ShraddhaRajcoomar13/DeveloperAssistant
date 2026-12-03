
import pytest

from code_modification_agent import (
    validate_function_changes,
    validate_import_changes
)


# --------------------------------------------------
# 1. Approved function modification should succeed
# --------------------------------------------------

def test_approved_function_change_is_allowed():

    original = """
def calculate_total(price, quantity):
    return price + quantity
"""

    updated = """
def calculate_total(price, quantity):
    return price * quantity
"""

    changed = validate_function_changes(
        original,
        updated,
        ["calculate_total"],
        "calculator.py"
    )

    assert changed == ["calculate_total"]


# --------------------------------------------------
# 2. Module-level constant modification must fail
# --------------------------------------------------

def test_module_constant_modification_is_blocked():

    original = """
TAX_RATE = 0.15

def calculate_total(price, quantity):
    return price + quantity
"""

    updated = """
TAX_RATE = 0.25

def calculate_total(price, quantity):
    return price * quantity
"""

    with pytest.raises(PermissionError):
        validate_function_changes(
            original,
            updated,
            ["calculate_total"],
            "calculator.py"
        )


# --------------------------------------------------
# 3. Unapproved function modification must fail
# --------------------------------------------------

def test_unapproved_function_change_is_blocked():

    original = """
def calculate_total(price, quantity):
    return price + quantity

def calculate_tax(amount):
    return amount * 0.15
"""

    updated = """
def calculate_total(price, quantity):
    return price * quantity

def calculate_tax(amount):
    return amount * 0.25
"""

    with pytest.raises(PermissionError):
        validate_function_changes(
            original,
            updated,
            ["calculate_total"],
            "calculator.py"
        )


# --------------------------------------------------
# 4. Class attribute modification must fail
# --------------------------------------------------

def test_class_attribute_change_is_blocked():

    original = """
class Invoice:
    TAX_RATE = 0.15

    def calculate_total(self, price, quantity):
        return price + quantity
"""

    updated = """
class Invoice:
    TAX_RATE = 0.25

    def calculate_total(self, price, quantity):
        return price * quantity
"""

    with pytest.raises(PermissionError):
        validate_function_changes(
            original,
            updated,
            ["Invoice.calculate_total"],
            "calculator.py"
        )


# --------------------------------------------------
# 5. Unapproved class method modification must fail
# --------------------------------------------------

def test_unapproved_class_method_change_is_blocked():

    original = """
class Invoice:
    def calculate_total(self, price, quantity):
        return price + quantity

    def calculate_tax(self, amount):
        return amount * 0.15
"""

    updated = """
class Invoice:
    def calculate_total(self, price, quantity):
        return price * quantity

    def calculate_tax(self, amount):
        return amount * 0.25
"""

    with pytest.raises(PermissionError):
        validate_function_changes(
            original,
            updated,
            ["Invoice.calculate_total"],
            "calculator.py"
        )


# --------------------------------------------------
# 6. Function signature modification must fail
# --------------------------------------------------

def test_function_signature_change_is_blocked():

    original = """
def calculate_total(price, quantity):
    return price + quantity
"""

    updated = """
def calculate_total(price, quantity, discount=0):
    return price * quantity
"""

    with pytest.raises(PermissionError):
        validate_function_changes(
            original,
            updated,
            ["calculate_total"],
            "calculator.py"
        )


# --------------------------------------------------
# 7. Adding a new function must fail
# --------------------------------------------------

def test_new_function_addition_is_blocked():

    original = """
def calculate_total(price, quantity):
    return price + quantity
"""

    updated = """
def calculate_total(price, quantity):
    return price * quantity

def delete_database():
    pass
"""

    with pytest.raises(PermissionError):
        validate_function_changes(
            original,
            updated,
            ["calculate_total"],
            "calculator.py"
        )


# --------------------------------------------------
# 8. Ambiguous simple function names must fail
# --------------------------------------------------

def test_ambiguous_function_name_is_blocked():

    original = """
def calculate_total(price, quantity):
    return price + quantity

class Invoice:
    def calculate_total(self, price, quantity):
        return price + quantity
"""

    updated = """
def calculate_total(price, quantity):
    return price * quantity

class Invoice:
    def calculate_total(self, price, quantity):
        return price + quantity
"""

    with pytest.raises(PermissionError):
        validate_function_changes(
            original,
            updated,
            ["calculate_total"],
            "calculator.py"
        )


# --------------------------------------------------
# 9. Qualified function name should work
# --------------------------------------------------

def test_qualified_function_name_is_allowed():

    original = """
def calculate_total(price, quantity):
    return price + quantity

class Invoice:
    def calculate_total(self, price, quantity):
        return price + quantity
"""

    updated = """
def calculate_total(price, quantity):
    return price + quantity

class Invoice:
    def calculate_total(self, price, quantity):
        return price * quantity
"""

    changed = validate_function_changes(
        original,
        updated,
        ["Invoice.calculate_total"],
        "calculator.py"
    )

    assert changed == ["Invoice.calculate_total"]


# --------------------------------------------------
# 10. New imports must fail
# --------------------------------------------------

def test_new_import_is_blocked():

    original = """
def calculate_total(price, quantity):
    return price + quantity
"""

    updated = """
import subprocess

def calculate_total(price, quantity):
    return price * quantity
"""

    with pytest.raises(PermissionError):
        validate_import_changes(
            original,
            updated,
            "calculator.py"
        )


# --------------------------------------------------
# 11. Removing an existing import remains allowed
# --------------------------------------------------

def test_removing_existing_import_is_allowed():

    original = """
import math

def calculate_total(price, quantity):
    return price + quantity
"""

    updated = """
def calculate_total(price, quantity):
    return price * quantity
"""

    validate_import_changes(
        original,
        updated,
        "calculator.py"
    )


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
