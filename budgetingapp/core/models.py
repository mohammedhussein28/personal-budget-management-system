from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.core.validators import MinValueValidator


class Category(models.Model):
    """
    Represents a user-defined category for income or expense transactions.
    Each category belongs to one user and is used to classify transactions.
    """

    TYPE_CHOICES = [
        ("expense", "Expense"),
        ("income", "Income"),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="categories")
    name = models.CharField(max_length=100)
    type = models.CharField(max_length=10, choices=TYPE_CHOICES)
    icon = models.CharField(max_length=50, blank=True, null=True)
    color = models.CharField(max_length=7, default="#4CAF50")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Categories"
        ordering = ["name"]
        unique_together = ["user", "name"]

    def __str__(self):
        return f"{self.name} ({self.get_type_display()})"


class Transaction(models.Model):
    """
    Stores a single financial transaction (income or expense) linked to a user and category.
    Each transaction has a positive amount; the type (income/expense) comes from the category.
    """

    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="transactions"
    )
    category = models.ForeignKey(
        Category, on_delete=models.CASCADE, related_name="transactions"
    )
    amount = models.DecimalField(
        max_digits=10, decimal_places=2, validators=[MinValueValidator(0.01)]
    )
    date = models.DateField(default=timezone.now)
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    @property
    def type(self):
        return self.category.type

    class Meta:
        ordering = ["-date", "-created_at"]

    def __str__(self):
        return f"{self.category.type.title()}: ${self.amount} - {self.category.name}"


class Budget(models.Model):
    """
    Defines a spending limit for a specific expense category within a given month.
    Tracks how much has been spent and calculates remaining budget and progress percentage.
    """

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="budgets")
    category = models.ForeignKey(
        Category, on_delete=models.CASCADE, related_name="budgets"
    )
    limit = models.DecimalField(
        max_digits=10, decimal_places=2, validators=[MinValueValidator(0.01)]
    )
    month = models.DateField(default=timezone.now)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ["user", "category", "month"]
        ordering = ["category__name"]

    def __str__(self):
        return f"{self.category.name} - ${self.limit}"

    @property
    def spent(self):
        """Total expense transactions for this category in this budget's month."""
        return (
            Transaction.objects.filter(
                user=self.user,
                category=self.category,
                category__type="expense",
                date__year=self.month.year,
                date__month=self.month.month,
            ).aggregate(total=models.Sum("amount"))["total"]
            or 0
        )

    @property
    def remaining(self):
        return self.limit - self.spent

    @property
    def progress(self):
        return float(self.spent / self.limit * 100) if self.limit > 0 else 0


class Goal(models.Model):
    """
    Represents a savings goal with target amount and deadline.
    Tracks progress as the user adds money toward the goal.
    Can be active, completed, or cancelled.
    """

    STATUS_CHOICES = [
        ("active", "Active"),
        ("completed", "Completed"),
        ("cancelled", "Cancelled"),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="goals")
    name = models.CharField(max_length=200)
    target_amount = models.DecimalField(
        max_digits=10, decimal_places=2, validators=[MinValueValidator(0.01)]
    )
    current_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    deadline = models.DateField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="active")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["deadline"]

    def __str__(self):
        return self.name

    @property
    def progress(self):
        return (
            float(self.current_amount / self.target_amount * 100)
            if self.target_amount > 0
            else 0
        )

    @property
    def remaining(self):
        return self.target_amount - self.current_amount


class Notification(models.Model):
    """
    Stores system notifications for users, such as budget warnings or goal completions.
    Tracks whether the notification has been read and includes an icon for visual display.
    """

    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="notifications"
    )
    title = models.CharField(max_length=200, default="Notification")
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    icon = models.CharField(max_length=50, default="info")
    icon_color = models.CharField(max_length=20, default="blue")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title


class UserPreferences(models.Model):
    """
    Stores per-user preferences (currency, language, theme) in the database
    so they persist across sessions and devices.
    """

    CURRENCY_CHOICES = [
        ("USD", "USD - US Dollar ($)"),
        ("EUR", "EUR - Euro (€)"),
        ("GBP", "GBP - British Pound (£)"),
        ("EGP", "EGP - Egyptian Pound (ج.م)"),
    ]
    LANGUAGE_CHOICES = [
        ("en", "English"),
        ("ar", "العربية (Arabic)"),
    ]
    THEME_CHOICES = [
        ("light", "Light"),
        ("dark", "Dark"),
    ]

    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name="preferences"
    )
    currency = models.CharField(max_length=3, default="USD", choices=CURRENCY_CHOICES)
    language = models.CharField(max_length=5, default="en", choices=LANGUAGE_CHOICES)
    theme = models.CharField(max_length=10, default="light", choices=THEME_CHOICES)

    def __str__(self):
        return f"{self.user.username} preferences"

    @property
    def currency_symbol(self):
        symbols = {"USD": "$", "EUR": "€", "GBP": "£", "EGP": "ج.م"}
        return symbols.get(self.currency, "$")