"""
functions.py
Contains helper functions for Malaysian Tax Input Program:
- verify_user(ic_number, password)
- calculate_tax(income, tax_relief)
- save_to_csv(data, filename)
- read_from_csv(filename)
- get_tax_reliefs(): interactive input with automatic capping by category
"""

import os
import pandas as pd

def verify_user(ic_number: str, password: str) -> bool:
    """Verify IC is 12 digits and password matches last 4 digits."""
    ic_clean = ic_number.strip()
    if not ic_clean.isdigit() or len(ic_clean) != 12:
        return False
    return password == ic_clean[-4:]


def calculate_tax(income: float, tax_relief: float) -> float:
    """Calculate progressive Malaysian resident individual income tax."""
    try:
        income = float(income)
        tax_relief = float(tax_relief)
    except (TypeError, ValueError):
        raise ValueError("Income and tax_relief must be numeric")

    taxable = income - tax_relief
    if taxable <= 0:
        return 0.0

    brackets = [
        (5000, 0.00),
        (20000, 0.01),
        (35000, 0.03),
        (50000, 0.06),
        (70000, 0.11),
        (100000, 0.19),
        (400000, 0.25),
        (600000, 0.26),
        (2000000, 0.28),
        (float('inf'), 0.30),
    ]

    tax = 0.0
    lower = 0.0
    remaining = taxable

    for upper, rate in brackets:
        bracket_amount = max(0.0, min(upper - lower, remaining))
        tax += bracket_amount * rate
        remaining -= bracket_amount
        lower = upper
        if remaining <= 0:
            break

    return round(tax, 2)


def save_to_csv(data: dict, filename: str) -> None:
    """Save data to CSV using pandas."""
    df = pd.DataFrame([data])
    header = not os.path.exists(filename)
    df.to_csv(filename, mode='a', index=False, header=header)


def read_from_csv(filename: str):
    """Read data from CSV and return pandas DataFrame."""
    if not os.path.exists(filename):
        return None
    try:
        return pd.read_csv(filename)
    except Exception as e:
        print(f"Error reading {filename}: {e}")
        return None


def get_tax_reliefs():
    """
    Prompt user to enter each Malaysian tax relief category.
    Automatically enforces category limits and calculates child relief by number.
    Returns (total_relief, relief_details_dict)
    """
    print("\n=== Tax Relief Categories ===")
    reliefs = {
        "Individual (Fixed)": 9000,
        "Spouse (max RM4,000)": 0,
        "Children (RM8,000 each)": 0,
        "Medical Expenses (max RM8,000)": 0,
        "Lifestyle (max RM2,500)": 0,
        "Education Fees (max RM7,000)": 0,
        "Parental Care (max RM5,000)": 0,
    }

    limits = {
        "Spouse (max RM4,000)": 4000,
        "Children (RM8,000 each)": 96000,  # up to 12 children
        "Medical Expenses (max RM8,000)": 8000,
        "Lifestyle (max RM2,500)": 2500,
        "Education Fees (max RM7,000)": 7000,
        "Parental Care (max RM5,000)": 5000,
    }

    # Fixed child relief by number
    while True:
        try:
            child_count = int(input("Enter number of children: "))
            if child_count < 0:
                print("❌ Number cannot be negative.")
                continue
            child_relief = min(child_count * 8000, limits["Children (RM8,000 each)"])
            reliefs["Children (RM8,000 each)"] = child_relief
            break
        except ValueError:
            print("Please enter a valid number.")

    for key in reliefs.keys():
        if key in ["Individual (Fixed)", "Children (RM8,000 each)"]:
            continue
        while True:
            try:
                val_str = input(f"Enter amount for {key}: RM").replace(',', '').strip()
                if val_str == "":
                    val = 0.0
                else:
                    val = float(val_str)
                if val < 0:
                    print("❌ Value cannot be negative.")
                    continue

                if key in limits and val > limits[key]:
                    print(f"⚠️  Maximum allowed for {key} is RM{limits[key]:,.0f}. Value capped.")
                    val = limits[key]

                reliefs[key] = val
                break
            except ValueError:
                print("Please enter a valid number.")

    total_relief = sum(reliefs.values())

    print("\n✅ Summary of your reliefs:")
    for k, v in reliefs.items():
        print(f"  {k}: RM{v:,.2f}")
    print(f"\n💰 Total Tax Relief Claimed: RM{total_relief:,.2f}")

    return total_relief, reliefs
