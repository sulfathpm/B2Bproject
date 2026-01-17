from django.contrib.auth.models import User
from django.shortcuts import render
from django.views.generic import TemplateView

from B2B_App.models import Product, Farmer_Reg, Auction, Customer_Reg, fixed_auction, chat


class Indexview(TemplateView):
    template_name = 'user/product.html'

    def get_context_data(self, **kwargs):
        context = super(Indexview, self).get_context_data(**kwargs)
        view_pp = Product.objects.filter(is_hidden=False)  # ✅ Only show visible products
        context['view_pp'] = view_pp
        return context

class Product_details(TemplateView):
    template_name = 'user/product_details.html'

    def get_context_data(self, **kwargs):
        id = self.request.GET.get('id')

        context = super(Product_details, self).get_context_data(**kwargs)

        single_view = Product.objects.filter(id=id, is_hidden=False).first()  # ✅ Only fetch visible products

        if not single_view:
            context['error'] = "Product not available."  # ✅ Prevent access if product is hidden
            return context

        context['single_view'] = single_view
        return context


class Add_Action(TemplateView):
    template_name ='user/product_details.html'

    def dispatch(self, request, *args, **kwargs):
        pid = request.POST['id']
        id2 = request.POST['id2']
        qunty = request.POST['price']

        cust = Customer_Reg.objects.get(user_id=self.request.user.id)
        product=Product.objects.get(pk=pid)
        # if Auction.objects.filter(product_id=product,customer_id=cust):
        #     print("fvvfsff")
        #     return render(request, 'user/product.html', {'message': "Already Added"})
        # else:
        shop = Product.objects.get(pk=pid)

        shopp = Farmer_Reg.objects.get(id=shop.farmer_id)
        ca = Auction()
        ca.customer = cust
        ca.product_name=id2
        ca.farmer_id = shopp.id
        ca.product = product
        ca.price = qunty
        ca.status = 'added'
        ca.admin_status = 'added'
        ca.save()
        return render(request, 'user/product.html', {'message': " price added"})


class Status_Auc(TemplateView):
    template_name ='user/My_Auction_Status.html'

    def get_context_data(self, **kwargs):

        context = super(Status_Auc, self).get_context_data(**kwargs)

        cus = Customer_Reg.objects.get(user_id=self.request.user.id)

        # ✅ Fetch only auctions that belong to the current user
        # ✅ Ensure admin has approved them but also show correct statuses
        feed = Auction.objects.filter(customer_id=cus.id, admin_status="approved")

        # ✅ Fix: Update status to show "Accepted" for farmer-confirmed auctions
        for auction in feed:
            if auction.status == "confirm":
                auction.status_display = "Accepted"
            elif auction.status == "added":  # If it's been approved but not confirmed/rejected
                auction.status_display = "Pending"
            else:
                auction.status_display = auction.status  # Keep existing status if different

        context['feed'] = feed
        return context
class Send_message(TemplateView):
    template_name = 'user/chat.html'

    def get_context_data(self, **kwargs):
        context = super(Send_message, self).get_context_data(**kwargs)
        id = self.request.GET['id']

        replay = Product.objects.get(id=id)

        context['repl'] = replay
        return context

    def post(self, request, *args, **kwargs):
        user = User.objects.get(id=self.request.user.id)

        product = request.POST['product']
        pro = Product.objects.get(id=product)
        message = request.POST['message']
        fe = chat()
        fe.user = user
        fe.farmer_id=pro.farmer_id
        fe.product_id=product
        fe.message = message
        fe.status='added'
        fe.save()
        return render(request, 'user/product.html', {'message': "Message Send "})

class message_reply(TemplateView):
    template_name = 'user/view_message_reply.html'

    def get_context_data(self, **kwargs):
        context = super(message_reply,self).get_context_data(**kwargs)
        usid = self.request.user.id
        replay = chat.objects.filter(user_id=usid,status='replied')

        context['replay'] = replay
        return context


class Auction_view(TemplateView):
    template_name = 'user/view_auction_amount.html'
    def get_context_data(self, **kwargs):

        context = super(Auction_view,self).get_context_data(**kwargs)
        feed=Auction.objects.filter(admin_status="approved", status="added")
        context['feed'] = feed
        return context
    
class Payment(TemplateView):
    template_name= 'user/payment.html'
    def get_context_data(self, **kwargs):

        context = super(Payment,self).get_context_data(**kwargs)
        feed=Auction.objects.filter(admin_status="approved", status="added")
        context['feed'] = feed
        return context

class Make_Payment(TemplateView):
    template_name= 'user/payment.html'
    def dispatch(self,request,*args,**kwargs):

        pid = self.request.user.id
        cus = Customer_Reg.objects.get(user_id=self.request.user.id)
        ch=fixed_auction.objects.filter(customer_id=cus.id)
        
        print(ch)
        for i in ch:
            i.payment='paid'
            i.save()
        return render(request,'user/user_index.html',{'message':" payment Successfull, Check Booking Details"})
    

class booking(TemplateView):
    template_name ='user/booking.html'

    def get_context_data(self, **kwargs):

        context = super(booking,self).get_context_data(**kwargs)

        cus = Customer_Reg.objects.get(user_id=self.request.user.id)
        feed=fixed_auction.objects.filter(customer_id=cus.id, payment="paid")
        context['feed'] = feed
        return context

class TrackOrder(TemplateView):
    template_name = 'user/track_order.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        customer = Customer_Reg.objects.get(user=user)
        context['orders'] = fixed_auction.objects.filter(customer=customer)
        return context

# ============================
# 🌟 Product List with Search & Filters
# ============================
# def product_list(request):
#     query = request.GET.get('q', '')  # Get search query
#     category = request.GET.get('category', '')  # Get category filter

#     products = Product.objects.all()  # Get all products

#     if query:
#         products = products.filter(name__icontains=query)  # Filter by search query

#     if category:
#         products = products.filter(category=category)  # Filter by selected category

#     context = {
#         'view_pp': products,
#         'query': query,
#         'category': category,
#     }
#     return render(request, 'user/product.html', context)
