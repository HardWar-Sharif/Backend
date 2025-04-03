from django.db import models
from users.models import User
import random
import string


class Component(models.Model):
    name = models.CharField(max_length=255)
    image_url = models.URLField()
    count = models.PositiveIntegerField(default=0)
    credit_cost = models.PositiveIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name
    
    def is_available(self):
        return self.count > 0


class Team(models.Model):
    name = models.CharField(max_length=255, unique=True)
    code = models.CharField(max_length=255, unique=True)
    members = models.ManyToManyField(User, related_name="teams")
    credit = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name
    
    def check_member_limit(self):
        return self.members.count() < 3
    
    def generate_code(self):
        self.code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=16))
        self.save()
        return self.code
    
    
class MemberShip(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    team = models.ForeignKey(Team, on_delete=models.CASCADE)
    joined_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ("user", "team")


class PurchasedComponent(models.Model):
    team = models.ForeignKey(Team, related_name="purchased_components", on_delete=models.CASCADE)
    component = models.ForeignKey(Component, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    delivered = models.BooleanField(default=False)
    purchased_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.team.name} - {self.component.name} - {self.quantity}"
