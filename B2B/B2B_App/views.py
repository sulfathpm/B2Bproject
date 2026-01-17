from django.contrib.auth import authenticate, login
from django.views import View
from django.contrib.auth.models import User
from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import TemplateView
from django.contrib import messages  # Import messages for notifications
from .models import Product, Auction
from B2B_App.models import UserType, Customer_Reg, Farmer_Reg
from django.db import transaction
from django.contrib.auth import logout
from django.db.models import F  # ✅ Import F for atomic updates
from django.utils.decorators import method_decorator
from django.contrib.auth.decorators import login_required







# ===========================
# 🌟 Index Page View
# ===========================
class IndexView(TemplateView):
    template_name = 'index.html'
    
# ===========================
# 🌟 User Registration
# ===========================
class Registration(TemplateView):
    template_name = 'user_reg.html'

    def post(self, request, *args, **kwargs):
        fullname = request.POST['name']
        address = request.POST['address']
        email = request.POST['email']
        phone = request.POST['phone']
        password = request.POST['password']

        # Check if user already exists
        if User.objects.filter(username=email).exists():
            messages.error(request, "Username already used!..")
            return render(request, 'index.html')

        # Create user
        user = User.objects.create_user(username=email, password=password, first_name=fullname, email=email, last_name='1')
        user.save()

        # Create customer registration
        reg = Customer_Reg(user=user, address=address, phonenumber=phone)
        reg.save()

        # Assign user type
        usertype = UserType(user=user, type='user')
        usertype.save()

        messages.success(request, "Register Successfully.")
        return render(request, 'index.html', {'message': "Register Successfully."})


# ===========================
# 🌟 Farmer Registration
# ===========================
class FarmerReg(TemplateView):
    template_name = 'farmer_registration.html'

    def post(self, request, *args, **kwargs):
        fullname = request.POST['name']
        address = request.POST['address']
        email = request.POST['email']
        phone = request.POST['phone']
        password = request.POST['password']

        # Check if user already exists
        if User.objects.filter(username=email).exists():
            messages.error(request, "Username already used!..")
            return render(request, 'index.html')

        # Create farmer user
        user = User.objects.create_user(username=email, password=password, first_name=fullname, email=email, last_name='0')
        user.save()

        # Create farmer registration
        reg = Farmer_Reg(user=user, address=address, phonenumber=phone)
        reg.save()

        # Assign user type
        usertype = UserType(user=user, type='farmer')
        usertype.save()

        messages.success(request, "Waiting for approval.")
        return render(request, 'index.html', {'message': "Waiting for approval."})


# ===========================
# 🌟 Login View
# ===========================
class Login(TemplateView):
    template_name = 'login.html'

    def post(self, request, *args, **kwargs):
        email = request.POST['email']
        password = request.POST['password']
        user = authenticate(username=email, password=password)

        if user is not None:
            farmer = Farmer_Reg.objects.filter(user=user).first()  # ✅ Check if user is a farmer

            if farmer:
                if farmer.blocked:
                    messages.error(request, "❌ Your account is blocked. Contact admin.")
                    logout(request)  # ✅ Force logout
                    return render(request, 'login.html')  # Prevent login

                if farmer.status == "pending":
                    messages.warning(request, "⏳ Your account is waiting for admin approval.")
                    return redirect('login')  # Prevent login

            login(request, user)

             # ✅ Handle missing UserType safely
            user_type = UserType.objects.filter(user_id=user.id).first()


            if user.last_name == '1':  # Only authenticated users
                user_type = UserType.objects.get(user_id=user.id).type

                if user.is_superuser:
                    return redirect('/admin')
                elif user_type == "user":
                    return redirect('/user')
                elif user_type == "farmer":
                    return redirect('/farmer')
            else:
                messages.error(request, "User Account Not Authenticated")
                return render(request, 'login.html')

        messages.error(request, "Invalid Username or Password")
        return render(request, 'login.html')


# ===========================
# 🌟 Product List View (User Page)
# ===========================
def product_list(request):
    query = request.GET.get('q', '').strip()  # Get search term & remove spaces
    category = request.GET.get('category', '').strip()  # Get category filter

    products = Product.objects.filter(is_hidden=False)  # ✅ Only fetch visible products

    if query:
        products = products.filter(name__icontains=query)  # ✅ Search by name

    if category:
        products = products.filter(category=category)  # ✅ Filter by category

         # ✅ Check if no products found
    if not products.exists():
        messages.info(request, "No products available in this category.")

    return render(request, 'user/product.html', {
        'view_pp': products,
        'query': query,
        'category': category
    })

# ===========================
# 🌟 Auction Approval (Mark Product as Sold)
# ===========================

def approve_auction(request):
    bid_id = request.GET.get('id')
    bid = get_object_or_404(Auction, id=bid_id)

    if bid.product:
        product_id = bid.product.id

        with transaction.atomic():
            Product.objects.filter(id=product_id).update(status='sold')  # ✅ Correct update

        print(f"🟢 Product ID {product_id} marked as Sold.")
        messages.success(request, "Auction approved! Product is now Sold.")

    return redirect('/admin/auction_approve')

# class ProfileView(View):
#     def get(self, request, *args, **kwargs):  # ✅ Fixing argument issue
#         if not request.user.is_authenticated:  # ✅ Check if user is logged in
#             return redirect('login')  # Redirect to login page if not authenticated

#         user = request.user  # Get logged-in user

#         try:
#             user_type_obj = UserType.objects.get(user=user)  # ✅ Fetch user type
#             user_type = user_type_obj.type
#         except UserType.DoesNotExist:
#             user_type = "Unknown"  # Handle missing UserType gracefully

#         # Fetch profile details based on user type
#         profile_data = None
#         if user_type == "Farmer":
#             profile_data = Farmer_Reg.objects.filter(user=user).first()
#         elif user_type == "Customer":
#             profile_data = Customer_Reg.objects.filter(user=user).first()

#         return render(request, "profile.html", {"user": user, "user_type": user_type, "profile_data": profile_data})

class ProfileView(View):
    def get(self, request, *args, **kwargs):
        user = request.user  # ✅ Get the logged-in user

        # ✅ If the user is an admin, show the admin profile
        if user.is_superuser:
            return render(request, "admin/profile.html", {"user": user, "user_type": "Admin"})

        # ✅ Check User Type (Farmer, Customer, or Unknown)
        try:
            user_type_obj = UserType.objects.get(user=user)
            user_type = user_type_obj.type.lower()
        except UserType.DoesNotExist:
            user_type = "unknown"

        # ✅ Fetch Profile Data Based on User Type
        profile_data = None
        if user_type == "farmer":
            profile_data = Farmer_Reg.objects.filter(user=user).first()
            template_name = "farmer/profile.html"  # ✅ Farmer Profile Page
        elif user_type == "user":
            profile_data = Customer_Reg.objects.filter(user=user).first()
            template_name = "user/profile.html"  # ✅ Customer Profile Page
        else:
            template_name = "admin/profile.html"  # ✅ Default to Admin Profile

        return render(request, template_name, {
            "user": user,
            "user_type": user_type.capitalize(),
            "profile_data": profile_data
        })