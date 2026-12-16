"""
Populate the database with the bookstore catalog.

Run from the Django project directory with:
    python knowledgestore/popultatebd.py
"""

import os
import sys
from pathlib import Path

import django


PROJECT_DIR = Path(__file__).resolve().parents[1]

if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "project.settings")
django.setup()

from knowledgestore.models import Book


STATIC_IMAGE_BASE = "/static/knowledgestore/images"


def static_image(filename):
    return f"{STATIC_IMAGE_BASE}/{filename}"


BOOKS_DATA = [
    {"title": "صحيح البخاري", "author": "الإمام البخاري", "price": 130.0, "urlimg": static_image("bokhari.png")},
    {"title": "صحيح مسلم", "author": "الإمام مسلم", "price": 150.0, "urlimg": static_image("moslim.jpg")},
    {"title": "سنن أبي داود", "author": "الإمام أبو داود", "price": 180.0, "urlimg": static_image("SunanAbiDaoud.jpg")},
    {"title": "جامع الترمذي", "author": "الإمام الترمذي", "price": 120.0, "urlimg": static_image("images.jpg")},
    {"title": "سنن النسائي", "author": "الإمام النسائي", "price": 140.0, "urlimg": static_image("SunanAlNisaee.jpg")},
    {"title": "سنن ابن ماجه", "author": "الإمام ابن ماجه", "price": 99.0, "urlimg": static_image("ibn maja.jpg")},
    {"title": "موطأ الإمام مالك", "author": "الإمام مالك بن أنس", "price": 28.0, "urlimg": static_image("Mowata.jpg")},
    {"title": "رياض الصالحين", "author": "الإمام النووي", "price": 90.0, "urlimg": static_image("رياض_الصالحين.jpg")},
    {"title": "الأربعون النووية", "author": "الإمام النووي", "price": 12.0, "urlimg": static_image("6740315.jpg")},
    {"title": "الأذكار", "author": "الإمام النووي", "price": 22.0, "urlimg": static_image("adhkar.jpg")},
    {"title": "بلوغ المرام", "author": "ابن حجر العسقلاني", "price": 20.0, "urlimg": static_image("549_blugalmaram_alaskalni.jpg")},
    {"title": "فتح الباري شرح صحيح البخاري", "author": "ابن حجر العسقلاني", "price": 550.0, "urlimg": static_image("fathalbari.jpg")},
    {"title": "تفسير ابن كثير", "author": "الإمام ابن كثير", "price": 48.0, "urlimg": static_image("tafssir.jpg")},
    {"title": "زاد المعاد", "author": "ابن قيم الجوزية", "price": 32.0, "urlimg": static_image("zad elamad.jpg")},
    {"title": "مدارج السالكين", "author": "ابن قيم الجوزية", "price": 34.0, "urlimg": static_image("مدارج-السالكين-لابن-القيم.webp")},
    {"title": "الوابل الصيب", "author": "ابن قيم الجوزية", "price": 18.0, "urlimg": static_image("الوابل_الصيب_من_الكلم_الطيب.jpg")},
    {"title": "الفوائد", "author": "ابن قيم الجوزية", "price": 39.0, "urlimg": static_image("كتاب_الفوائد.jpg")},
    {"title": "إغاثة اللهفان", "author": "ابن قيم الجوزية", "price": 29.0, "urlimg": static_image("ighatha.jpg")},
    {"title": "كتاب التوحيد", "author": "محمد بن عبد الوهاب", "price": 15.0, "urlimg": static_image("tawhiid.jpg")},
    {"title": "كشف الشبهات", "author": "محمد بن عبد الوهاب", "price": 14.0, "urlimg": static_image("Pages-from-شرح-كشف-الشبهات-مجلد-1445-FB_50-scaled.jpg")},
    {"title": "العقيدة الطحاوية", "author": "الإمام الطحاوي", "price": 18.0, "urlimg": static_image("ata7awia.jpg")},
    {"title": "اقتضاء الصراط المستقيم", "author": "ابن تيمية", "price": 30.0, "urlimg": static_image("30060020.jpg")},
    {"title": "منهاج المسلم", "author": "أبو بكر جابر الجزائري", "price": 23.0, "urlimg": static_image("minhaj.jpg")},
    {"title": "فقه السنة", "author": "السيد سابق", "price": 27.0, "urlimg": static_image("فقه-السنة-1-scaled.webp-64bf9bb81dfa9.webp")},
    {"title": "الرحيق المختوم", "author": "صفي الرحمن المباركفوري", "price": 24.0, "urlimg": static_image("Arraheek_Almakhtoom.jpg")},
    {"title": "السيرة النبوية لابن هشام", "author": "ابن هشام", "price": 31.0, "urlimg": static_image("SeeretIbenHisham.jpg")},
    {"title": "الشمائل المحمدية", "author": "الإمام الترمذي", "price": 21.0, "urlimg": static_image("shamail.jpg")},
    {"title": "العقيدة الواسطية", "author": "ابن تيمية", "price": 20.0, "urlimg": static_image("alwasitiya.jpg")},
    {"title": "الشفا بتعريف حقوق المصطفى", "author": "القاضي عياض", "price": 26.0, "urlimg": static_image("shifa.jpg")},
    {"title": "إحياء علوم الدين", "author": "الإمام الغزالي", "price": 120.0, "urlimg": static_image("ihya.jpg")},
    {"title": "Don Quixote", "author": "Miguel de Cervantes", "price": 42.0, "category": "classic_literature", "urlimg": static_image("covers/don-quixote.png")},
    {"title": "Pride and Prejudice", "author": "Jane Austen", "price": 28.0, "category": "classic_literature", "urlimg": static_image("covers/pride-and-prejudice.png")},
    {"title": "Jane Eyre", "author": "Charlotte Brontë", "price": 31.0, "category": "classic_literature", "urlimg": static_image("covers/jane-eyre.png")},
    {"title": "Moby-Dick", "author": "Herman Melville", "price": 36.0, "category": "classic_literature", "urlimg": static_image("covers/moby-dick.png")},
    {"title": "The Count of Monte Cristo", "author": "Alexandre Dumas", "price": 48.0, "category": "classic_literature", "urlimg": static_image("covers/the-count-of-monte-cristo.png")},
    {"title": "The Republic", "author": "Plato", "price": 24.0, "category": "philosophy", "urlimg": static_image("covers/the-republic.png")},
    {"title": "Meditations", "author": "Marcus Aurelius", "price": 19.0, "category": "philosophy", "urlimg": static_image("covers/meditations.png")},
    {"title": "Nicomachean Ethics", "author": "Aristotle", "price": 26.0, "category": "philosophy", "urlimg": static_image("covers/nicomachean-ethics.png")},
    {"title": "Discourse on Method", "author": "René Descartes", "price": 22.0, "category": "philosophy", "urlimg": static_image("covers/discourse-on-method.png")},
    {"title": "The Social Contract", "author": "Jean-Jacques Rousseau", "price": 25.0, "category": "philosophy", "urlimg": static_image("covers/the-social-contract.png")},
    {"title": "The Kite Runner", "author": "Khaled Hosseini", "price": 38.0, "category": "modern_fiction", "urlimg": static_image("covers/the-kite-runner.png")},
    {"title": "A Thousand Splendid Suns", "author": "Khaled Hosseini", "price": 39.0, "category": "modern_fiction", "urlimg": static_image("covers/a-thousand-splendid-suns.png")},
    {"title": "The Book Thief", "author": "Markus Zusak", "price": 35.0, "category": "modern_fiction", "urlimg": static_image("covers/the-book-thief.png")},
    {"title": "The Alchemist", "author": "Paulo Coelho", "price": 29.0, "category": "modern_fiction", "urlimg": static_image("covers/the-alchemist.png")},
    {"title": "The Midnight Library", "author": "Matt Haig", "price": 37.0, "category": "modern_fiction", "urlimg": static_image("covers/the-midnight-library.png")},
    {"title": "Leaves of Grass", "author": "Walt Whitman", "price": 24.0, "category": "poetry", "urlimg": static_image("covers/leaves-of-grass.png")},
    {"title": "The Raven and Other Poems", "author": "Edgar Allan Poe", "price": 18.0, "category": "poetry", "urlimg": static_image("covers/the-raven-and-other-poems.png")},
    {"title": "Songs of Innocence and of Experience", "author": "William Blake", "price": 21.0, "category": "poetry", "urlimg": static_image("covers/songs-of-innocence-and-of-experience.png")},
    {"title": "The Waste Land", "author": "T. S. Eliot", "price": 20.0, "category": "poetry", "urlimg": static_image("covers/the-waste-land.png")},
    {"title": "The Prophet", "author": "Kahlil Gibran", "price": 23.0, "category": "poetry", "urlimg": static_image("covers/the-prophet.png")},
]


