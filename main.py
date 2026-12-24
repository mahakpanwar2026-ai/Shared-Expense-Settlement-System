
import json
import os
from datetime import datetime

FILE = "expenses.json"


def load_expenses():
    if os.path.exists(FILE):
        try:
            with open(FILE, "r") as file:
                return json.load(file)
        except (json.JSONDecodeError, OSError):
            print("Unable to read saved expenses.")
    return []


def save_expenses(expenses):
    with open(FILE, "w") as file:
        json.dump(expenses, file, indent=4)


def add_expense(expenses):
    print("\n--- ADD NEW EXPENSE ---")

    description = input("Expense description: ").strip()
    if not description:
        print("Description cannot be empty.")
        return

    try:
        amount = float(input("Total amount (Rs): "))
        if amount <= 0:
            print("Amount must be greater than zero.")
            return
    except ValueError:
        print("Please enter a valid amount.")
        return

    paid_by = input("Who paid? ").strip()
    if not paid_by:
        print("Payer name cannot be empty.")
        return

    names = input(
        "Enter people sharing the expense (comma separated): "
    )

    participants = list(dict.fromkeys(
        name.strip() for name in names.split(",") if name.strip()
    ))

    if not participants:
        print("At least one participant is required.")
        return

    if paid_by.lower() not in [p.lower() for p in participants]:
        participants.append(paid_by)

    expense = {
        "id": len(expenses) + 1,
        "description": description,
        "amount": round(amount, 2),
        "paid_by": paid_by,
        "participants": participants,
        "date": datetime.now().strftime("%Y-%m-%d")
    }

    expenses.append(expense)
    save_expenses(expenses)

    print("Expense added successfully!")


def view_expenses(expenses):
    print("\n--- ALL EXPENSES ---")

    if not expenses:
        print("No expenses recorded.")
        return

    for expense in expenses:
        print("\n----------------------")
        print("ID:", expense["id"])
        print("Description:", expense["description"])
        print("Amount: Rs.", expense["amount"])
        print("Paid by:", expense["paid_by"])
        print("Participants:", ", ".join(expense["participants"]))
        print("Date:", expense["date"])


def calculate_balances(expenses):
    balances = {}

    for expense in expenses:
        amount = expense["amount"]
        payer = expense["paid_by"]
        participants = expense["participants"]

        if not participants:
            continue

        share = amount / len(participants)

        for person in participants:
            balances.setdefault(person, 0)
            balances[person] -= share

        balances.setdefault(payer, 0)
        balances[payer] += amount

    return {
        person: round(balance, 2)
        for person, balance in balances.items()
    }


def show_balances(expenses):
    print("\n--- INDIVIDUAL BALANCES ---")

    balances = calculate_balances(expenses)

    if not balances:
        print("No balances available.")
        return

    for person, balance in balances.items():
        if balance > 0:
            print(person, "should receive Rs.", balance)
        elif balance < 0:
            print(person, "owes Rs.", abs(balance))
        else:
            print(person, "is settled.")


def settle_expenses(expenses):
    print("\n--- SETTLEMENT SUGGESTIONS ---")

    balances = calculate_balances(expenses)

    debtors = [
        [person, -balance]
        for person, balance in balances.items()
        if balance < 0
    ]

    creditors = [
        [person, balance]
        for person, balance in balances.items()
        if balance > 0
    ]

    if not debtors and not creditors:
        print("Everyone is settled!")
        return

    i = 0
    j = 0

    while i < len(debtors) and j < len(creditors):
        amount = round(min(debtors[i][1], creditors[j][1]), 2)

        if amount <= 0:
            break

        print(
            debtors[i][0],
            "pays Rs.", amount,
            "to", creditors[j][0]
        )

        debtors[i][1] = round(debtors[i][1] - amount, 2)
        creditors[j][1] = round(creditors[j][1] - amount, 2)

        if debtors[i][1] == 0:
            i += 1

        if creditors[j][1] == 0:
            j += 1


def main():
    expenses = load_expenses()

    while True:
        print("\n===== SHARED EXPENSE SETTLEMENT SYSTEM =====")
        print("1. Add a new expense")
        print("2. View all expenses")
        print("3. View individual balances")
        print("4. Get settlement suggestions")
        print("5. Exit")

        choice = input("Enter your choice: ")

        if choice == "1":
            add_expense(expenses)

        elif choice == "2":
            view_expenses(expenses)

        elif choice == "3":
            show_balances(expenses)

        elif choice == "4":
            settle_expenses(expenses)

        elif choice == "5":
            print("Thank you for using the system!")
            break

        else:
            print("Invalid choice. Please try again.")


if __name__ == "__main__":
    main()
