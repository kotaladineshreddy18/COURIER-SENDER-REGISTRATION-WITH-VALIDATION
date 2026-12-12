
import re

DATA_FILE = "courier.txt"
FIELDS = ["sender_id", "sender_name", "sender_mobile", "sender_pin",
          "receiver_name", "receiver_mobile", "receiver_pin"]


class ValidationError(Exception):
    pass

def check_name(value, label):
    value = " ".join(value.split())            
    if value == "":
        raise ValidationError(f"{label} cannot be empty.")
    if not re.fullmatch(r"[A-Za-z .]+", value):
        raise ValidationError(f"{label} may contain only letters, spaces and dots "
                              f"(no digits, commas or symbols).")
    if len(value) < 3:
        raise ValidationError(f"{label} must have at least 3 characters.")
    if len(value) > 40:
        raise ValidationError(f"{label} cannot be longer than 40 characters.")
    return value.title()


def check_mobile(value, label):
    value = value.strip()
    if value == "":
        raise ValidationError(f"{label} cannot be empty.")
    if not value.isdigit():
        raise ValidationError(f"{label} must contain digits only (no spaces, +91 or dashes).")
    if len(value) != 10:
        raise ValidationError(f"{label} must be exactly 10 digits (you entered {len(value)}).")
    if value[0] not in "6789":
        raise ValidationError(f"{label} must start with 6, 7, 8 or 9.")
    return value


def check_pin(value, label):
    value = value.strip()
    if value == "":
        raise ValidationError(f"{label} cannot be empty.")
    if not value.isdigit():
        raise ValidationError(f"{label} must contain digits only.")
    if len(value) != 6:
        raise ValidationError(f"{label} must be exactly 6 digits (you entered {len(value)}).")
    if value[0] == "0":
        raise ValidationError(f"{label} cannot start with 0.")
    return value




def load_records(filename=DATA_FILE):
    """Read all saved records. Returns a list of dictionaries."""
    records = []
    try:
        with open(filename, "r") as f:
            for line in f:
                line = line.strip()
                if line == "" or line.startswith("#"):
                    continue
                parts = line.split(",")
                if len(parts) == len(FIELDS):
                    records.append(dict(zip(FIELDS, parts)))
    except FileNotFoundError:
        pass                                   
    except OSError as e:
        print(f"Could not read the data file: {e}")
    return records


def next_sender_id(records):
    
    if not records:
        return "S001"
    last = max(int(r["sender_id"][1:]) for r in records)
    return f"S{last + 1:03d}"


def mobile_exists(records, mobile):
    return any(r["sender_mobile"] == mobile for r in records)


def save_record(record, filename=DATA_FILE):
    
    try:
        with open(filename, "a") as f:
            f.write(",".join(record[k] for k in FIELDS) + "\n")
        return True
    except OSError as e:
        print(f"Could not save the record: {e}")
        return False


def register_sender(raw, records):
    """
    Validate a dictionary of raw inputs. Checks every field and collects ALL
    rejection reasons. Returns (record, []) if valid, or (None, [reasons]).
    """
    checks = [
        ("sender_name",     check_name,   "Sender name"),
        ("sender_mobile",   check_mobile, "Sender mobile"),
        ("sender_pin",      check_pin,    "Sender PIN code"),
        ("receiver_name",   check_name,   "Receiver name"),
        ("receiver_mobile", check_mobile, "Receiver mobile"),
        ("receiver_pin",    check_pin,    "Receiver PIN code"),
    ]
    clean, errors = {}, []
    for key, func, label in checks:
        try:
            clean[key] = func(raw.get(key, ""), label)
        except ValidationError as e:
            errors.append(str(e))

    if not errors:
        if mobile_exists(records, clean["sender_mobile"]):
            errors.append("Sender mobile is already registered.")
        if clean["sender_mobile"] == clean["receiver_mobile"]:
            errors.append("Sender and receiver mobile numbers cannot be the same.")
    if errors:
        return None, errors

    clean["sender_id"] = next_sender_id(records)
    return clean, []


def search_records(records, text):
    """Find records by sender ID, sender name (partial) or sender mobile."""
    text = text.strip().lower()
    if text == "":
        raise ValidationError("Search text cannot be empty.")
    return [r for r in records
            if text == r["sender_id"].lower()
            or text in r["sender_name"].lower()
            or text == r["sender_mobile"]]
