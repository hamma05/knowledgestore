import hashlib
import time
from builtins import TypeError

from django.db import models
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.template.loader import render_to_string
from django.urls import reverse
from django.views.decorators.http import require_GET, require_POST
from django.contrib import auth
from django.contrib.auth.decorators import login_required
from .models import Book, Commande, CommandeBooks, Panier, User
from .forms import AddressForm
from .ratelimit import rate_limit


# Create your views here.
def home(request):
    featured_books = Book.objects.all()[:4]
    carousel_books = Book.objects.order_by('-id')[:8]
    context = {
        'featured_books': featured_books,
        'carousel_books': carousel_books,
        'books_count': Book.objects.count(),
    }
    return render(request, 'acceuil.html', context)


def books_matching_query(query):
    return Book.objects.filter(
        models.Q(title__icontains=query) | models.Q(author__icontains=query)
    )


def shop(request):
    query = request.GET.get('q', '')
    selected_categories = [
        category
        for category in request.GET.getlist('category')
        if category in dict(Book.CATEGORY_CHOICES)
    ]
    selected_price = request.GET.get('price', '')
    selected_sort = request.GET.get('sort', 'curated')
    books = books_matching_query(query) if query else Book.objects.all()
    if selected_categories:
        books = books.filter(category__in=selected_categories)
    price_ranges = {
        'under_10': {'price__lt': 10},
        '10_to_30': {'price__gte': 10, 'price__lt': 30},
        '30_to_50': {'price__gte': 30, 'price__lt': 50},
        '50_to_80': {'price__gte': 50, 'price__lt': 80},
        '80_to_100': {'price__gte': 80, 'price__lte': 100},
        'over_100': {'price__gt': 100},
    }
    if selected_price in price_ranges:
        books = books.filter(**price_ranges[selected_price])
    else:
        selected_price = ''

    sort_options = {
        'curated': ('id',),
        'newest': ('-id',),
        'price_asc': ('price', 'id'),
        'price_desc': ('-price', 'id'),
    }
    if selected_sort not in sort_options:
        selected_sort = 'curated'
    books = books.order_by(*sort_options[selected_sort])

    context = {
        'books': books,
        'books_count': books.count(),
        'query': query,
        'category_choices': Book.CATEGORY_CHOICES,
        'selected_categories': selected_categories,
        'selected_price': selected_price,
        'selected_sort': selected_sort,
    }
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({
            'html': render_to_string('shopi/_book_grid.html', context, request),
            'books_count': context['books_count'],
            'query': query,
        })
    return render(request, 'shopi/shop.html', context)


@require_GET
def search_suggestions(request):
    query = request.GET.get('q', '').strip()
    results = []
    if query:
        books = books_matching_query(query).order_by('title')[:5]
        results = [
            {
                'title': book.title,
                'author': book.author,
                'price': str(book.price),
                'image': book.image.url if book.image else book.urlimg,
                'url': reverse('book_detail', args=[book.id]),
            }
            for book in books
        ]
    return JsonResponse({'results': results})


def book_detail(request, book_id):
    book = get_object_or_404(Book, id=book_id)
    return render(request, 'shopi/book_detail.html', {'book': book})


@login_required(login_url='login')
def panier(request, id):
    if request.user.id != id:
        return redirect('panier', id=request.user.id)

    user = request.user
    panier_items = Panier.objects.filter(user=user).select_related('book')
    context = {
        'user': user,
        'panier_items': panier_items,
    }
    return render(request, 'shopi/panier.html', context)


@login_required(login_url='login')
def commande(request,id):
    if request.user.id != id:
        return redirect('commande', id=request.user.id)

    user = request.user
    commandes = Commande.objects.filter(user=user)
    usercommandes = CommandeBooks.objects.filter(commande__in=commandes).select_related('book', 'commande')

    context = {
        'user': user,
        'commandes': usercommandes,
    }

    return render(request, 'shopi/commande.html', context)



def login(request):
    if request.user.is_authenticated:
        return redirect('shop')

    # Check for brute force protection
    login_attempts = 0
    try:
        login_attempts = int(request.session.get('_login_attempts', 0))
    except (ValueError, TypeError):
        login_attempts = 0
    if login_attempts >= 5:
        locked_until = request.session.get('_login_locked_until', 0)
        try:
            locked_until = int(locked_until)
        except (ValueError, TypeError):
            locked_until = 0
        if locked_until and locked_until > int(time.time()):
            return render(request, 'login.html', {
                'error': 'Account locked.',
                'locked_until': locked_until,
            })

    context = {}
    if request.method == 'POST':
        if not rate_limit(request, 'login', max_requests=5, window_seconds=300):
            context = {
                'error': 'Too many attempts. Please try again in a few minutes.',
            }
            return render(request, 'login.html', context)

        username = request.POST.get('username')
        password = request.POST.get('password')
        user = auth.authenticate(request, username=username, password=password)
        if user is not None:
            auth.login(request, user)
            request.session['_login_attempts'] = 0
            return redirect('shop')
        else:
            try:
                login_attempts = int(request.session.get('_login_attempts', 0)) + 1
            except (ValueError, TypeError):
                login_attempts = 1
            request.session['_login_attempts'] = login_attempts
            if login_attempts >= 5:
                request.session['_login_locked_until'] = int(time.time()) + 3600
            context = {
                'username': username,
                'error': 'Incorrect username or password.',
                'locked_until': request.session.get('_login_locked_until'),
            }

    return render(request, 'login.html', context)

