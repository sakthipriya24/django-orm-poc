from core.models import User, Profile, Group
from django.http import JsonResponse
from django.db.models import Q, Avg, Sum, Min, Max, Count, F, Case, When, Value, BooleanField, CharField, ExpressionWrapper, Exists, OuterRef, IntegerField, Subquery, Prefetch
from django.db import transaction
from django.db.utils import IntegrityError
from django.db import connection
from django.db.models.functions import Lower

def django_orm():
    # --------------------------------------------------
    # 1. CREATE DATA FIRST (SAFE INSERTS)
    # --------------------------------------------------

    try:
        User.objects.get_or_create(
            email="sam@mail.com",
            defaults={"name": "Sam", "age": 30}
        )
    except IntegrityError:
        pass

    try:
        u, _ = User.objects.get_or_create(
            name="Raj",
            defaults={"age": 28}
        )
    except IntegrityError:
        pass

    # Bulk create (safe for POC – duplicates ignored by DB rules)
    User.objects.bulk_create(
        [
            User(name="A", age=20),
            User(name="B", age=22)
        ],
        ignore_conflicts=True # If a row violates a UNIQUE constraint → don’t crash, just skip it, works only with bulk_create
    )

    # --------------------------------------------------
    # 2. READ QUERIES (SAFE EVEN IF EMPTY)
    # --------------------------------------------------

    all_users = User.objects.all()
    first_created_user = User.objects.first()
    last_created_user = User.objects.last()

    user_by_id = None
    if User.objects.filter(id=1).exists():
        user_by_id = User.objects.get(id=1)

    # --------------------------------------------------
    # 3. FILTERS
    # --------------------------------------------------

    filter_by_age = User.objects.filter(age=25)
    filter_by_age_and_status = User.objects.filter(age=25, is_active=True)
    filter_by_age_or_age = User.objects.filter(Q(age=25) | Q(age=30))
    exclude_age_when = User.objects.exclude(age=25)

    age_greater_than = User.objects.filter(age__gt=18)
    age_greater_than_or_equal_to = User.objects.filter(age__gte=18)
    age_lesser_than = User.objects.filter(age__lt=18)
    age_lesser_than_or_equal_to = User.objects.filter(age__lte=18)
    age_in = User.objects.filter(age__in=[20, 30])
    age_between_range = User.objects.filter(age__range=(20, 30))
    email_is_null = User.objects.filter(email__isnull=True)

    # --------------------------------------------------
    # 4. STRING QUERIES
    # --------------------------------------------------

    contains_case_sensitive = User.objects.filter(name__contains="sa")
    contains_case_insensitive = User.objects.filter(name__icontains="sa")
    starts_with = User.objects.filter(name__startswith="Sa")
    ends_with = User.objects.filter(name__endswith="ya")
    starts_with_ends_with_regex = User.objects.filter(name__regex=r'^S.*a$')

    # --------------------------------------------------
    # 5. UPDATE OPERATIONS
    # --------------------------------------------------

    if User.objects.filter(id=1).exists():
        u = User.objects.get(id=1)
        u.age = 35
        u.save()

    User.objects.filter(age__lt=18).update(is_active=False)

    # --------------------------------------------------
    # 6. DELETE OPERATIONS (SAFE)
    # --------------------------------------------------

    User.objects.filter(id=1).delete()
    User.objects.filter(is_active=False).delete()

    # --------------------------------------------------
    # 7. COUNT / EXISTS
    # --------------------------------------------------

    total_count = User.objects.count()
    email_exists = User.objects.filter(email="x@mail.com").exists()

    # --------------------------------------------------
    # 8. ORDERING / LIMITS
    # --------------------------------------------------

    ordered_asc = User.objects.order_by("age")
    ordered_desc = User.objects.order_by("-age")
    limited = User.objects.all()[:5]
    offset = User.objects.all()[5:10]

    # --------------------------------------------------
    # 9. VALUES / DISTINCT
    # --------------------------------------------------

    dict_output = User.objects.values("name", "age")
    tuple_output = User.objects.values_list("name", "age")
    flat_list = User.objects.values_list("name", flat=True)
    distinct_ages = User.objects.values("age").distinct()

    # --------------------------------------------------
    # 10. AGGREGATION & ANNOTATION
    # --------------------------------------------------

    avg_age = User.objects.aggregate(Avg("age"))
    max_age = User.objects.aggregate(Max("age"))
    count_users = User.objects.aggregate(Count("id"))   # aggregate - single result
    grouped = User.objects.values("is_active").annotate(total=Count("id"))   # annotate - based on active - count - gropu by or multiple results

    # --------------------------------------------------
    # 11. F EXPRESSIONS
    # --------------------------------------------------

    User.objects.update(age=F("age") + 1)  # update values directly in columns

    # --------------------------------------------------
    # 12. TRANSACTION
    # --------------------------------------------------

    try:
        with transaction.atomic():  # either all worked or nothing even one line fails
            User.objects.create(
                name="SamTx",
                age=30,
                email="sam_tx@mail.com"
            )
    except IntegrityError:
        pass

    # --------------------------------------------------
    # 13. RAW SQL
    # --------------------------------------------------

    raw_users = User.objects.raw(
        "SELECT * FROM core_user WHERE age > %s", [25]
    )

    # ORM → SQL
    print(User.objects.filter(age__gt=25).query)

    return JsonResponse(
        {
            "success": True,
            "count": total_count,
        },
        status=200
    )

