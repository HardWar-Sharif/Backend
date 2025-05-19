import requests
from django.core.management.base import BaseCommand
from payment.models import Transaction
from django.conf import settings


class Command(BaseCommand):

    def handle(self, *args, **kwargs):
        self.stdout.write("Checking in progress...")
        ok_ok = 0
        ok_nok = 0
        nok_ok = 0
        nok_nok = 0

        transactions = Transaction.objects.all()
        for t in transactions:
            u = t.user
            response = requests.post(
                "https://payment.zarinpal.com/pg/v4/payment/verify.json",
                json={
                    "merchant_id": settings.MERCHANT_ID,
                    "amount": t.amount,
                    "authority": t.authority,
                },
                timeout=10,
            )

            history = t.status
            data = response.json().get("data")
            if ("message" in data and data["message"] in ["Verified", "Paid"]) or (
                "code" in data and data["code"] in [100, 101]
            ):
                try:
                    t.ref_id = data["ref_id"]
                    t.card_pan = data["card_pan"]
                    t.card_hash = data["card_hash"]
                    t.fee = data["fee"]
                    t.status = "success"
                    t.save()
                    u.has_paid = True
                    u.save()
                    self.stdout.write(
                        f"{u.email} - {t.authority}: OK | previous status: {history}"
                    )
                except:
                    self.stdout.write(
                        f"{u.email} - {t.authority}: OK (error updating) | previous status: {history}"
                    )
                    self.stdout.write(data)
                    self.stdout.write("----------")
            else:
                try:
                    t.status = "failed"
                    t.save()
                    self.stdout.write(
                        f"{u.email} - {t.authority}: NOK | previous status: {history}"
                    )
                except:
                    self.stdout.write(
                        f"{u.email} - {t.authority}: NOK (error updating) | previous status: {history}"
                    )
                    self.stdout.write(data)
                    self.stdout.write("----------")

        if t.status and history:
            ok_ok += 1
        elif t.status and not history:
            ok_nok += 1
        elif not t.status and history:
            nok_ok += 1
        else:
            nok_nok += 1

        self.stdout.write(f"not changed:\n    OK: {ok_ok}\n    NOK: {nok_nok}")
        self.stdout.write(f"has changed:\n    to OK: {ok_nok}\n    to NOK: {nok_ok}")
