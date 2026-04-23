from django.urls import path
from django.shortcuts import reverse
from .import views

urlpatterns = [
    path("", views.home, name="chef-home"),
    path("pending/", views.pending, name="chef-pending"),
    path("menus/", views.view_menu, name="chef-menus"),
    path("update/", views.update_menu, name="update-menus"),
    path("accepted/<int:bookingid>/", views.booking_accepted, name="bookings_accepted"),
    path("rejected/<int:bookingid>/", views.reject_booking, name="rejected-bookings"),
    path("add-dish/", views.add_dish, name="add-dish"),
    path("edit-dish/<id>", views.edit_dish, name="chef-edit-dish"),
    path('add_menu/', views.add_menu, name='add-menu'),
    path('edit-menu/<id>', views.edit_menu, name="chef-edit-menu"),
    path("bookings/", views.bookings, name="chef-bookings"),
    path("acceptedBooking/", views.acceptedBookings, name="chef-booking-a"),
    path("accepted-bookings/", views.accepted_bookings, name="chefs-accepted-bookings"),
    path("completed-bookings/<bookingid>", views.complete_booking, name="chefs-complete-bookings"),
    path("report-customer/<id>", views.report_customer, name="report-customer"),
    
]