def clean_name(name):
    name = name.strip()
    name = " ".join(name.split())
    name = name.title()
    return name


def clean_phone(phone):
    phone = phone.strip()
    phone = "".join(phone.split())

    if phone.startswith("+20"):
        phone = phone[2:]

    return phone


def clean_email(email):
    email = email.strip()
    return email


def validate_phone(phone):
    errors = []

    if not phone.isdigit():
        errors.append("Phone number contains non-digit characters")

    if len(phone) != 11:
        errors.append("Invalid phone number length")

    if not phone.startswith(("010", "011", "012", "015")):
        errors.append("Invalid phone number prefix")

    return errors


def validate_email(email):
    errors = []

    if email.count("@") != 1:
        errors.append("Invalid email address")
    else:
        parts = email.split("@")

        if not parts[0] or not parts[1]:
            errors.append("Invalid email address")

    if not email.endswith((".com", ".eg")):
        errors.append("Invalid email extension")

    return errors


def process_contacts(input_file):
    valid_contacts = []
    rejected_contacts = []
    total = 0

    with open(input_file, "r", encoding="utf-8") as file:

        for line in file:
            line = line.strip()

            if not line:
                continue

            total += 1

            parts = line.split(";")

            if len(parts) != 3:
                rejected_contacts.append(
                    f"{line}; Rejection reason: Invalid record format"
                )
                continue

            name, phone, email = parts

        
            name = clean_name(name)
            phone = clean_phone(phone)
            email = clean_email(email)

        
            errors = []
            errors.extend(validate_phone(phone))
            errors.extend(validate_email(email))


            if len(errors) == 0:
                valid_contacts.append(
                    f"{name};{phone};{email}"
                )
            else:
                reasons = ", ".join(errors)

                rejected_contacts.append(
                    f"{name};{phone};{email}; Rejection reasons: {reasons}"
                )


    with open("contacts_clean.txt", "w", encoding="utf-8") as file:
        for contact in valid_contacts:
            file.write(contact + "\n")


    with open("rejected.txt", "w", encoding="utf-8") as file:
        for contact in rejected_contacts:
            file.write(contact + "\n")


    valid_count = len(valid_contacts)
    rejected_count = len(rejected_contacts)

    print(
        f"Total: {total} | Valid: {valid_count} | Rejected: {rejected_count}"
    )



process_contacts("contacts_raw.txt")
