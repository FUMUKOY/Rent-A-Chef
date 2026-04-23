from django.shortcuts import render, redirect
from django.urls import reverse
from django.contrib import messages
from django.contrib.auth import login, logout, authenticate, get_user_model
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.views.generic import CreateView

from rac_home.forms import CardForm, HelpDeskForm, UserProfileForm, AddressForm
from rac_home.models import Bookings, card, Address
from .forms import CustomerSignUpForm,ChefSignUpForm, PasswordResetForm, SetPasswordForm
from .models import User

from django.urls import reverse
from django.contrib.sites.shortcuts import get_current_site
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.core.mail import EmailMessage
from django.template.loader import render_to_string
from django.shortcuts import redirect
from django.contrib.auth import get_user_model
from django.utils.http import urlsafe_base64_encode
from django.contrib.auth.tokens import default_token_generator
from django.contrib import messages
from .tokens import account_activation_token
from django.core.mail import send_mail
from django.conf import settings
from django.core.mail import EmailMessage
from django.db.models.query_utils import Q


"""



"""

User = get_user_model()

# Create your views here.
def landing(response):
    return render(response, "authentication/landing.html")

class ChefRegisterView(CreateView):
    model = User
    form_class = ChefSignUpForm
    template_name = "authentication/chef/signupchef.html"

    def form_valid(self, form):
        user = form.save()  # Save the user but don't commit yet
        user.is_active = False  # Set user as inactive until email verification
        user.save()

        # Send email activation link
        self.send_activation_email(user, user.email)
        messages.success(self.request, "Successfully Signed Up")
        return redirect(reverse("login-user"))  # Redirect to chef-pending,, this should redirect to chef pending but its not!

    def send_activation_email(self, user, to_email):
        current_site = get_current_site(self.request)
        mail_subject = "Activate your account"
        uid = urlsafe_base64_encode(force_bytes(user.pk))
        token = default_token_generator.make_token(user)

        message = render_to_string('authentication/activate_email.html', {
            'user': user,
            'domain': current_site.domain,
            'uid': uid,
            'token': token,
            'protocol': 'https' if self.request.is_secure() else 'http',
        })

        # Send email
        email = EmailMessage(mail_subject, message, to=[to_email])
        if email.send():
            # Use the messages framework to add a success message
            messages.success(self.request, f'Dear {user.username}, please check your email ({to_email}) for an activation link. Check your spam folder if you don’t see it.')
        else:
            # Add error message in case of failure
            messages.error(self.request, f'Problem sending email to {to_email}. Check if the email address is correct.')


class CustomerRegisterView(CreateView):
    model = User
    form_class = CustomerSignUpForm
    template_name = "authentication/customer/signupuser.html"

    def form_valid(self, form):
        user = form.save()  # Save the user but don't commit yet
        user.is_active = False  # Set user as inactive until email verification
        user.save()

        # Send email activation link
        self.send_activation_email(user, user.email)

        # Add a success message
        messages.success(self.request, f'Please check your email to confirm registration, {user.username}.')
        return redirect(reverse("customer-home"))  # Redirect to homepage

    def send_activation_email(self, user, to_email):
        current_site = get_current_site(self.request)
        mail_subject = "Activate your account"
        uid = urlsafe_base64_encode(force_bytes(user.pk))
        token = default_token_generator.make_token(user)

        message = render_to_string('authentication/activate_email.html', {
            'user': user,
            'domain': current_site.domain,
            'uid': uid,
            'token': token,
            'protocol': 'https' if self.request.is_secure() else 'http',
        })
        
        # Send email
        email = EmailMessage(mail_subject, message, to=[to_email])
        if email.send():
            # Use messages framework to add a success message
            messages.success(self.request, f'Dear {user.username}, please check your email ({to_email}) for an activation link. Check your spam folder if you don’t see it.')
        else:
            # Add error message in case of failure
            messages.error(self.request, f'Problem sending email to {to_email}. Check if the email address is correct.')




from django.shortcuts import get_object_or_404
from django.contrib.auth.tokens import default_token_generator
from django.contrib.auth import get_user_model
from django.utils.http import urlsafe_base64_decode
from django.contrib import messages
from django.shortcuts import redirect

User = get_user_model()



def activate(request, uidb64, token):
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    if user is not None and default_token_generator.check_token(user, token):
        user.is_active = True
        user.save()
        login(request, user)  # Log the user in automatically after activation
        messages.success(request, "Your email has been confirmed. You can now log in.")
        return redirect('login-user')  # Redirect to login page after successful activation
    else:
        messages.error(request, "The activation link is invalid or has expired.")
        
        # Check if the user is authenticated
        if request.user.is_authenticated:
            return redirect('chef-pending')  # If the user is logged in, redirect to chef-pending
        else:
            return redirect('login-user')


    


def login_view(response):
    if response.method == "POST":
        form = AuthenticationForm(data=response.POST)
        if form.is_valid():
            username = form.cleaned_data.get("username")
            password = form.cleaned_data.get("password")
            user = authenticate(username=username, password=password)
            if user is not None:
                login(response, user)
                if user.is_customer:
                    messages.success(response, "Logged In Successfully")
                    return redirect(reverse("customer-home"))
                else:
                    messages.success(response, "Logged In Successfully")
                    return redirect(reverse("chef-home"))
            else:
                messages.error(response, "Invalid username or password")
        else:
            messages.error(response, "Invalid username or password")

    else:
        form = AuthenticationForm()
    return render(response, "authentication/loginuser.html", context={"form":AuthenticationForm()})

def logout_view(response):
    logout(response)
    messages.success(response, "Logged Out Successfully")
    return redirect("home")

