from django.urls import path
from django.urls import path, include
from . import views

urlpatterns = [
    path("", views.home, name="customer-home"),
    path("chef/<cuisine>", views.chef, name="view-chef"),
    path("search/", views.search, name="search-chef"),
    path("chef-profile/<int:id>", views.chef_profile, name="chef-profile"),
    path("book-chef/<id>", views.book_chef, name="book-chef"),
    path("custom-book-chef/<id>", views.custom_book_chef, name="custom-book-chef"),
    path("get_bookings/", views.get_bookings, name="get_bookings"),
    path("report-chef/<id>", views.report_chef, name="report-chef"),
    path("review-chef/<id>", views.review_chef, name="review-chef"),
    path("submit_review/<int:chefid>/", views.submit_review, name="submit_review"),
    path("current-bookings/", views.bookings, name="customer-bookings"),
    path('paypal/', include('paypal.standard.ipn.urls')),
    path('proceed-to-payment/<int:booking_id>/', views.proceed_to_payment, name='proceed_to_payment'),
    path('payment/success/<int:booking_id>/', views.payment_success, name='payment_success'),
    path('payment/cancel/<int:booking_id>/', views.payment_cancel, name='payment_cancel'),
    path('bookings/', views.bookings, name='bookings'), 
]