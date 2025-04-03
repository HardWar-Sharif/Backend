from django.db import models
from users.models import User
import random
import string


class Team(models.Model):
    name = models.CharField(max_length=255, unique=True)
    code = models.CharField(max_length=255, unique=True)
    members = models.ManyToManyField(User, related_name="teams")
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