@require_POST
def logout(request):
    auth.logout(request)
    return redirect('login')

def register(request):
    context = {}
    if request.method == 'POST':
        if not rate_limit(request, 'register', max_requests=3, window_seconds=600):
            context = {
                'error': 'Too many registrations. Please try again later.',
            }
            return render(request, 'register.html', context)

        email = request.POST.get('email')
        username = request.POST.get('username')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        address = request.POST.get('address', '').strip()
        code_postal = request.POST.get('code_postal', '').strip()
        context = {
            'email': email,
            'username': username,
            'address': address,
            'code_postal': code_postal,
        }

        if password != confirm_password:
            context['error'] = "Passwords do not match."
            return render(request, 'register.html', context)

        if len(password) < 8:
            context['error'] = "Password must be at least 8 characters."
            return render(request, 'register.html', context)

        if username.lower() == password.lower():
            context['error'] = "Password cannot match your username."
            return render(request, 'register.html', context)

        if User.objects.filter(username=username).exists():
            context['error'] = "Username already exists."
            return render(request, 'register.html', context)

        if User.objects.filter(email=email).exists():
            context['error'] = "Email already exists."
            return render(request, 'register.html', context)

        user = User.objects.create_user(username=username, email=email, password=password)
        user.address = address
        user.code_postal = code_postal
        user.phone_number = request.POST.get('phone', '').strip()
        user.save()
        auth.login(request, user)
        return redirect('shop')

    return render(request, 'register.html', context)

@login_required(login_url='login')
@require_POST
def ajouter_au_panier(request, item_id):
    book = get_object_or_404(Book, id=item_id)
    panier_item, created = Panier.objects.get_or_create(user=request.user, book=book)
    if not created:
        panier_item.quantity += 1
        panier_item.save(update_fields=['quantity'])

    return redirect('panier', id=request.user.id)

@login_required(login_url='login')
def adresse(request, item_id):
    panier_item = get_object_or_404(
        Panier.objects.select_related('book'),
        id=item_id,
        user=request.user,
    )

    if request.method == 'POST':
        user_address = request.user.address or ''
        commande = Commande.objects.create(
            user=request.user,
            adresse=user_address,
        )
        CommandeBooks.objects.create(
            commande=commande,
            book=panier_item.book,
            quantity=panier_item.quantity,
        )
        panier_item.delete()
        return redirect('commande', id=request.user.id)

    context = {
        'panier_item': panier_item,
    }
    return render(request, 'shopi/adresse.html', context)

@login_required(login_url='login')
@require_POST
def supprimer_du_panier(request, item_id):
    panier_item = get_object_or_404(
        Panier,
        id=item_id,
        user=request.user,
    )
    panier_item.delete()
    return redirect('panier', id=request.user.id)


@login_required(login_url='login')
def pass_commande(request, item_id):
    return redirect('adresse', item_id=item_id)


@login_required(login_url='login')
def saved_addresses(request):
    context = {
        'user': request.user,
    }
    return render(request, 'shopi/saved_addresses.html', context)


@login_required(login_url='login')
def add_address(request):
    if request.method == 'POST':
        form = AddressForm(request.POST)
        if form.is_valid():
            user = request.user
            user.address = form.cleaned_data['address']
            user.code_postal = form.cleaned_data['code_postal']
            user.phone_number = form.cleaned_data['phone_number']
            user.save()
            return redirect('saved_addresses')
    else:
        form = AddressForm()
    return render(request, 'shopi/address_form.html', {'form': form, 'title': 'Add Address'})


@login_required(login_url='login')
def edit_address(request):
    if request.method == 'POST':
        form = AddressForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            return redirect('saved_addresses')
    else:
        form = AddressForm(instance=request.user)
    return render(request, 'shopi/address_form.html', {'form': form, 'title': 'Edit Address'})


@login_required(login_url='login')
@require_POST
def delete_address(request):
    user = request.user
    user.address = ''
    user.code_postal = ''
    user.phone_number = ''
    user.save()
    return redirect('saved_addresses')


@login_required(login_url='login')
def order_history(request):
    commandes = Commande.objects.filter(user=request.user).order_by('-date_commande')
    commande_items = CommandeBooks.objects.filter(commande__in=commandes).select_related('book', 'commande')
    context = {
        'commandes': commandes,
        'commande_items': commande_items,
    }
    return render(request, 'shopi/order_history.html', context)


def authors(request):
    author_names = Book.objects.values_list('author', flat=True).distinct().order_by('author')
    authors = [
        {
            'name': author,
            'image': 'knowledgestore/images/authors/{}.svg'.format(
                hashlib.sha256(author.encode('utf-8')).hexdigest()[:16]
            ),
        }
        for author in author_names
    ]
    context = {
        'authors': authors,
    }
    return render(request, 'shopi/authors.html', context)


def author_books(request, author_name):
    books = Book.objects.filter(author=author_name)
    context = {
        'author_name': author_name,
        'books': books,
    }
    return render(request, 'shopi/author_books.html', context)


@login_required(login_url='login')
@require_POST
def supprimer_du_commande(request, item_id):
    commande_item = get_object_or_404(
        CommandeBooks.objects.select_related('commande'),
        id=item_id,
        commande__user=request.user,
    )
    commande = commande_item.commande
    commande_item.delete()

    if not CommandeBooks.objects.filter(commande=commande).exists():
        commande.delete()

    return redirect('commande', id=request.user.id)
