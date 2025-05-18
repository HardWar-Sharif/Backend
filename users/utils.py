import os
import re
import smtplib
from django.conf import settings
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from ssl import create_default_context

# SMTP_SERVER = "mail.hardwar-sharif.ir"
SMTP_SERVER = "smtp.c1.liara.email"
SMTP_PORT = 465
EMAIL_USERNAME = "funny_allen_ig8o3k"
EMAIL_PASSWORD = settings.EMAIL_PASSWORD

# EMAIL_SENDER_ADDRESS = "noreply@hardwar-sharif.ir"
EMAIL_SENDER_ADDRESS = "noreply@mail.hardwar-sharif.ir"
EMAIL_SENDER_NAME = "HardWar"

EMAIL_SUBJECT = "کد تایید آدرس ایمیل - هاردوار"
VERIFICATION_TEMPLATE_PATH = os.path.join(
    settings.BASE_DIR, "users", "templates", "email_verification.html"
)


def send_verification_email(recipient, verification_code):
    verification_subject = "کد تایید آدرس ایمیل - هاردوار"
    verification_code = str(verification_code).zfill(5)

    with open(VERIFICATION_TEMPLATE_PATH, "r", encoding="utf-8") as file:
        verification_email_boby = file.read()

    for i in range(5):
        verification_email_boby = verification_email_boby.replace(
            "#DIGIT" + str(i), verification_code[i]
        )

    send_email(
        to_address=recipient, subject=verification_subject, body=verification_email_boby
    )


def send_email(to_address, subject, body):
    try:
        context = create_default_context()

        with smtplib.SMTP_SSL(SMTP_SERVER, SMTP_PORT, context=context) as server:
            server.login(EMAIL_USERNAME, EMAIL_PASSWORD)

            msg = MIMEMultipart()
            msg["From"] = f"{EMAIL_SENDER_NAME} <{EMAIL_SENDER_ADDRESS}>"
            msg["To"] = to_address
            msg["Subject"] = subject
            msg.attach(MIMEText(body, "html"))

            server.sendmail(EMAIL_SENDER_ADDRESS, to_address, msg.as_string())
            print("Email sent successfully!")
    except Exception as e:
        print(f"Failed to send email: {e}")


def validate_persian_name(value):
    return bool(re.match(r"^[\u0621-\u0651\u066B-\u06CC\u200c\s]+$", value))


def validate_english_name(value):
    return bool(re.match(r"^[a-zA-Z\s\-\.]+$", value))


def validate_phone_number(value):
    return bool(re.match(r"^\d{11}$", value)) and value[0] == "0"


def validate_national_code(value):
    if len(value) != 10 or not value.isdigit():
        return False

    national_code = int(value)
    control = national_code % 10
    national_code //= 10

    sum_ = 0
    for i in range(2, 11):
        digit = national_code % 10
        sum_ += digit * i
        national_code //= 10

    remainder = sum_ % 11
    new_control = remainder if remainder < 2 else 11 - remainder

    return new_control == control


def validate_student_id(value):
    return len(value) == 9 or len(value) == 8


def normalize_email(email):
    email = email.lower()
    username, domain = email.split("@")
    if domain == "gmail.com":
        username = username.replace(".", "")
    return f"{username}@{domain}"
