import os

from django.core.management.base import BaseCommand
from django.db import connection, transaction


class Command(BaseCommand):
    help = "Create and seed the intentionally vulnerable training data."

    @transaction.atomic
    def handle(self, *args, **options):
        with connection.cursor() as cursor:
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS products (
                    id serial PRIMARY KEY,
                    sku text NOT NULL UNIQUE,
                    name text NOT NULL,
                    price numeric(10,2) NOT NULL
                )
                """
            )
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS training_secrets (
                    secret_name text PRIMARY KEY,
                    secret_value text NOT NULL,
                    display_order integer NOT NULL DEFAULT 0
                )
                """
            )
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS invoices (
                    id integer PRIMARY KEY,
                    owner_name text NOT NULL,
                    title text NOT NULL,
                    total numeric(10,2) NOT NULL,
                    note text NOT NULL
                )
                """
            )

            cursor.execute("TRUNCATE TABLE products RESTART IDENTITY")
            cursor.executemany(
                "INSERT INTO products (sku, name, price) VALUES (%s, %s, %s)",
                [
                    ("LAB-KEYBOARD", "Mechanical keyboard", "89.00"),
                    ("LAB-CABLE", "USB-C cable", "12.50"),
                    ("LAB-HUB", "Network training hub", "54.00"),
                ],
            )
            cursor.execute("TRUNCATE TABLE training_secrets")
            cursor.execute(
                "INSERT INTO training_secrets (secret_name, secret_value, display_order) VALUES (%s, %s, %s)",
                ["quarterly_database_audit", os.environ["FLAG_SQLI"], 1],
            )
            cursor.execute("TRUNCATE TABLE invoices")
            cursor.executemany(
                "INSERT INTO invoices (id, owner_name, title, total, note) VALUES (%s, %s, %s, %s, %s)",
                [
                    (1001, "student", "Lab notebook", "18.00", "Approved for classroom use."),
                    (1002, "administrator", "Restricted audit", "0.00", os.environ["FLAG_IDOR"]),
                ],
            )

        self.stdout.write(self.style.SUCCESS("Training data seeded."))