def advanced_django_orm():
    # ------------------------------------
    # OneToOne → use FIELD name in select_related
    # ------------------------------------
    users = User.objects.select_related("profile")

    for user in users:
        if user.profile is not None:   # safest check
            print(user.profile.bio)

    # ------------------------------------
    # ManyToMany → use FIELD name in prefetch_related
    # ------------------------------------
    data = User.objects.prefetch_related("groups")

    for user in data:
        print(user.groups.all())

    print(len(connection.queries), "length of queries")

    # ------------------------------------
    # get_or_create
    # ------------------------------------
    user_data, created = User.objects.get_or_create(
        email="a@mail.com",
        defaults={"name": "A", "age": 25}
    )
    print(user_data, created)

    # ------------------------------------
    # update_or_create
    # ------------------------------------
    user_d, is_created = User.objects.update_or_create(
        email="a@mail.com",
        defaults={"name": "A", "age": 25}
    )
    print(user_d, is_created)

    # ------------------------------------
    # related_name
    # ------------------------------------
    
    prof = Profile.objects.first()
    print(prof.profile_data)
    
    groups = Group.objects.first()
    print(groups.groups_data.all())
    
    # ------------------------------------
    # conditional annotation - case when
    # ------------------------------------

    users = User.objects.annotate(
        age_group=Case(
            When(age__lt=18, then=Value("Minor")),
            When(age__gte=18, age__lt=60, then=Value("Adult")),
            default=Value("Senior"),
            output_field=CharField(),
        )
    )
    for u in users:
        print(u.name, u.age_group)
    
    # ------------------------------------
    # conditional boolean flag - expression wrapper
    # ------------------------------------
    
    users1 = User.objects.annotate(
        is_contactable=ExpressionWrapper(
            Q(email__isnull=False) | Q(phone__isnull=False),
            output_field=BooleanField()
        )
    )
    print(users1)
    
    # ------------------------------------
    # conditional logic - Q filters
    # ------------------------------------
    
    users2 = User.active_users.active().filter(
        Q(age__gte=18) | Q(groups__name="Admin")
    ).distinct()
    print(users2)
    
    # ------------------------------------
    # conditional logic across relationships
    # ------------------------------------
    
    users3 = User.objects.filter(profile__isnull=False) # with profile
    users4 = User.objects.filter(profile__isnull=True) # without profile

    # ------------------------------------
    # conditional annotation based on related models - “For THIS row, plug its value into the inner query.”
    # ------------------------------------
    
    admin_users = User.objects.annotate(
        is_admin=Exists(
            Group.objects.filter(  # based on inner query results will create a dynamic column in outer table
                groups_data=OuterRef("pk"), # OuterRef lets a subquery refer to a field from the outer query row
                name="Admin"
            )
        )
    )
    print(admin_users)
    
    same_age_users = User.objects.annotate(
        has_age_twin=Exists(
            User.objects.filter(
                age=OuterRef("age") # checks another user exists with the same age
            ).exclude(pk=OuterRef("pk"))
        )
    )
    print(same_age_users)
    
    # ------------------------------------
    # conditional update on database level
    # ------------------------------------
    User.objects.filter(
        Q(email__isnull=True),
        Q(phone__isnull=True)
    ).update(is_active=False)
    
    # ------------------------------------
    # conditional ordering - active users first
    # ------------------------------------

    users = User.objects.order_by(
        Case(
            When(is_active=True, then=0),
            default=1,
            output_field=IntegerField()
        ),
        "-created_at"
    )
    print(users)
    
    # ------------------------------------
    # conditional aggregation
    # ------------------------------------
    
    User.objects.aggregate(
        active_count=Count("id", filter=Q(is_active=True)),
        inactive_count=Count("id", filter=Q(is_active=False)),
    )

    # ------------------------------------
    # sub query
    # ------------------------------------
    
    latest_age = User.objects.filter(
        id=OuterRef("pk") 
    ).values("age")[:1]

    latest_age_users = User.objects.annotate(latest_age=Subquery(latest_age)) # Subquery is needed when annotation is row-dependent and non-aggregated
    print(latest_age_users)
    
    # ------------------------------------
    # Prefetch - custom
    # ------------------------------------
    User.objects.prefetch_related( # Just need all related objects
        Prefetch(   # Filter related objects
            "groups",
            queryset=Group.objects.filter(name="Admin"),
            to_attr="admin_groups"
        )
    )

    # ------------------------------------
    # defer() / only() - query optimization - reduces memory & query cost
    # ------------------------------------
    User.objects.only("id", "name")    # only fetch or load these fields
    User.objects.defer("bio", "phone") # fetch everything except these fields

    # ------------------------------------
    # select_for_update() - real transaction control
    # ------------------------------------
    # with transaction.atomic(): # this alone wont lock rows
    #     user = User.objects.select_for_update().get(id=1) # this lock rows - useful for financial and concurrency systems
    #     user.age += 1
    #     user.save()

    with transaction.atomic():
        user = (
            User.objects
            .select_for_update() # this lock rows - useful for financial and concurrency systems
            .filter(id=1)
            .first()
        )

        if user:
            user.age += 1
            user.save()

    # Database functions
    User.objects.annotate(
        lower_name=Lower("name")
    )
    
    # ------------------------------------
    # explain() - query plan analysis
    # ------------------------------------
    print(User.objects.filter(age__gt=25).explain())
    
advanced_django_orm()