from django.urls import path
from . import views
from django.conf import settings
from django.conf.urls.static import static
from .views import activate
urlpatterns = [
    path("", views.landing, name="landing"),
    path("customer-signup/", views.CustomerRegisterView.as_view(), name="customer-signup"),
    path("chef-signup/", views.ChefRegisterView.as_view(), name="chef-signup"),
    path("login/", views.login_view, name="login-user"),
    path("logout/", views.logout_view, name="user-logout"), 
    path("profile/", views.profile_view, name="profile"),
    path('booking-history/', views.booking_history, name='booking_history'),
    path('card-details/', views.card_details, name='card_details'),
    path('delete-card/<int:card_id>/', views.delete_card, name='delete_card'),
     path("add-card/", views.add_card, name="add-card"),
    path("help-desk/", views.help_desk, name='help_desk'),
    path("profile/account/", views.profile_dashboard, name='profile_dashboard'),
    path("profile/booking-history/", views.booking_history, name='booking_history'),
    path("profile/card-details/", views.card_details, name='card_details'),
    path("profile/help-desk/", views.help_desk, name='help_desk'),
    path('settings/', views.settings, name='settings'),
    path('activate/<uidb64>/<token>/', activate, name='activate'),
    path("password_reset", views.password_reset_request, name="password_reset"),
    path('reset/<uidb64>/<token>', views.passwordResetConfirm, name='password_reset_confirm'),
    path('location/', views.location, name="location")
    #Dont forget to change logout in the base.html
]

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)