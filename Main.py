"""
main.py
Main program for Malaysian Individual Income Tax calculator.
Handles user login, data entry, tax calculation, saving and reading CSV.
"""

from Functions import verify_user, calculate_tax, save_to_csv, read_from_csv, get_tax_reliefs

FILENAME = "tax_data.csv"


def login():
    print("=== Malaysian Tax System Login ===")
    ic = input("Enter IC number (12 digits): ")
    pw = input("Enter password (last 4 digits of IC): ")

    if verify_user(ic, pw):
        print("✅ Login successful.\n")
        return ic
    else:
        print("❌ Invalid login. Please try again.\n")
        return None


def enter_income_and_relief():
    while True:
        try:
            income = float(input("Enter your annual income (RM): "))
            if income <= 0:
                print("Income must be greater than 0.")
                continue
            break
        except ValueError:
            print("Please enter a valid number.")

    total_relief, relief_details = get_tax_reliefs()
    tax_payable = calculate_tax(income, total_relief)

    print(f"\n💵 Taxable Income: RM{income - total_relief:,.2f}")
    print(f"💸 Final Tax Payable: RM{tax_payable:,.2f}\n")

    record = {
        "Income": income,
        "Total Relief": total_relief,
        "Tax Payable": tax_payable,
        **relief_details,
    }

    save_to_csv(record, FILENAME)
    print("✅ Record saved to CSV successfully.\n")


def view_history():
    data = read_from_csv(FILENAME)
    if data is None or data.empty:
        print("No tax records found yet.\n")
    else:
        print("\n=== Tax Record History ===")
        print(data.to_string(index=False))
        print()


def main():
    while True:
        ic = login()
        if ic:
            break

    while True:
        print("=== Main Menu ===")
        print("1. Enter Income and Reliefs")
        print("2. View Past Records")
        print("3. Exit")
        choice = input("Choose an option (1-3): ")

        if choice == "1":
            enter_income_and_relief()
        elif choice == "2":
            view_history()
        elif choice == "3":
            print("Thank you for using the Malaysian Tax Calculator. Goodbye!")
            break
        else:
            print("Invalid option. Please try again.\n")


if __name__ == "__main__":
    main()
