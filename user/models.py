from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

CATEGORY_USER = (

    ('Headteacher', 'Headteacher'),
)
class Profile(models.Model):
    staff = models.OneToOneField(User, on_delete=models.CASCADE, null=True)
    full_names = models.CharField(max_length=100, null=True)
    category = models.CharField(max_length=100, choices=CATEGORY_USER, null=True, default='user')
    address = models.CharField(max_length=200, null=True, default="None")
    WhatsApp_No = models.CharField(max_length=200, null=True, default=0000000000)
    image = models.ImageField(default='avatar.jpg', upload_to='profile_images')
    last_message_check = models.DateTimeField(default=timezone.now)
    def __str__(self):
        return f'{self.full_names} '
    