@login_required
def profile_view(request):
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=request.user)  #
        if form.is_valid():
            form.save()  
            messages.success(request, 'Profile updated successfully!')
            return redirect('profile')
        else:
            messages.error(request, 'Please correct the error below.')
    else:
        form = UserProfileForm(instance=request.user)
    
    return render(request, 'profile/p_account.html', {'form': form})

def add_card(request):
    if request.method == 'POST':
        form = CardForm(request.POST)
        if form.is_valid():
            card = form.save(commit=False)
            card.user = request.user 
            card.save()
            messages.success(request, 'Card added successfully!')
            return redirect('profile') 
    else:
        form = CardForm()
    return render(request, 'profile/p_add-card.html', {'form': form})

@login_required
def booking_history(request):
    if request.user.is_customer:
        bookings = Bookings.objects.filter(customerid=request.user.customer, status = "Completed").select_related('chefid')
    else:
        bookings = Bookings.objects.filter(chefid=request.user.chef, status = "Completed").select_related('customerid')
    return render(request, 'profile/p_booking-history.html', {'bookings': bookings})

@login_required
def card_details(request):
    cards = card.objects.filter(user=request.user)
    return render(request, 'profile/p_card-details.html', {'cards': cards})

@login_required
def delete_card(request, card_id):
    if request.method == 'POST':
        try:
            card_to_delete = card.objects.get(cardid=card_id, user=request.user)
            card_to_delete.delete()
            messages.success(request, 'Card deleted successfully.')
        except card.DoesNotExist:
            messages.error(request, 'Card not found.')
    return redirect('card_details')

@login_required
def help_desk(request):
    if request.method == 'POST':
        form = HelpDeskForm(request.POST)
        if form.is_valid():
            help_request = form.save(commit=False)
            help_request.user = request.user
            help_request.save()
            messages.success(request, 'Your request has been submitted successfully.')
            return redirect('help_desk')
    else:
        form = HelpDeskForm()
    
    return render(request, 'profile/p_help-desk.html', {'form': form})

@login_required
def profile_dashboard(request):
    return render(request, 'profile/p_main.html')

from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import update_session_auth_hash
from django.contrib import messages
from .forms import CustomPasswordChangeForm


@login_required
def settings(request):
    if request.method == 'POST':
        if 'change_password' in request.POST:
            form = CustomPasswordChangeForm(request.user, request.POST)
            if form.is_valid():
                user = form.save()
                update_session_auth_hash(request, user)
                messages.success(request, 'Your password was successfully updated!')
                return redirect('settings')
            else:
                messages.error(request, 'Please correct the error below.')
        elif 'delete_account' in request.POST:
            user = request.user
            user.delete()
            messages.success(request, 'Your account has been deleted.')
            return redirect('home') 
    else:
        form = CustomPasswordChangeForm(request.user)
    return render(request, 'profile/p_settings.html', {'form': form})



def password_reset_request(request):
    if request.method == 'POST':
        form = PasswordResetForm(request.POST)
        if form.is_valid():
            user_email = form.cleaned_data['email']
            associated_user = get_user_model().objects.filter(Q(email=user_email)).first()
            if associated_user:
                subject = "Password Reset request"
                message = render_to_string("authentication/template_reset_password.html", {
                    'user': associated_user,
                    'domain': get_current_site(request).domain,
                    'uid': urlsafe_base64_encode(force_bytes(associated_user.pk)),
                    'token': account_activation_token.make_token(associated_user),
                    "protocol": 'https' if request.is_secure() else 'http'
                })
                email = EmailMessage(subject, message, to=[associated_user.email])
                if email.send():
                    messages.success(request,
                        """
                        <h2>Password reset sent</h2><hr>
                        <p>
                            We've emailed you instructions for setting your password, if an account exists with the email you entered. 
                            You should receive them shortly.<br>If you don't receive an email, please make sure you've entered the address 
                            you registered with, and check your spam folder.
                        </p>
                        """
                    )
                else:
                    messages.error(request, "Problem sending reset password email, <b>SERVER PROBLEM</b>")

            # Instead of redirecting, re-render the same page
            return render(
                request=request, 
                template_name="authentication/password_reset.html", 
                context={"form": form}
            )


    form = PasswordResetForm()
    return render(
        request=request, 
        template_name="authentication/password_reset.html", 
        context={"form": form}
    )


def passwordResetConfirm(request, uidb64, token):
    User = get_user_model()
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    if user is not None and account_activation_token.check_token(user, token):
        if request.method == 'POST':
            form = SetPasswordForm(user, request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, "Your password has been set. You may go ahead and log in now.")
                return redirect('login-user')  # Redirect after successful password reset
            else:
                for error in list(form.errors.values()):
                    messages.error(request, error)

        # GET request or invalid form, show the reset form
        form = SetPasswordForm(user)
        return render(request, 'authentication/password_reset_confirm.html', {'form': form})

    else:
        messages.error(request, "This password reset link is no longer valid or has expired.")
        return redirect("homepage")  # Redirect to homepage if the link is invalid

    # Fallback in case something else goes wrong
    messages.error(request, 'Something went wrong, redirecting back to Homepage.')
    return redirect("homepage")

@login_required
def location(response):
    address, created = Address.objects.get_or_create(user=response.user)
    if response.method == "POST":
        form = AddressForm(response.POST, instance=address)
        if form.is_valid():
            address = form.save(commit=False)
            address.user = response.user
            address.save()
            return redirect("profile")
    else:
        form = AddressForm(instance=address)
    
    return render(response, "profile/p_location.html", {"form": form})