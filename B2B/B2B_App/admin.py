from django.contrib import admin

from . models import Auction,Product,UserType,Customer_Reg,Farmer_Reg,Product,chat,fixed_auction

# Register your models here.
admin.site.register(Auction)
admin.site.register(Product)
admin.site.register(UserType)
admin.site.register(Customer_Reg)
admin.site.register(Farmer_Reg)
admin.site.register(chat)
admin.site.register(fixed_auction)