def populate_database():
    print("=" * 60)
    print("POPULATING DATABASE WITH BOOKS")
    print("=" * 60)
    print()

    created_count = 0
    updated_count = 0
    removed_duplicates_count = 0

    for book_data in BOOKS_DATA:
        matching_books = Book.objects.filter(title=book_data["title"]).order_by("id")
        category = book_data.get("category", "islamic_studies")

        if matching_books.exists():
            book = matching_books.first()
            duplicates = matching_books.exclude(id=book.id)
            duplicate_count = duplicates.count()

            if duplicate_count:
                duplicates.delete()
                removed_duplicates_count += duplicate_count

            book.author = book_data["author"]
            book.price = book_data["price"]
            book.urlimg = book_data.get("urlimg", "")
            book.category = category
            book.save(update_fields=["author", "price", "urlimg", "category"])
            created = False
        else:
            book = Book.objects.create(
                title=book_data["title"],
                author=book_data["author"],
                price=book_data["price"],
                urlimg=book_data.get("urlimg", ""),
                category=category,
            )
            created = True

        if created:
            print(f"Created: {book.title} - {book.author}")
            created_count += 1
        else:
            print(f"Updated: {book.title} - {book.author}")
            updated_count += 1

    print()
    print("=" * 60)
    print("SUMMARY:")
    print(f"  - Created: {created_count} books")
    print(f"  - Updated: {updated_count} books")
    print(f"  - Removed duplicates: {removed_duplicates_count} books")
    print(f"  - Total in database: {Book.objects.count()} books")
    print("=" * 60)
    print()
    print("Database populated successfully!")


if __name__ == "__main__":
    populate_database()
