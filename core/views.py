import os  # Added to check file extensions
import urllib.parse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum, Q
from .models import DataListing, Transaction

# --- AUTH & NAV ---
def welcome(request):
    return render(request, 'welcome.html')

@login_required(login_url='login')
def home(request):
    return render(request, 'index.html')

def signup_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = UserCreationForm()
    return render(request, 'signup.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('home')
    else:
        form = AuthenticationForm()
    return render(request, 'login.html', {'form': form})

def logout_view(request):
    logout(request)
    return redirect('welcome')

# --- SELLER LOGIC ---
@login_required(login_url='login')
def sell_page(request):
    user_listings = DataListing.objects.filter(owner=request.user)
    upload_count = user_listings.count()
    total_revenue = Transaction.objects.filter(listing__owner=request.user).aggregate(Sum('listing__price'))['listing__price__sum'] or 0

    if request.method == 'POST':
        title = request.POST.get('title')
        category = request.POST.get('category')
        file_type = request.POST.get('file_type')  # e.g., 'CSV', 'JSON', 'PDF', 'XLSX'
        data_file = request.FILES.get('data_file')

        # --- REFINED FILE VALIDATION ---
        if data_file:
            # Get the actual file extension (e.g., csv, pdf, xlsx)
            ext = os.path.splitext(data_file.name)[1].lower().replace('.', '')
            
            # Simplified Comparison: 
            # We compare the selected choice (lowercased) to the actual extension.
            if ext != file_type.lower():
                # Cleaner message as requested:
                messages.error(request, f"Format mismatch: You selected {file_type} but uploaded a {ext} file.")
                return redirect('sell')
        # -------------------------------

        DataListing.objects.create(
            owner=request.user,
            title=title,
            category=category,
            file_type=file_type,
            price=request.POST.get('price'),
            upi_id=request.POST.get('upi_id'),
            contact_email=request.POST.get('contact_email'), 
            data_file=data_file
        )
        messages.success(request, "Listing live!")
        return redirect('sell')

    return render(request, 'seller.html', {
        'upload_count': upload_count,
        'total_revenue': total_revenue,
        'my_listings': user_listings,
        'categories': DataListing.CATEGORY_CHOICES,
    })

# --- BUYER LOGIC ---
@login_required(login_url='login')
def buyer_page(request):
    query = request.GET.get('q', '').strip()
    cat_code = request.GET.get('category', '').strip()
    unlock_id = request.GET.get('unlock')
    
    listings = DataListing.objects.exclude(owner=request.user).order_by('-created_at')

    if cat_code:
        listings = listings.filter(category=cat_code)
    
    if query:
        listings = listings.filter(
            Q(title__icontains=query) | Q(category__icontains=query)
        )

    qr_url = None
    unlocked_item = None
    if unlock_id:
        unlocked_item = get_object_or_404(DataListing, id=unlock_id)
        upi_payload = f"upi://pay?pa={unlocked_item.upi_id}&pn=InfoPay&am={unlocked_item.price}&cu=INR"
        qr_url = f"https://api.qrserver.com/v1/create-qr-code/?size=200x200&data={urllib.parse.quote(upi_payload)}"

    if request.method == 'POST':
        listing_id = request.POST.get('listing_id')
        listing = get_object_or_404(DataListing, id=listing_id)
        Transaction.objects.create(
            listing=listing, 
            buyer=request.user, 
            receipt=request.FILES.get('receipt')
        )
        messages.success(request, "Payment submitted! Access will be granted upon verification.")
        return redirect('buy')

    history = Transaction.objects.filter(buyer=request.user)
    
    return render(request, 'buyer.html', {
        'listings': listings,
        'unlocked_item': unlocked_item,
        'qr_url': qr_url,
        'history': history,
        'categories': DataListing.CATEGORY_CHOICES,
        'selected_category': cat_code,
    })