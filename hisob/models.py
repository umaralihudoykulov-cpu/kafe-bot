from django.db import models

class Foydalanuvchi(models.Model):
    telegram_id = models.BigIntegerField(unique=True)
    ism = models.CharField(max_length=255, blank=True, null=True)
    username = models.CharField(max_length=255, blank=True, null=True)
    yaratilgan_vaqt = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"{self.telegram_id} - {self.ism or ''}".strip()


class Kategoriya(models.Model):
    nom = models.CharField(max_length=255, unique=True)
    yaratilgan_vaqt = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return self.nom


class Menu(models.Model):
    kategoriya = models.ForeignKey(
        Kategoriya, on_delete=models.CASCADE, related_name="menular"
    )
    nom = models.CharField(max_length=255)
    rasm_file_id = models.CharField(max_length=255)
    narx = models.IntegerField()
    tafsilot = models.TextField(blank=True, null=True)
    yaratilgan_vaqt = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"{self.kategoriya.nom} - {self.nom} - {self.narx}"


class Order(models.Model):
    STATUS_PENDING = "pending"
    STATUS_APPROVED = "approved"
    STATUS_CANCELED = "canceled"

    STATUS_CHOICES = [
        (STATUS_PENDING, "Pending"),
        (STATUS_APPROVED, "Approved"),
        (STATUS_CANCELED, "Canceled"),
    ]

    foydalanuvchi_telegram_id = models.BigIntegerField()
    menu = models.ForeignKey(Menu, on_delete=models.CASCADE, related_name="orderlar")
    chek_file_id = models.CharField(max_length=255)
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING
    )
    yaratilgan_vaqt = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"Order #{self.id} - {self.menu.nom} - {self.status}"


class Cart(models.Model):
    foydalanuvchi_telegram_id = models.BigIntegerField()
    menu = models.ForeignKey(Menu, on_delete=models.CASCADE, related_name="cart_items")
    quantity = models.IntegerField(default=1)
    yaratilgan_vaqt = models.DateTimeField(auto_now_add=True)

    