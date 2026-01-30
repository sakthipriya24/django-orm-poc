Core QuerySet Operations

✔ create, get, filter, exclude
✔ update, delete, bulk_create
✔ exists, count, slicing
✔ values, values_list, distinct

🔍 Lookups & Conditions

✔ Numeric lookups (gt, gte, lt, range, in)
✔ NULL checks
✔ String lookups (contains, icontains, startswith, endswith, regex)
✔ Q() objects (AND / OR logic)

🧮 Aggregation & Computation

✔ aggregate() vs annotate()
✔ Avg, Min, Max, Sum, Count
✔ Conditional aggregation using filter=Q(...)
✔ F() expressions

🧠 Conditional Logic (SQL-level)

✔ Case / When / Value
✔ Conditional ordering
✔ Conditional updates
✔ Boolean annotations via ExpressionWrapper

🔗 Relationships & Performance

✔ select_related (FK / OneToOne)
✔ prefetch_related (M2M)
✔ Custom Prefetch with filtered queryset
✔ Correct use of related_name

🔁 Subqueries & Row-Level Logic (Advanced)

✔ Subquery
✔ OuterRef
✔ Exists
✔ Per-row dependent annotations
✔ Correct mental model (inner query per row)

🧵 Transactions & Concurrency

✔ transaction.atomic()
✔ Safe handling of IntegrityError
✔ select_for_update() with row locking
✔ Correct .filter().first() safety

🧪 Raw SQL & Debugging

✔ raw()
✔ .query inspection
✔ .explain() query plan
✔ DB functions (Lower)

🧩 Custom QuerySet vs Manager

✔ Custom QuerySet with chaining
✔ Understanding why manager-only methods are dead ends
✔ Correct usage of as_manager()
