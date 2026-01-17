from django.urls import path
from B2B_App.farmer_views import Fixed_Auction_Details
from B2B_App.farmer_views import UpdateTracking, update_product
from B2B_App.farmer_views import view_message, SendReply
from B2B_App.views import ProfileView

from B2B_App.farmer_views import Indexview, Add_Product, Auction_Amount, Auction_submit, view_product, Hide_product, \
    Fixed_Action, view_message, auction_reject, booking

urlpatterns = [

    path('',Indexview.as_view()),
    path('Add_Product',Add_Product.as_view()),
    path('Auction_Amount',Auction_Amount.as_view()),
    path('Auction_submit',Auction_submit.as_view()),
    path('view_product',view_product.as_view(),name='view_product'),
    # path('delete',Delete_product.as_view()),
    # path('hide',Hide_product.as_view()),
    # path('toggle_visibility/<int:product_id>/', toggle_product_visibility, name='toggle_product'),
    path('hide/<int:product_id>/', Hide_product.as_view(), name='hide'),
    path('Fixed_Action',Fixed_Action.as_view()),
    path('view_message',view_message.as_view()),
    path('send_reply/', SendReply.as_view(), name='send_reply'),
    path('auction_reject/', auction_reject.as_view(), name='auction_reject'),
    path('booking',booking.as_view()),
    # path('Product_categ',Product_categ.as_view())
    path('fixed_auction/details/<int:id>/', Fixed_Auction_Details.as_view(), name='fixed_auction_details'),
    path('update_tracking/<int:id>/', UpdateTracking.as_view(), name='update_tracking'), 
    path('update_product/<int:product_id>/', update_product, name='update_product'),
    path('profile', ProfileView.as_view(), name='profile'),


]
def urls():
    return urlpatterns, 'farmer', 'farmer'