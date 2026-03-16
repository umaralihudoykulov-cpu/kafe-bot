from django.contrib import admin
from .models import Foydalanuvchi, Kategoriya, Menu

@admin.register(Foydalanuvchi)
class FoydalanuvchiAdmin(admin.ModelAdmin):
    list_display = ("id", "telegram_id", "ism", "username", "yaratilgan_vaqt")
    search_fields = ("telegram_id", "ism", "username")
    list_filter = ("yaratilgan_vaqt",)

@admin.register(Kategoriya)
class KategoriyaAdmin(admin.ModelAdmin):
    list_display = ("id", "nom", "yaratilgan_vaqt")
    search_fields = ("nom",)
    list_filter = ("yaratilgan_vaqt",)

#Yangi qo'shildi
@admin.register(Menu)
class MenuAdmin(admin.ModelAdmin):
    list_display = ("id", "kategoriya", "nom", "narx", "yaratilgan_vaqt")  # YANGI: nom
    search_fields = ("kategoriya__nom", "nom", "tafsilot")                 # YANGI: nom
    list_filter = ("kategoriya", "yaratilgan_vaqt")