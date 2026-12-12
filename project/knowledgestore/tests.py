from django.test import TestCase
from .models import Book


class ShopCategoryFilterTests(TestCase):
    def setUp(self):
        self.philosophy_book = Book.objects.create(
            title="The Republic",
            author="Plato",
            price=24,
            category="philosophy",
        )
        self.poetry_book = Book.objects.create(
            title="Leaves of Grass",
            author="Walt Whitman",
            price=24,
            category="poetry",
        )
        self.islamic_book = Book.objects.create(
            title="رياض الصالحين",
            author="الإمام النووي",
            price=90,
        )

    def test_shop_filters_by_one_category(self):
        response = self.client.get("/shop/", {"category": "philosophy"})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(list(response.context["books"]), [self.philosophy_book])
        self.assertEqual(response.context["books_count"], 1)

    def test_shop_filters_by_multiple_categories_and_keeps_search(self):
        response = self.client.get(
            "/shop/",
            {"category": ["philosophy", "poetry"], "q": "The"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertCountEqual(
            response.context["books"],
            [self.philosophy_book],
        )
        self.assertEqual(response.context["query"], "The")

    def test_shop_displays_uncategorized_filter_as_islamic_studies(self):
        response = self.client.get("/shop/", {"category": "islamic_studies"})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(list(response.context["books"]), [self.islamic_book])
