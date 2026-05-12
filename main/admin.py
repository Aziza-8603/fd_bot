from django.contrib import admin
from .models import Restaurant, Category, Food, Order, OrderItem, User

admin.site.register(Restaurant)
admin.site.register(Category)
admin.site.register(Food)
admin.site.register(User)
admin.site.register(Order)
admin.site.register(OrderItem)
