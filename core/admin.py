from pyexpat.errors import messages
from django.contrib import admin
from django.shortcuts import get_object_or_404, redirect
from .models import ContactQuery, Property, PropertyImage, RentAgreement, RentRequest, WishlistItem, RentRecord
from django.contrib.admin.views.decorators import staff_member_required
from datetime import date, timedelta









class PropertyImageInline(admin.TabularInline):
    model = PropertyImage
    extra = 1

@admin.register(Property)
class PropertyAdmin(admin.ModelAdmin):
    list_display = ('title', 'city', 'bhk', 'price', 'created_at')
    inlines = [PropertyImageInline]

admin.site.register(WishlistItem)


@admin.register(ContactQuery)
class ContactQueryAdmin(admin.ModelAdmin):
    list_display = ('user','user_email', 'subject','short_message', 'created_at')
    search_fields=('user__username','user__email','subject')
    list_filter=('created_at',)

    def short_message(self,obj):
        return obj.message[:40]

    def user_email(self,obj):
        return obj.user.email
    
    user_email.short_description="Email"



@admin.register(RentRecord)
class RentRecordAdmin(admin.ModelAdmin):
    list_display = ('property', 'tenant', 'landlord', 'monthly_rent', 'due_date', 'is_paid')
    list_filter = ('is_paid', 'due_date')
    search_fields = ('property__title', 'tenant__username')

