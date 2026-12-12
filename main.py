
import register as reg

PROMPTS = [
    ("sender_name",     "Sender name          : "),
    ("sender_mobile",   "Sender mobile (10)   : "),
    ("sender_pin",      "Sender PIN code (6)  : "),
    ("receiver_name",   "Receiver name        : "),
    ("receiver_mobile", "Receiver mobile (10) : "),
    ("receiver_pin",    "Receiver PIN code (6): "),
]


def show_table(records):
    if not records:
        print("No records found.")
        return
    print(f"\n{'ID':<6}{'Sender':<22}{'Mobile':<12}{'PIN':<8}"
          f"{'Receiver':<22}{'Mobile':<12}{'PIN':<8}")
    print("-" * 90)
    for r in records:
        print(f"{r['sender_id']:<6}{r['sender_name']:<22}{r['sender_mobile']:<12}"
              f"{r['sender_pin']:<8}{r['receiver_name']:<22}"
              f"{r['receiver_mobile']:<12}{r['receiver_pin']:<8}")
    print(f"\nTotal records: {len(records)}")


def register_menu():
    print("\n--- Register New Sender ---  (type 'back' in any field to cancel)")
    raw = {}
    for key, prompt in PROMPTS:
        value = input(prompt)
        if value.strip().lower() == "back":
            print("Registration cancelled.")
            return
        raw[key] = value

    records = reg.load_records()
    record, errors = reg.register_sender(raw, records)
    if errors:
        print("\nRegistration REJECTED. Reasons:")
        for i, e in enumerate(errors, 1):
            print(f"  {i}. {e}")
        return
    if reg.save_record(record):
        print(f"\nRegistration successful. Sender ID = {record['sender_id']}")


def search_menu():
    text = input("Enter sender ID, name or mobile: ")
    try:
        show_table(reg.search_records(reg.load_records(), text))
    except reg.ValidationError as e:
        print(f"Error: {e}")


def main():
    while True:
        print("\n===== COURIER SENDER REGISTRATION =====")
        print("1. Register new sender")
        print("2. View all senders")
        print("3. Search sender")
        print("4. Exit")
        try:
            choice = input("Enter your choice (1-4): ").strip()
            if choice == "1":
                register_menu()
            elif choice == "2":
                show_table(reg.load_records())
            elif choice == "3":
                search_menu()
            elif choice == "4":
                print("Thank you. Goodbye!")
                break
            else:
                print("Invalid choice. Please enter a number from 1 to 4.")
        except (EOFError, KeyboardInterrupt):
            print("\nProgram closed.")
            break


if __name__ == "__main__":
    main()
    