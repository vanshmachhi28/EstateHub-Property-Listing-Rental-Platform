from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),

    path('properties/', views.property_list, name='properties'),
    path('properties/<int:pk>/', views.property_detail, name='property_detail'),

    path('wishlist/', views.wishlist, name='wishlist'),
    path('wishlist/add/<int:pk>/', views.add_wishlist, name='add_wishlist'),
    path('wishlist/remove/<int:pk>/', views.remove_wishlist, name='remove_wishlist'),


     # RENT SYSTEM
    path('rent/', views.rent_dashboard, name='rent_dashboard'),
    path('rent/request/<int:pk>/', views.request_rent, name='request_rent'),
    path('rent/pay/<int:pk>/', views.mark_rent_paid, name='mark_rent_paid'),
    path('rent/receipt/<int:pk>/', views.rent_receipt, name='rent_receipt'),

    path('rent/approve/<int:request_id>/', views.approve_rent, name='approve_rent'),
    path('rent/reject/<int:request_id>/', views.reject_rent, name='reject_rent'),


    path('reports/', views.report_dashboard, name='report_dashboard'),
    path('reports/pdf/', views.export_pdf_report, name='export_pdf_report'),
    path('reports/excel/', views.export_excel_report, name='export_excel_report'),


    

    path('properties/<int:pk>/', views.property_detail, name='property_detail'),

]
