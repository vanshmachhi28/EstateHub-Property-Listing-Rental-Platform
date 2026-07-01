from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class Property(models.Model):

    PROPERTY_TYPE = [
        ('Apartment', 'Apartment'),
        ('Villa', 'Villa'),
        ('House', 'House'),
        ('Commercial', 'Commercial'),
    ]

    FACING = [
        ('East', 'East'),
        ('West', 'West'),
        ('North', 'North'),
        ('South', 'South'),
    ]

    BHK = [
        (1, '1 BHK'),
        (2, '2 BHK'),
        (3, '3 BHK'),
        (4, '4 BHK'),
    ]

    title = models.CharField(max_length=200)
    city = models.CharField(max_length=100)
    property_type = models.CharField(max_length=20, choices=PROPERTY_TYPE)
    bhk = models.IntegerField(choices=BHK)
    price = models.IntegerField()
    carpet_area = models.IntegerField()
    facing = models.CharField(max_length=10, choices=FACING)
    balcony = models.BooleanField(default=False)
    sqft = models.IntegerField()

    # COVER IMAGE (ONLY 1)
    cover_image = models.ImageField(
        upload_to='properties/cover/',
        blank=True,
        null=True
    )

    description = models.TextField()

    created_at = models.DateTimeField(auto_now_add=True)

     # RENT FIELDS
    is_for_rent = models.BooleanField(default=False)
    monthly_rent = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    availability_status = models.CharField(
        max_length=20,
        choices=[
            ('Available', 'Available'),
            ('Requested', 'Requested'),
            ('Rented', 'Rented'),
        ],
        default='Available'
    )

    def __str__(self):
        return self.title




class RentRequest(models.Model):
    property = models.ForeignKey(Property, on_delete=models.CASCADE)
    tenant = models.ForeignKey(User, on_delete=models.CASCADE)
    requested_on = models.DateTimeField(auto_now_add=True)

    status = models.CharField(
        max_length=20,
        choices=[
            ('Pending', 'Pending'),
            ('Approved', 'Approved'),
            ('Rejected', 'Rejected')
        ],
        default='Pending'
    )

    def __str__(self):
        return f"{self.property.title} - {self.tenant.username}"




class RentAgreement(models.Model):
    property = models.ForeignKey(Property, on_delete=models.CASCADE)
    tenant = models.ForeignKey(User, on_delete=models.CASCADE)

    start_date = models.DateField()
    end_date = models.DateField()
    monthly_rent = models.DecimalField(max_digits=10, decimal_places=2)
    security_deposit = models.DecimalField(max_digits=10, decimal_places=2)

    status = models.CharField(
        max_length=20,
        choices=[
            ('Active', 'Active'),
            ('Completed', 'Completed')
        ],
        default='Active'
    )

    def __str__(self):
        return f"Agreement - {self.property.title}"




class RentPayment(models.Model):
    agreement = models.ForeignKey(RentAgreement, on_delete=models.CASCADE)
    month = models.CharField(max_length=20)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    paid_on = models.DateTimeField(auto_now_add=True)
    late_fee = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    is_paid = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.agreement.property.title} - {self.month}"






class PropertyImage(models.Model):
    property = models.ForeignKey(
        Property,
        on_delete=models.CASCADE,
        related_name='gallery'
    )

    image = models.ImageField(
        upload_to='properties/gallery/'
    )

    def __str__(self):
        return f"{self.property.title} Gallery Image"


class WishlistItem(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    property = models.ForeignKey('Property', on_delete=models.CASCADE)

    class Meta:
        unique_together = ('user', 'property')

class ContactQuery(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    subject = models.CharField(max_length=200)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.subject}"







class RentRecord(models.Model):
    property = models.ForeignKey('Property', on_delete=models.CASCADE, related_name='rent_records')
    tenant = models.ForeignKey(User, on_delete=models.CASCADE, related_name='tenant_rents')
    landlord = models.ForeignKey(User, on_delete=models.CASCADE, related_name='landlord_properties')

    monthly_rent = models.DecimalField(max_digits=10, decimal_places=2)
    due_date = models.DateField()
    payment_date = models.DateField(null=True, blank=True)

    is_paid = models.BooleanField(default=False)

    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.property.title} - {self.tenant.username}"



