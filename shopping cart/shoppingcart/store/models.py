from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone
import json
import secrets

class User(AbstractUser):
    ROLE_CHOICES = (
        ('user', 'User'),
        ('admin', 'Admin'),
    )
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='user')

    def __str__(self):
        return f"{self.username} ({self.role})"


class Product(models.Model):
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    image = models.CharField(max_length=500, blank=True)  # URL or image path

    def __str__(self):
        return self.name


class Order(models.Model):
    STATUS_CHOICES = (
        ('Pending', 'Pending'),
        ('Shipped', 'Shipped'),
    )
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    products_json = models.TextField()  # cart items as JSON
    total = models.DecimalField(max_digits=10, decimal_places=2)
    date = models.DateTimeField(default=timezone.now)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')

    def __str__(self):
        return f"Order #{self.id} by {self.user.username}"

    def get_products(self):
        try:
            return json.loads(self.products_json)
        except Exception:
            return []


class AuthToken(models.Model):
    """
    Simple token model for API auth:
    POST /api/login -> returns token
    Then send header: Authorization: Token <key>
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    key = models.CharField(max_length=100, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    @staticmethod
    def create_token(user):
        token = secrets.token_hex(20)
        return AuthToken.objects.create(user=user, key=token)

    def __str__(self):
        return f"Token for {self.user.username}"
