from django.contrib import admin
from .models import DataListing, Transaction

@admin.register(DataListing)
class DataListingAdmin(admin.ModelAdmin):
    # Changed 'uploaded_at' to 'created_at' to match your model
    list_display = ('title', 'owner', 'category', 'price', 'created_at')
    list_filter = ('category', 'created_at')
    search_fields = ('title', 'owner__username')

@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    # Removed 'buyer_email' and 'status' (replaced with 'verified')
    list_display = ('listing', 'buyer', 'verified', 'timestamp')
    list_filter = ('verified', 'timestamp')