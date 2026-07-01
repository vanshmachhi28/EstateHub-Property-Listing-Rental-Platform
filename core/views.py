from django.shortcuts import get_object_or_404, render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import ContactQuery, Property, RentPayment, RentRequest, WishlistItem, PropertyImage, RentRecord
from django.utils import timezone
from django.http import HttpResponse
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from django.contrib.admin.views.decorators import staff_member_required
from django.utils import timezone

from .models import RentRequest, RentAgreement,Property, RentRecord
from datetime import timedelta

import openpyxl
from openpyxl.styles import Font
from django.http import HttpResponse
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

from django.contrib.auth.models import User




def home(request):
    return render(request, 'core/home.html')

@login_required(login_url='login')
def about(request):
    return render(request, 'core/about.html')

@login_required
def contact(request):
    if request.method == "POST":
        ContactQuery.objects.create(
            user=request.user,
            subject=request.POST.get("subject"),
            message=request.POST.get("message")
        )
        messages.success(request, "Message sent successfully!")
        return redirect('home')

    return render(request, 'core/contact.html')




@login_required
def property_list(request):
    properties = Property.objects.all()
    return render(request, 'property_list.html', {'properties': properties})



def property_detail(request, pk):
    property = get_object_or_404(Property, id=pk)
    gallery_images = property.gallery.all()

    return render(request, "core/property_detail.html", {
        "property": property,
        "gallery_images": gallery_images
    })


@login_required
def wishlist(request):
    wishlist_items = WishlistItem.objects.filter(user=request.user)

    return render(request, 'wishlist.html', {
        'wishlist_items': wishlist_items
    })


@login_required
def add_wishlist(request, pk):
    property = get_object_or_404(Property, pk=pk)
    WishlistItem.objects.get_or_create(user=request.user, property=property)
    return redirect('wishlist')


@login_required
def remove_wishlist(request, pk):
    WishlistItem.objects.filter(user=request.user, property_id=pk).delete()
    return redirect('wishlist')







@login_required
def rent_dashboard(request):
    rents = RentRecord.objects.filter(
        tenant=request.user
    ) | RentRecord.objects.filter(
        landlord=request.user
    )

    return render(request, 'rent_dashboard.html', {
        'rents': rents
    })


@login_required
def mark_rent_paid(request, pk):
    rent = get_object_or_404(RentRecord, pk=pk)
    rent.is_paid = True
    rent.payment_date = timezone.now()
    rent.save()

    messages.success(request, "Rent marked as paid successfully.")
    return redirect('rent_dashboard')


@login_required
def rent_receipt(request, pk):
    rent = get_object_or_404(RentRecord, pk=pk)

    return render(request, 'rent_receipt.html', {
        'rent': rent
    })



@login_required
def request_rent(request, pk):
    property = get_object_or_404(Property, pk=pk)

    RentRequest.objects.get_or_create(
        property=property,
        tenant=request.user
    )

    property.availability_status = "Requested"
    property.save()

    messages.success(request, "Rent request sent to admin.")
    return redirect('properties')







def generate_receipt(request, payment_id):
    payment = get_object_or_404(RentPayment, id=payment_id)

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="receipt.pdf"'

    doc = SimpleDocTemplate(response)
    elements = []

    styles = getSampleStyleSheet()
    elements.append(Paragraph("<b>EstateHub Rent Receipt</b>", styles['Title']))
    elements.append(Spacer(1, 0.5 * inch))

    elements.append(Paragraph(f"Property: {payment.agreement.property.title}", styles['Normal']))
    elements.append(Paragraph(f"Tenant: {payment.agreement.tenant.username}", styles['Normal']))
    elements.append(Paragraph(f"Month: {payment.month}", styles['Normal']))
    elements.append(Paragraph(f"Amount Paid: ₹ {payment.amount}", styles['Normal']))

    doc.build(elements)

    return response








@staff_member_required
def approve_rent(request, request_id):
    rent_request = get_object_or_404(RentRequest, id=request_id)

    if rent_request.status == "Pending":
        rent_request.status = "Approved"
        rent_request.save()

        # ✅ Create Agreement
        RentAgreement.objects.create(
            property=rent_request.property,
            tenant=rent_request.tenant,
            start_date=timezone.now().date(),
            end_date=timezone.now().date() + timedelta(days=365),
            monthly_rent=rent_request.property.monthly_rent,
            security_deposit=rent_request.property.monthly_rent * 2
        )

        # ✅ CREATE RENT RECORD (THIS WAS MISSING)
        RentRecord.objects.create(
            property=rent_request.property,
            tenant=rent_request.tenant,
            landlord=request.user,  # admin approving
            monthly_rent=rent_request.property.monthly_rent,
            due_date=timezone.now().date() + timedelta(days=30),
            is_paid=False
        )

        # ✅ Update property status
        rent_request.property.availability_status = "Rented"
        rent_request.property.save()

    return redirect('rent_dashboard')


@staff_member_required
def reject_rent(request, request_id):
    rent_request = get_object_or_404(RentRequest, id=request_id)

    rent_request.status = "Rejected"
    rent_request.save()

    return redirect('rent_dashboard')







@login_required
def report_dashboard(request):
    total_properties = Property.objects.count()
    total_users = User.objects.count()
    total_rents = RentRecord.objects.count()
    total_revenue = sum(r.monthly_rent for r in RentRecord.objects.filter(is_paid=True))

    context = {
        "total_properties": total_properties,
        "total_users": total_users,
        "total_rents": total_rents,
        "total_revenue": total_revenue
    }

    return render(request, "core/report_dashboard.html", context)





@login_required
def export_pdf_report(request):

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="estatehub_report.pdf"'

    doc = SimpleDocTemplate(response)
    elements = []
    styles = getSampleStyleSheet()

    elements.append(Paragraph("<b>EstateHub Report Summary</b>", styles['Title']))
    elements.append(Spacer(1, 0.5 * inch))

    properties = Property.objects.count()
    users = User.objects.count()
    rents = RentRecord.objects.count()

    elements.append(Paragraph(f"Total Properties: {properties}", styles['Normal']))
    elements.append(Paragraph(f"Total Users: {users}", styles['Normal']))
    elements.append(Paragraph(f"Total Rent Records: {rents}", styles['Normal']))

    doc.build(elements)
    return response




@login_required
def export_excel_report(request):

    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = 'attachment; filename=estatehub_report.xlsx'

    workbook = openpyxl.Workbook()
    sheet = workbook.active
    sheet.title = "EstateHub Report"

    headers = ["Property", "Tenant", "Monthly Rent", "Due Date", "Paid"]
    sheet.append(headers)

    for col in range(1, 6):
        sheet.cell(row=1, column=col).font = Font(bold=True)

    records = RentRecord.objects.all()

    for record in records:
        sheet.append([
            record.property.title,
            record.tenant.username,
            float(record.monthly_rent),
            str(record.due_date),
            "Yes" if record.is_paid else "No"
        ])

    workbook.save(response)
    return response

