import os
import unittest
from datetime import date, timedelta

os.environ["DATABASE_URL"] = "sqlite:///:memory:"  # never touches your real data

from app import app
from models import Equipment, GearRequest, db
from seed import load_gear


class AppTests(unittest.TestCase):
    def setUp(self):
        app.config["TESTING"] = True
        self.ctx = app.app_context()
        self.ctx.push()
        db.drop_all()
        db.create_all()
        load_gear()
        self.client = app.test_client()
        self.item = Equipment.query.filter_by(name="Rodecaster Pro II Podcast Kit").one()

    def tearDown(self):
        db.session.remove()
        self.ctx.pop()

    def submit(self, name="Test User", days=2):
        self.client.post(f"/cart/add/{self.item.id}")
        return self.client.post("/request", data={
            "borrower_name": name, "project": "Game broadcast",
            "due_date": (date.today() + timedelta(days=days)).isoformat(),
        }, follow_redirects=True)

    def sign_in(self):
        self.client.post("/staff/login", data={"passcode": "mmgstaff"})

    def test_search_and_filter(self):
        page = self.client.get("/?search=rodecaster&category=Audio").get_data(as_text=True)
        self.assertIn("Rodecaster", page)
        self.assertNotIn("Canon EF 50mm", page)

    def test_staff_pages_require_sign_in(self):
        self.assertEqual(self.client.get("/staff").status_code, 302)

    def test_past_due_date_rejected(self):
        self.submit(days=-1)
        self.assertEqual(GearRequest.query.count(), 0)

    def test_approve_then_return_updates_stock(self):
        self.submit()
        self.assertEqual(self.item.available, 1)  # pending does not take stock
        self.sign_in()
        gear_request = GearRequest.query.one()
        self.client.post(f"/staff/request/{gear_request.id}/approve")
        self.assertEqual(self.item.available, 0)
        self.client.post(f"/staff/return/{gear_request.items[0].id}")
        self.assertEqual(self.item.available, 1)

    def test_cannot_double_book(self):
        self.submit("First")
        self.submit("Second")
        self.sign_in()
        first, second = GearRequest.query.order_by(GearRequest.id).all()
        self.client.post(f"/staff/request/{first.id}/approve")
        self.client.post(f"/staff/request/{second.id}/approve")
        self.assertEqual(second.status, "Pending")
        self.assertEqual(self.item.available, 0)

    def test_every_page_loads(self):
        self.submit()
        self.sign_in()
        self.client.post("/staff/request/1/approve")
        for url in ["/", f"/item/{self.item.id}", "/request", "/my-gear?name=test user",
                    "/staff", "/staff/history", "/staff/inventory", "/staff/login"]:
            self.assertEqual(self.client.get(url).status_code, 200, url)


if __name__ == "__main__":
    unittest.main()