from django.db import models
from django.contrib.auth.models import User

class DataListing(models.Model):
    CATEGORY_CHOICES = [
        ('tech', 'Technology'),
        ('health', 'Healthcare'),
        ('finance', 'Finance'),
        ('edu', 'Education'),
        ('research', 'General Research'),
    ]
    
    # Standardized to match the values passed from your seller.html form
    FILE_TYPES = [
        ('CSV', 'CSV Dataset'),
        ('JSON', 'JSON File'),
        ('PDF', 'PDF Report'),
        ('XLSX', 'Excel (XLSX)'),
        ('TXT', 'Text (TXT)'),
        ('ZIP', 'Compressed Archive'),
    ]

    owner = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=255)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    # Using the standardized FILE_TYPES choices
    file_type = models.CharField(max_length=10, choices=FILE_TYPES, default='CSV')
    price = models.DecimalField(max_digits=10, decimal_places=2)
    data_file = models.FileField(upload_to='datasets/')
    upi_id = models.CharField(max_length=100)
    contact_email = models.EmailField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

class Transaction(models.Model):
    listing = models.ForeignKey(DataListing, on_delete=models.CASCADE)
    buyer = models.ForeignKey(User, on_delete=models.CASCADE)
    receipt = models.ImageField(upload_to='receipts/')
    # Verified status determines if the 'Download' button shows up for the buyer
    verified = models.BooleanField(default=False)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.buyer.username} bought {self.listing.title}"