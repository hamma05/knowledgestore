import hashlib

from django.test import TestCase
from django.templatetags.static import static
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


class ShopPriceFilterTests(TestCase):
    def setUp(self):
        self.books_by_price = {}
        for price in (9.99, 10, 29.99, 30, 49.99, 50, 79.99, 80, 100, 100.01):
            self.books_by_price[price] = Book.objects.create(
                title=f"Book {price} TND",
                author="Test Author",
                price=price,
            )

    def test_shop_filters_prices_in_tnd_ranges(self):
        expected_results = {
            "under_10": [self.books_by_price[9.99]],
            "10_to_30": [self.books_by_price[10], self.books_by_price[29.99]],
            "30_to_50": [self.books_by_price[30], self.books_by_price[49.99]],
            "50_to_80": [self.books_by_price[50], self.books_by_price[79.99]],
            "80_to_100": [self.books_by_price[80], self.books_by_price[100]],
            "over_100": [self.books_by_price[100.01]],
        }

        for price_range, expected_books in expected_results.items():
            with self.subTest(price_range=price_range):
                response = self.client.get("/shop/", {"price": price_range})

                self.assertEqual(response.status_code, 200)
                self.assertCountEqual(response.context["books"], expected_books)
                self.assertEqual(response.context["selected_price"], price_range)

    def test_shop_combines_price_category_and_search_filters(self):
        book = self.books_by_price[50]
        book.category = "philosophy"
        book.save(update_fields=["category"])

        response = self.client.get(
            "/shop/",
            {"price": "50_to_80", "category": "philosophy", "q": "Book 50"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(list(response.context["books"]), [book])

    def test_invalid_price_filter_does_not_filter_catalog(self):
        response = self.client.get("/shop/", {"price": "not-a-range"})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["books_count"], 10)
        self.assertEqual(response.context["selected_price"], "")


class ShopSortingTests(TestCase):
    def setUp(self):
        self.first_book = Book.objects.create(
            title="First Book",
            author="Author",
            price=30,
        )
        self.second_book = Book.objects.create(
            title="Second Book",
            author="Author",
            price=10,
        )
        self.third_book = Book.objects.create(
            title="Third Book",
            author="Author",
            price=20,
        )

    def test_shop_sorts_by_each_available_option(self):
        expected_orders = {
            "curated": [self.first_book, self.second_book, self.third_book],
            "newest": [self.third_book, self.second_book, self.first_book],
            "price_asc": [self.second_book, self.third_book, self.first_book],
            "price_desc": [self.first_book, self.third_book, self.second_book],
        }

        for sort_option, expected_books in expected_orders.items():
            with self.subTest(sort=sort_option):
                response = self.client.get("/shop/", {"sort": sort_option})

                self.assertEqual(response.status_code, 200)
                self.assertEqual(list(response.context["books"]), expected_books)
                self.assertEqual(response.context["selected_sort"], sort_option)

    def test_shop_preserves_filters_when_sorting(self):
        self.first_book.category = "philosophy"
        self.first_book.save(update_fields=["category"])

        response = self.client.get(
            "/shop/",
            {
                "sort": "price_asc",
                "price": "30_to_50",
                "category": "philosophy",
                "q": "First",
            },
        )

        self.assertEqual(list(response.context["books"]), [self.first_book])
        self.assertEqual(response.context["query"], "First")
        self.assertEqual(response.context["selected_categories"], ["philosophy"])
        self.assertEqual(response.context["selected_price"], "30_to_50")

    def test_invalid_sort_falls_back_to_curated_order(self):
        response = self.client.get("/shop/", {"sort": "unsupported"})

        self.assertEqual(
            list(response.context["books"]),
            [self.first_book, self.second_book, self.third_book],
        )
        self.assertEqual(response.context["selected_sort"], "curated")


class SearchSuggestionsTests(TestCase):
    def setUp(self):
        self.book = Book.objects.create(
            title="The Republic",
            author="Plato",
            price=24,
            urlimg="/static/republic.png",
        )

    def test_suggestions_search_book_titles_and_authors(self):
        title_response = self.client.get(
            "/search/suggestions/",
            {"q": "repub"},
        )
        author_response = self.client.get(
            "/search/suggestions/",
            {"q": "plato"},
        )

        self.assertEqual(title_response.status_code, 200)
        self.assertEqual(author_response.status_code, 200)
        self.assertEqual(
            title_response.json()["results"][0]["url"],
            f"/book/{self.book.id}/",
        )
        self.assertEqual(
            author_response.json()["results"][0]["title"],
            self.book.title,
        )

    def test_search_page_keeps_the_query_in_the_always_visible_header(self):
        response = self.client.get("/search/", {"q": "repub"})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'aria-label="Search books"')
        self.assertContains(response, 'value="repub"')

    def test_author_search_displays_all_matching_books_in_full_results(self):
        author_books = [
            Book.objects.create(
                title=f"Jane Austen Book {index}",
                author="Jane Austen",
                price=index,
            )
            for index in range(3)
        ]

        suggestions = self.client.get(
            "/search/suggestions/",
            {"q": "jane austen"},
        )
        results = self.client.get(
            "/search/",
            {"q": "jane austen"},
        )

        self.assertEqual(
            {book["title"] for book in suggestions.json()["results"]},
            {book.title for book in author_books},
        )
        self.assertEqual(
            set(results.context["books"]),
            set(author_books),
        )

    def test_live_author_search_returns_filtered_book_grid(self):
        books_by_author = {
            "Aristotle": [
                Book.objects.create(
                    title="Politics",
                    author="Aristotle",
                    price=25,
                ),
                Book.objects.create(
                    title="Metaphysics",
                    author="Aristotle",
                    price=30,
                ),
            ],
            "Jane Austen": [
                Book.objects.create(
                    title="Pride and Prejudice",
                    author="Jane Austen",
                    price=20,
                ),
                Book.objects.create(
                    title="Emma",
                    author="Jane Austen",
                    price=22,
                ),
            ],
        }
        unrelated_book = Book.objects.create(
            title="The Republic",
            author="Plato",
            price=24,
        )

        for author, expected_books in books_by_author.items():
            with self.subTest(author=author):
                response = self.client.get(
                    "/shop/",
                    {"q": author},
                    HTTP_X_REQUESTED_WITH="XMLHttpRequest",
                )

                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.json()["books_count"], len(expected_books))
                for book in expected_books:
                    self.assertContains(response, book.title)
                self.assertNotContains(response, unrelated_book.title)

    def test_suggestions_are_empty_without_query_and_limited_to_five(self):
        for index in range(6):
            Book.objects.create(
                title=f"Search Result {index}",
                author="Test Author",
                price=index,
            )

        empty_response = self.client.get("/search/suggestions/")
        results_response = self.client.get(
            "/search/suggestions/",
            {"q": "search result"},
        )

        self.assertEqual(empty_response.json(), {"results": []})
        self.assertEqual(len(results_response.json()["results"]), 5)


