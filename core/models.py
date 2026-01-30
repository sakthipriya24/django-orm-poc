from django.db import models
from django.db.models import Q
from phonenumber_field.modelfields import PhoneNumberField


# Custom manager
class ActiveUserManager(models.Manager):
    def active(self):
        return self.filter(is_active=True)


# Custom queryset
class UserQuerySet(models.QuerySet):
    def active(self):
        return self.filter(is_active=True)

    def adults(self):
        return self.filter(
            age__gte=18
        )  # self is a QuerySet & self.filter() returns another QuerySe. So chaining is possible.


class Profile(models.Model):
    bio = models.TextField(null=True)


class Group(models.Model):
    name = models.CharField(max_length=50)


class User(models.Model):
    name = models.CharField(max_length=100)
    age = models.IntegerField()
    email = models.EmailField(null=True, blank=True)
    phone = PhoneNumberField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    # One-to-One (FORWARD field name = profile)
    profile = models.OneToOneField(
        Profile, on_delete=models.CASCADE, null=True, related_name="profile_data"
    )  # REVERSE name (Profile → User)

    # Many-to-Many (FORWARD field name = groups)
    groups = models.ManyToManyField(
        Group, related_name="groups_data"
    )  # REVERSE name (Group → Users)

    objects = (
        models.Manager()
    )  # django's default manager - if not define then django adds it automatically for using for model.objects.filter(), and other orm queries
    active_users = ActiveUserManager()  # Custom manager
    objects = UserQuerySet.as_manager()  # custom queryset

    class Meta:
        constraints = [
            # Email unique ONLY when email is NOT NULL
            models.UniqueConstraint(
                fields=["email"],
                condition=Q(email__isnull=False),
                name="unique_email_when_present",
            ),
            # Phone unique ONLY when phone is NOT NULL
            models.UniqueConstraint(
                fields=["phone"],
                condition=Q(phone__isnull=False),
                name="unique_phone_when_present",
            ),
        ]

    def __str__(self):
        return self.name


# User.active_users.active() # separate or custom manager - cannot chain opeartions
# User.active_users.active().filter(age__gt=25) # separate or custom manager - can chain opeartions
