# Django ORM Query Translator – POC

This repository is a **hands-on Proof of Concept (POC)** for learning Django ORM deeply and safely.
Django ORM allows you to interact with your database using Python objects, but behind the scenes, it generates SQL queries.

The goal is to:

- Learn Django ORM by **running real code**
- Understand **how ORM maps to SQL**

---

## ✅ What Is Implemented in Code (Current State)

These queries are **fully implemented, runnable, and debug-friendly**.
You can step through them using `pdb` and inspect generated SQL.

---

## 1️⃣ CRUD – Create, Read, Update, Delete

### Create (Safe Inserts)

```python
User.objects.create(...)
User.objects.bulk_create([...], ignore_conflicts=True)
```

### Read

```python
User.objects.all()
User.objects.first()
User.objects.last()
User.objects.filter(...)
User.objects.get(id=1)  # guarded with exists()
```

### Update

```python
User.objects.filter(...).update(...)
u.save()
```

### Delete

```python
User.objects.filter(...).delete()
```

---

## 2️⃣ Filtering & Lookups

```python
age__gt, age__gte, age__lt, age__lte
age__in, age__range
exclude(), Q() objects
```

---

## 3️⃣ String Queries

```python
contains / icontains
startswith / endswith
regex
```

---

## 4️⃣ Aggregation & Annotation

```python
Avg, Max, Min, Count
values().annotate()
```

---

## 5️⃣ F Expressions (DB-side operations)

```python
User.objects.update(age=F("age") + 1)
```

---

## 6️⃣ Transactions

```python
with transaction.atomic():
    User.objects.create(...)
```

✔ Ensures **all-or-nothing** DB operations

---

## 7️⃣ Raw SQL & SQL Visibility

```python
User.objects.raw("SELECT * FROM core_user WHERE age > %s", [25])
print(User.objects.filter(age__gt=25).query)
```

---

## 8️⃣ Query Optimization – Relationships (IMPLEMENTED)

### Model Direction Reference

#### ManyToMany

| Direction     | Code                      | Uses           |
| ------------- | ------------------------- | -------------- |
| User → Groups | `user.groups.all()`       | field name     |
| Group → Users | `group.groups_data.all()` | `related_name` |

#### OneToOne

| Direction      | Code                   | Uses           |
| -------------- | ---------------------- | -------------- |
| User → Profile | `user.profile`         | field name     |
| Profile → User | `profile.profile_data` | `related_name` |

---

### select_related (OneToOne / ForeignKey)

```python
User.objects.select_related("profile")
```

✔ Single SQL JOIN
✔ Prevents N+1 queries

---

### prefetch_related (ManyToMany)

```python
User.objects.prefetch_related("groups")
```

✔ Separate query + Python join
✔ Cached access to related objects

---

## 9️⃣ get_or_create / update_or_create (IMPLEMENTED)

### get_or_create

```python
user, created = User.objects.get_or_create(
    email="a@mail.com",
    defaults={"name": "A", "age": 25}
)
```

✔ `defaults` applied **only when created**

---

### update_or_create

```python
user, created = User.objects.update_or_create(
    email="a@mail.com",
    defaults={"name": "A", "age": 25}
)
```

✔ `defaults` applied on **create OR update**

---

## 🚀 Advanced ORM Concepts

1️⃣ Conditional Logic – Case / When

Used to compute values inside SQL instead of Python.

from django.db.models import Case, When, Value, CharField

User.objects.annotate(
age_group=Case(
When(age**lt=18, then=Value("Minor")),
When(age**gte=18, age\_\_lt=60, then=Value("Adult")),
default=Value("Senior"),
output_field=CharField()
)
)

✔ SQL-level if / else
✔ Avoids Python loops

2️⃣ Boolean Flags – ExpressionWrapper

Used to compute true / false flags at DB level.

from django.db.models import ExpressionWrapper, BooleanField, Q

User.objects.annotate(
is_contactable=ExpressionWrapper(
Q(email**isnull=False) | Q(phone**isnull=False),
output_field=BooleanField()
)
)

✔ Efficient
✔ No extra queries

3️⃣ Subquery & OuterRef (Row-Level Logic)
Why Subquery exists
annotate() → group-level math
Subquery() → row-level logic
OuterRef() → current row value

Example: Using current row inside inner query
from django.db.models import Subquery, OuterRef

latest_age = User.objects.filter(
id=OuterRef("pk")
).values("age")[:1]

User.objects.annotate(
latest_age=Subquery(latest_age)
)

✔ Inner query runs per row
✔ Uses outer row’s value

Example: Existence check (EXISTS)
from django.db.models import Exists

User.objects.annotate(
is_admin=Exists(
Group.objects.filter(
groups_data=OuterRef("pk"),
name="Admin"
)
)
)

✔ Fast boolean check
✔ No joins, no duplicates

4️⃣ Relationship Optimization
select_related (OneToOne / ForeignKey)
User.objects.select_related("profile")

✔ SQL JOIN
✔ Prevents N+1 queries

prefetch_related (ManyToMany)
User.objects.prefetch_related("groups")

✔ Separate query
✔ Python-side join

Custom Prefetch (Filtered prefetch)
from django.db.models import Prefetch

User.objects.prefetch_related(
Prefetch(
"groups",
queryset=Group.objects.filter(name="Admin"),
to_attr="admin_groups"
)
)

✔ Loads only required related rows
✔ Clean access: user.admin_groups

5️⃣ Query Optimization – only() / defer()
Load only needed fields
User.objects.only("id", "name")

Exclude heavy fields
User.objects.defer("bio", "phone")

✔ Reduces memory usage
✔ Improves performance

6️⃣ Conditional Ordering
from django.db.models import Case, When, IntegerField

User.objects.order_by(
Case(
When(is_active=True, then=0),
default=1,
output_field=IntegerField()
),
"-created_at"
)

✔ Business-rule ordering
✔ Fully SQL-driven

7️⃣ Conditional Aggregation
from django.db.models import Count, Q

User.objects.aggregate(
active_count=Count("id", filter=Q(is_active=True)),
inactive_count=Count("id", filter=Q(is_active=False))
)

✔ Single query
✔ Clean metrics

8️⃣ Custom QuerySet (Chainable Filters)
Problem with Managers
User.active_users.active().adults() # ❌ not chainable

Manager methods are dead ends.

Solution: Custom QuerySet
class UserQuerySet(models.QuerySet):
def active(self):
return self.filter(is_active=True)

    def adults(self):
        return self.filter(age__gte=18)

class User(models.Model):
objects = UserQuerySet.as_manager()

Usage
User.objects.active().adults()

✔ Chainable
✔ Reusable
✔ Clean business logic

🧠 ORM Cheat Sheet
annotate() → calculated fields
Subquery() → per-row logic
OuterRef() → current row value
Exists() → boolean checks
select_related() → JOIN optimization
prefetch_related → bulk load relations
Prefetch() → filtered bulk load
only()/defer() → memory optimization
Custom QuerySet → chainable business logic