class AuthorGalleryTests(TestCase):
    def test_authors_page_renders_local_named_artwork(self):
        Book.objects.create(
            title="A Book by Jane Austen",
            author="Jane Austen",
            price=25,
        )

        response = self.client.get("/authors/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.context["authors"],
            [{
                "name": "Jane Austen",
                "image": "knowledgestore/images/authors/"
                + hashlib.sha256(b"Jane Austen").hexdigest()[:16]
                + ".svg",
            }],
        )
        self.assertContains(response, "Jane Austen")
        self.assertContains(response, "knowledgestore/images/authors/")
        image_response = self.client.get(static(response.context["authors"][0]["image"]))
        self.assertEqual(image_response.status_code, 200)
        self.assertEqual(image_response["Content-Type"], "image/svg+xml")


class HomeCarouselTests(TestCase):
    def test_home_includes_latest_books_in_carousel(self):
        books = [
            Book.objects.create(
                title=f"Carousel Book {index}",
                author="Test Author",
                price=index,
            )
            for index in range(10)
        ]

        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            list(response.context["carousel_books"]),
            list(reversed(books[-8:])),
        )
        self.assertEqual(list(response.context["featured_books"]), books[:4])
        self.assertContains(response, 'id="home-book-carousel"')
        self.assertContains(response, 'aria-label="Next books"')
        self.assertContains(response, 'aria-label="Search books"')
        self.assertContains(response, "Carousel Book 9")
        self.assertContains(response, "flex-[0_0_100%]")
        self.assertEqual(len(response.context["carousel_books"]), 8)
