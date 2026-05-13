from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.models import User
from django.contrib.auth.hashers import check_password
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.contrib import messages
from django.db.models import Sum, Q
from django.http import JsonResponse, HttpResponse
from django.utils import timezone

from decimal import Decimal, DecimalException
import json
import csv
from datetime import datetime

from .models import Category, Transaction, Budget, Goal, Notification, UserPreferences
from .services.recommendation_service import generate_recommendations
from decimal import Decimal

# ==================== HELPERS ====================


def check_budget_alert(user, category, transaction_date):
    """
    Checks whether a transaction causes the user to reach or exceed
    a budget threshold and creates a notification if needed.
    """
    budget = Budget.objects.filter(
        user=user,
        category=category,
        month__year=transaction_date.year,
        month__month=transaction_date.month,
    ).first()

    if not budget:
        return

    spent = budget.spent
    limit = budget.limit

    if spent >= limit:
        Notification.objects.create(
            user=user,
            title="Budget Exceeded",
            message=f"You exceeded your budget for {category.name}! Spent: ${spent:.2f} / Limit: ${limit:.2f}",
            icon="warning",
            icon_color="red",
        )
    elif spent >= Decimal("0.8") * limit:
        percentage = round(float(spent / limit) * 100)
        Notification.objects.create(
            user=user,
            title="Budget Warning",
            message=f"You've used {percentage}% of your {category.name} budget (${spent:.2f} / ${limit:.2f})",
            icon="warning",
            icon_color="orange",
        )


def get_user_prefs(user):
    """Return UserPreferences, creating defaults if they don't exist yet."""
    prefs, _ = UserPreferences.objects.get_or_create(user=user)
    return prefs


# ==================== AUTH VIEWS ====================


def register_view(request):
    """
    Handles user registration. Validates password strength, confirmation,
    and username uniqueness. On success, redirects to login page.
    """
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        email = request.POST.get("email", "").strip()
        password = request.POST.get("password1", "")
        password2 = request.POST.get("password2", "")

        if not username:
            messages.error(request, "Username is required.")
            return render(request, "register.html")

        if password != password2:
            messages.error(request, "Passwords do not match.")
            return render(request, "register.html")

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
            return render(request, "register.html")

        # Run Django's built-in password validators
        try:
            validate_password(password)
        except ValidationError as e:
            for error in e.messages:
                messages.error(request, error)
            return render(request, "register.html")

        User.objects.create_user(username=username, email=email, password=password)
        messages.success(request, "Account created successfully! Please login.")
        return redirect("login")

    return render(request, "register.html")


# ==================== DASHBOARD ====================


@login_required
def dashboard(request):
    """
    Renders the main dashboard with correct financial summary.
    Income and expenses are separated by category type, not amount sign.
    """
    user = request.user
    now = timezone.now()

    search_query = request.GET.get("search", "")

    # --- Income & Expenses (filtered by category type, not amount sign) ---
    income_qs = Transaction.objects.filter(user=user, category__type="income")
    expense_qs = Transaction.objects.filter(user=user, category__type="expense")

    if search_query:
        income_qs = income_qs.filter(
            Q(description__icontains=search_query)
            | Q(category__name__icontains=search_query)
        )
        expense_qs = expense_qs.filter(
            Q(description__icontains=search_query)
            | Q(category__name__icontains=search_query)
        )

    total_income = income_qs.aggregate(total=Sum("amount"))["total"] or 0
    total_expenses = expense_qs.aggregate(total=Sum("amount"))["total"] or 0
    total_balance = float(total_income) - float(total_expenses)

    # Monthly figures
    monthly_income = (
        income_qs.filter(
            date__year=now.year, date__month=now.month
        ).aggregate(total=Sum("amount"))["total"]
        or 0
    )
    monthly_expenses = (
        expense_qs.filter(
            date__year=now.year, date__month=now.month
        ).aggregate(total=Sum("amount"))["total"]
        or 0
    )

    # Counts
    all_transactions = Transaction.objects.filter(user=user)
    if search_query:
        all_transactions = all_transactions.filter(
            Q(description__icontains=search_query)
            | Q(category__name__icontains=search_query)
        )
    total_transactions = all_transactions.count()
    active_budgets_count = Budget.objects.filter(user=user).count()
    active_goals_count = Goal.objects.filter(user=user, status="active").count()
    unread_notifications_count = Notification.objects.filter(
        user=user, is_read=False
    ).count()

    # Budget status for current month
    budgets = Budget.objects.filter(
        user=user, month__year=now.year, month__month=now.month
    ).select_related("category")

    budget_status = []
    exceeded_budgets = []
    total_budget_limit = 0
    total_budget_spent = 0

    for budget in budgets:
        spent = float(budget.spent)
        limit = float(budget.limit)
        total_budget_limit += limit
        total_budget_spent += spent
        budget_status.append(
            {
                "category": budget.category,
                "limit": limit,
                "spent": spent,
                "progress": budget.progress,
            }
        )
        if spent > limit:
            exceeded_budgets.append(budget.category.name)

    remaining_budget = total_budget_limit - total_budget_spent

    # Recent transactions
    recent_transactions = (
        Transaction.objects.filter(user=user)
        .select_related("category")
        .order_by("-date")[:5]
    )

    # AI recommendations
    recommendations = generate_recommendations(user)

    context = {
        "total_balance": round(total_balance, 2),
        "monthly_income": round(float(monthly_income), 2),
        "monthly_expenses": round(float(monthly_expenses), 2),
        "remaining_budget": round(remaining_budget, 2),
        "total_transactions": total_transactions,
        "active_budgets_count": active_budgets_count,
        "active_goals_count": active_goals_count,
        "recent_transactions": recent_transactions,
        "budget_status": budget_status,
        "exceeded_budgets": exceeded_budgets,
        "unread_notifications_count": unread_notifications_count,
        "search_query": search_query,
        "recommendations": recommendations,
    }

    return render(request, "dashboard.html", context)


# ==================== CATEGORIES ====================


@login_required
def categories(request):
    """Displays all categories belonging to the logged-in user."""
    categories_list = Category.objects.filter(user=request.user)
    return render(request, "categories.html", {"categories": categories_list})


@login_required
def add_category(request):
    """
    Processes POST request to create a new category for the user.
    Validates name uniqueness before saving.
    """
    if request.method == "POST":
        name = request.POST.get("name", "").strip()
        type_choice = request.POST.get("type")

        if not name:
            messages.error(request, "Category name is required.")
        elif type_choice not in ("income", "expense"):
            messages.error(request, "Invalid category type.")
        elif Category.objects.filter(user=request.user, name__iexact=name).exists():
            messages.error(request, "Category already exists.")
        else:
            Category.objects.create(user=request.user, name=name, type=type_choice)
            messages.success(request, "Category created successfully!")

    return redirect("categories")


@login_required
def edit_category(request, id):
    """GET shows edit form; POST updates the category."""
    category = get_object_or_404(Category, id=id, user=request.user)

    if request.method == "POST":
        name = request.POST.get("name", "").strip()
        type_choice = request.POST.get("type")

        if not name:
            messages.error(request, "Category name is required.")
            return render(request, "edit_category.html", {"category": category})

        category.name = name
        category.type = type_choice
        category.save()
        messages.success(request, "Category updated successfully!")
        return redirect("categories")

    return render(request, "edit_category.html", {"category": category})


@login_required
def delete_category(request, id):
    """
    Deletes a category via POST request. Returns JSON response.
    Prevents deletion if category has associated transactions.
    """
    if request.method == "POST":
        category = get_object_or_404(Category, id=id, user=request.user)
        if Transaction.objects.filter(category=category).exists():
            return JsonResponse(
                {
                    "success": False,
                    "error": "Category has transactions. Delete transactions first.",
                }
            )
        category.delete()
        return JsonResponse({"success": True})
    return JsonResponse({"success": False})


# ==================== TRANSACTIONS ====================


@login_required
def transactions(request):
    """
    Displays all user transactions with filtering (search, type, category)
    and pagination (25 per page).
    """
    search_query = request.GET.get("search", "")
    type_filter = request.GET.get("type", "all")
    category_filter = request.GET.get("category", "all")

    transactions_list = Transaction.objects.filter(user=request.user).select_related(
        "category"
    )

    if search_query:
        transactions_list = transactions_list.filter(
            Q(description__icontains=search_query)
            | Q(category__name__icontains=search_query)
        )

    if type_filter != "all":
        transactions_list = transactions_list.filter(category__type=type_filter)

    if category_filter != "all":
        transactions_list = transactions_list.filter(category__name=category_filter)

    transactions_list = transactions_list.order_by("-date")

    # Pagination — 25 per page
    paginator = Paginator(transactions_list, 25)
    page_number = request.GET.get("page", 1)
    page_obj = paginator.get_page(page_number)

    categories_list = Category.objects.filter(user=request.user)

    return render(
        request,
        "transactions.html",
        {
            "transactions": page_obj,
            "categories": categories_list,
            "search_query": search_query,
            "type_filter": type_filter,
            "category_filter": category_filter,
            "is_paginated": paginator.num_pages > 1,
            "page_obj": page_obj,
        },
    )


@login_required
def add_transaction(request):
    """
    Processes POST request to create a new transaction.
    Creates a notification and triggers budget alert for expenses.
    """
    if request.method == "POST":
        category_id = request.POST.get("category_id")
        amount_str = request.POST.get("amount", "").strip()
        date_str = request.POST.get("date", "").strip()
        description = request.POST.get("description", "").strip()

        if not amount_str:
            messages.error(request, "Amount is required.")
            return redirect("transactions")

        try:
            amount = Decimal(amount_str)
            if amount <= 0:
                raise ValueError("Amount must be positive.")
        except (ValueError, DecimalException):
            messages.error(request, "Invalid amount. Please enter a positive number.")
            return redirect("transactions")

        if date_str:
            try:
                transaction_date = datetime.strptime(date_str, "%Y-%m-%d").date()
            except ValueError:
                messages.error(request, "Invalid date format.")
                return redirect("transactions")
        else:
            transaction_date = timezone.now().date()

        category = get_object_or_404(Category, id=category_id, user=request.user)

        transaction = Transaction.objects.create(
            user=request.user,
            category=category,
            amount=amount,
            date=transaction_date,
            description=description,
        )

        # Notification
        if category.type == "expense":
            Notification.objects.create(
                user=request.user,
                title="New Expense",
                message=f"You spent ${transaction.amount} on {transaction.category.name}",
                icon="shopping_cart",
                icon_color="red",
            )
            check_budget_alert(request.user, category, transaction_date)
        else:
            Notification.objects.create(
                user=request.user,
                title="New Income",
                message=f"You received ${transaction.amount} from {transaction.category.name}",
                icon="trending_up",
                icon_color="green",
            )

        messages.success(request, "Transaction added successfully!")
        return redirect("transactions")

    return redirect("transactions")


@login_required
def edit_transaction(request, id):
    """GET shows edit form; POST updates the transaction."""
    transaction = get_object_or_404(Transaction, id=id, user=request.user)

    if request.method == "POST":
        category_id = request.POST.get("category_id")
        amount_str = request.POST.get("amount", "").strip()
        date_str = request.POST.get("date", "").strip()
        description = request.POST.get("description", "").strip()

        try:
            amount = Decimal(amount_str)
            if amount <= 0:
                raise ValueError
        except (ValueError, DecimalException):
            messages.error(request, "Invalid amount format.")
            return redirect("edit_transaction", id=id)

        try:
            transaction_date = (
                datetime.strptime(date_str, "%Y-%m-%d").date()
                if date_str
                else timezone.now().date()
            )
        except ValueError:
            messages.error(request, "Invalid date format.")
            return redirect("edit_transaction", id=id)

        category = get_object_or_404(Category, id=category_id, user=request.user)

        transaction.category = category
        transaction.amount = amount
        transaction.date = transaction_date
        transaction.description = description
        transaction.save()

        messages.success(request, "Transaction updated successfully!")
        return redirect("transactions")

    categories_list = Category.objects.filter(user=request.user)
    return render(
        request,
        "edit_transaction.html",
        {
            "transaction": transaction,
            "categories": categories_list,
        },
    )


@login_required
def delete_transaction(request, id):
    """Deletes a transaction via POST. Returns JSON response."""
    if request.method == "POST":
        transaction = get_object_or_404(Transaction, id=id, user=request.user)
        transaction.delete()
        return JsonResponse({"success": True})
    return JsonResponse({"success": False})


# ==================== BUDGETS ====================


@login_required
def budgets(request):
    """
    Displays all budgets for the logged-in user with progress status.
    Uses select_related to avoid N+1 queries on category lookups.
    """
    budgets_list = Budget.objects.filter(user=request.user).select_related("category")
    categories_list = Category.objects.filter(user=request.user, type="expense")

    for budget in budgets_list:
        progress = budget.progress
        if progress >= 100:
            budget.status = "Exceeded"
            budget.status_class = "red"
        elif progress >= 75:
            budget.status = "Near Limit"
            budget.status_class = "yellow"
        else:
            budget.status = "Safe"
            budget.status_class = "green"

    return render(
        request,
        "budgets.html",
        {"budgets": budgets_list, "categories": categories_list},
    )


@login_required
def add_budget(request):
    """
    Creates or updates a budget for a specific category and month.
    Uses get_or_create; updates limit if budget already exists for that month.
    """
    if request.method == "POST":
        category_id = request.POST.get("category_id")
        limit_str = request.POST.get("limit", "").strip()

        try:
            limit = Decimal(limit_str)
            if limit <= 0:
                raise ValueError
        except (ValueError, DecimalException):
            messages.error(request, "Invalid budget limit.")
            return redirect("budgets")

        now = timezone.now()
        month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

        category = get_object_or_404(
            Category, id=category_id, user=request.user, type="expense"
        )

        budget, created = Budget.objects.get_or_create(
            user=request.user,
            category=category,
            month=month_start,
            defaults={"limit": limit},
        )

        if not created:
            budget.limit = limit
            budget.save()
            messages.info(request, "Budget updated successfully!")
        else:
            messages.success(request, "Budget added successfully!")

        return redirect("budgets")

    return redirect("budgets")


@login_required
def edit_budget(request, id):
    """GET shows edit form; POST updates the budget."""
    budget = get_object_or_404(Budget, id=id, user=request.user)

    if request.method == "POST":
        limit_str = request.POST.get("limit", "").strip()
        category_id = request.POST.get("category_id")

        try:
            limit = Decimal(limit_str)
            if limit <= 0:
                raise ValueError
        except (ValueError, DecimalException):
            messages.error(request, "Invalid budget limit.")
            return redirect("edit_budget", id=id)

        category = get_object_or_404(
            Category, id=category_id, user=request.user, type="expense"
        )
        budget.category = category
        budget.limit = limit
        budget.save()
        messages.success(request, "Budget updated successfully!")
        return redirect("budgets")

    categories_list = Category.objects.filter(user=request.user, type="expense")
    return render(
        request,
        "edit_budget.html",
        {"budget": budget, "categories": categories_list},
    )


@login_required
def delete_budget(request, id):
    """Deletes a budget via POST. Returns JSON response."""
    if request.method == "POST":
        budget = get_object_or_404(Budget, id=id, user=request.user)
        budget.delete()
        return JsonResponse({"success": True})
    return JsonResponse({"success": False})


# ==================== GOALS ====================


@login_required
def goals(request):
    """Displays all savings goals for the logged-in user."""
    goals_list = Goal.objects.filter(user=request.user)
    return render(request, "goals.html", {"goals": goals_list})


@login_required
def add_goal(request):
    """
    Creates a new savings goal from POST form data.
    Validates all required fields before saving.
    """
    if request.method == "POST":
        name = request.POST.get("name", "").strip()
        deadline_str = request.POST.get("deadline", "").strip()
        target_str = request.POST.get("target_amount", "").strip()

        if not name:
            messages.error(request, "Goal name is required.")
            return redirect("goals")

        try:
            target_amount = Decimal(target_str)
            if target_amount <= 0:
                raise ValueError
        except (ValueError, DecimalException):
            messages.error(request, "Invalid target amount. Must be a positive number.")
            return redirect("goals")

        try:
            deadline = datetime.strptime(deadline_str, "%Y-%m-%d").date()
        except (ValueError, TypeError):
            messages.error(request, "Invalid deadline date.")
            return redirect("goals")

        Goal.objects.create(
            user=request.user,
            name=name,
            target_amount=target_amount,
            deadline=deadline,
        )
        messages.success(request, "Goal created successfully!")

    return redirect("goals")


@login_required
def update_goal_progress(request, id):
    """
    Adds an amount to a goal's current progress.
    Marks goal as completed when target is reached.
    """
    goal = get_object_or_404(Goal, id=id, user=request.user)

    if request.method == "POST":
        amount_str = request.POST.get("amount", "").strip()

        if not amount_str:
            messages.error(request, "Please enter an amount.")
            return redirect("goals")

        try:
            amount = Decimal(amount_str)
            if amount <= 0:
                messages.error(request, "Amount must be greater than 0.")
                return redirect("goals")

            goal.current_amount += amount

            if goal.current_amount >= goal.target_amount:
                goal.current_amount = goal.target_amount
                goal.status = "completed"
                messages.success(
                    request,
                    f'Congratulations! You completed your goal "{goal.name}"!',
                )
                Notification.objects.create(
                    user=request.user,
                    title="Goal Completed!",
                    message=f"Congratulations! You completed your goal '{goal.name}'!",
                    icon="emoji_events",
                    icon_color="green",
                )
            else:
                remaining = goal.target_amount - goal.current_amount
                messages.success(
                    request,
                    f'Added ${amount:.2f} to "{goal.name}". ${remaining:.2f} remaining!',
                )
                Notification.objects.create(
                    user=request.user,
                    title="Goal Progress Updated",
                    message=f"You added ${amount:.2f} to '{goal.name}'. ${remaining:.2f} remaining!",
                    icon="trending_up",
                    icon_color="blue",
                )

            goal.save()

        except (ValueError, DecimalException):
            messages.error(request, "Invalid amount entered.")

    return redirect("goals")


@login_required
def edit_goal(request, id):
    """GET shows edit form; POST updates the goal."""
    goal = get_object_or_404(Goal, id=id, user=request.user)

    if request.method == "POST":
        name = request.POST.get("name", "").strip()
        target_str = request.POST.get("target_amount", "").strip()
        deadline_str = request.POST.get("deadline", "").strip()

        if not name:
            messages.error(request, "Goal name is required.")
            return render(request, "edit_goal.html", {"goal": goal})

        try:
            target_amount = Decimal(target_str)
            if target_amount <= 0:
                raise ValueError
        except (ValueError, DecimalException):
            messages.error(request, "Invalid target amount.")
            return render(request, "edit_goal.html", {"goal": goal})

        try:
            deadline = datetime.strptime(deadline_str, "%Y-%m-%d").date()
        except (ValueError, TypeError):
            messages.error(request, "Invalid deadline date.")
            return render(request, "edit_goal.html", {"goal": goal})

        goal.name = name
        goal.target_amount = target_amount
        goal.deadline = deadline
        goal.save()
        messages.success(request, "Goal updated successfully!")
        return redirect("goals")

    return render(request, "edit_goal.html", {"goal": goal})


@login_required
def delete_goal(request, id):
    """Deletes a goal via POST only. Returns JSON response."""
    if request.method == "POST":
        goal = get_object_or_404(Goal, id=id, user=request.user)
        goal.delete()
        return JsonResponse({"success": True})
    return JsonResponse({"success": False})


# ==================== REPORTS ====================


@login_required
def reports(request):
    """Renders the reports page with Chart.js visualisations."""
    return render(request, "reports.html")


@login_required
def reports_api(request):
    """
    Returns JSON data for reports page:
    - expenses by category for the selected month
    - income vs expenses totals
    - last 6 months expense trend (using accurate month arithmetic)
    """
    user = request.user
    now = timezone.now()

    month_param = request.GET.get("month")
    if month_param:
        try:
            year, month = map(int, month_param.split("-"))
            report_date = now.replace(year=year, month=month, day=1)
        except (ValueError, TypeError):
            report_date = now
    else:
        report_date = now

    # Expenses by category for selected month
    expenses = (
        Transaction.objects.filter(
            user=user,
            category__type="expense",
            date__year=report_date.year,
            date__month=report_date.month,
        )
        .values("category__name")
        .annotate(total=Sum("amount"))
        .order_by("-total")
    )

    categories_data = [e["category__name"] for e in expenses]
    amounts_data = [float(e["total"]) for e in expenses]

    # Income vs Expenses for selected month
    income_total = (
        Transaction.objects.filter(
            user=user,
            category__type="income",
            date__year=report_date.year,
            date__month=report_date.month,
        ).aggregate(total=Sum("amount"))["total"]
        or 0
    )

    expense_total = (
        Transaction.objects.filter(
            user=user,
            category__type="expense",
            date__year=report_date.year,
            date__month=report_date.month,
        ).aggregate(total=Sum("amount"))["total"]
        or 0
    )

    # Last 6 months trend — accurate month arithmetic (no timedelta approximation)
    months_labels = []
    totals = []
    for i in range(5, -1, -1):
        month_index = (now.month - 1 - i) % 12 + 1
        year_offset = now.year + ((now.month - 1 - i) // 12)
        total = (
            Transaction.objects.filter(
                user=user,
                category__type="expense",
                date__year=year_offset,
                date__month=month_index,
            ).aggregate(total=Sum("amount"))["total"]
            or 0
        )
        label_date = now.replace(year=year_offset, month=month_index, day=1)
        months_labels.append(label_date.strftime("%b %Y"))
        totals.append(float(total))

    return JsonResponse(
        {
            "categories": categories_data,
            "amounts": amounts_data,
            "income": float(income_total),
            "expenses": float(expense_total),
            "months": months_labels,
            "trend": totals,
        }
    )


# ==================== NOTIFICATIONS ====================


@login_required
def notifications(request):
    """Displays all notifications with unread count."""
    user_notifications = Notification.objects.filter(user=request.user).order_by(
        "-created_at"
    )
    unread_count = user_notifications.filter(is_read=False).count()
    return render(
        request,
        "notifications.html",
        {"notifications": user_notifications, "unread_count": unread_count},
    )


@login_required
def mark_all_notifications_read(request):
    """Marks all unread notifications as read."""
    if request.method == "POST":
        Notification.objects.filter(user=request.user, is_read=False).update(
            is_read=True
        )
        messages.success(request, "All notifications marked as read!")
    return redirect("notifications")


@login_required
def mark_notification_read(request, id):
    """Marks a single notification as read."""
    if request.method == "POST":
        notification = get_object_or_404(Notification, id=id, user=request.user)
        notification.is_read = True
        notification.save()
    return redirect("notifications")


@login_required
def delete_notification(request, id):
    """Deletes a notification via POST only."""
    if request.method == "POST":
        notification = get_object_or_404(Notification, id=id, user=request.user)
        notification.delete()
        messages.success(request, "Notification deleted!")
    return redirect("notifications")


# ==================== PROFILE ====================


@login_required
def profile(request):
    """
    Handles user profile management:
    - update profile info (username, email, names)
    - change password with full validation
    - update preferences (persisted in DB via UserPreferences)
    """
    user = request.user
    prefs = get_user_prefs(user)

    if request.method == "POST":

        if "update_profile" in request.POST:
            username = request.POST.get("username", "").strip()
            email = request.POST.get("email", "").strip()
            first_name = request.POST.get("first_name", "").strip()
            last_name = request.POST.get("last_name", "").strip()

            if not username:
                messages.error(request, "Username cannot be empty.")
            elif User.objects.exclude(id=user.id).filter(username=username).exists():
                messages.error(request, "Username already taken.")
            else:
                user.username = username
                user.email = email
                user.first_name = first_name
                user.last_name = last_name
                user.save()
                messages.success(request, "Profile updated successfully!")

            return redirect("profile")

        elif "change_password" in request.POST:
            current_password = request.POST.get("current_password", "")
            new_password = request.POST.get("new_password", "")
            confirm_password = request.POST.get("confirm_password", "")

            if not check_password(current_password, user.password):
                messages.error(request, "Current password is incorrect.")
            elif new_password != confirm_password:
                messages.error(request, "New passwords do not match.")
            else:
                try:
                    validate_password(new_password, user=user)
                except ValidationError as e:
                    for error in e.messages:
                        messages.error(request, error)
                    return redirect("profile")

                user.set_password(new_password)
                user.save()
                update_session_auth_hash(request, user)
                messages.success(request, "Password changed successfully!")

            return redirect("profile")

        elif "update_preferences" in request.POST:
            prefs.currency = request.POST.get("currency", "USD")
            prefs.language = request.POST.get("language", "en")
            prefs.theme = request.POST.get("theme", "light")
            prefs.save()
            messages.success(request, "Preferences saved successfully!")
            return redirect("profile")

    return render(request, "profile.html", {"preferences": prefs})


# ==================== EXPORT ====================


@login_required
def export(request):
    """Renders the export options page."""
    return render(request, "export.html")


@login_required
def export_transactions_csv(request):
    """Exports all user transactions as CSV."""
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="transactions.csv"'

    writer = csv.writer(response)
    writer.writerow(["Date", "Category", "Type", "Amount", "Description"])

    for t in Transaction.objects.filter(user=request.user).select_related("category"):
        writer.writerow(
            [
                t.date.strftime("%Y-%m-%d"),
                t.category.name,
                t.category.type.title(),
                f"{float(t.amount):.2f}",
                t.description or "",
            ]
        )

    return response


@login_required
def export_budgets_csv(request):
    """Exports all user budgets as CSV."""
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="budgets.csv"'

    writer = csv.writer(response)
    writer.writerow(["Category", "Budget Limit", "Amount Spent", "Remaining", "Progress %"])

    for b in Budget.objects.filter(user=request.user).select_related("category"):
        writer.writerow(
            [
                b.category.name,
                f"{float(b.limit):.2f}",
                f"{float(b.spent):.2f}",
                f"{float(b.remaining):.2f}",
                f"{b.progress:.1f}",
            ]
        )

    return response


@login_required
def export_goals_csv(request):
    """Exports all user savings goals as CSV."""
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="goals.csv"'

    writer = csv.writer(response)
    writer.writerow(
        ["Goal Name", "Target Amount", "Saved Amount", "Remaining", "Progress %", "Deadline", "Status"]
    )

    for g in Goal.objects.filter(user=request.user):
        writer.writerow(
            [
                g.name,
                f"{float(g.target_amount):.2f}",
                f"{float(g.current_amount):.2f}",
                f"{float(g.remaining):.2f}",
                f"{g.progress:.1f}",
                g.deadline.strftime("%Y-%m-%d"),
                g.status,
            ]
        )

    return response


@login_required
def export_all_data_json(request):
    """Exports all user data as JSON backup."""
    user = request.user
    transactions_qs = Transaction.objects.filter(user=user).select_related("category")
    budgets_qs = Budget.objects.filter(user=user).select_related("category")
    goals_qs = Goal.objects.filter(user=user)
    categories_qs = Category.objects.filter(user=user)

    total_income = (
        transactions_qs.filter(category__type="income").aggregate(total=Sum("amount"))["total"] or 0
    )
    total_expenses = (
        transactions_qs.filter(category__type="expense").aggregate(total=Sum("amount"))["total"] or 0
    )

    data = {
        "export_date": timezone.now().strftime("%Y-%m-%d %H:%M:%S"),
        "user": {"username": user.username, "email": user.email},
        "categories": [{"name": c.name, "type": c.type} for c in categories_qs],
        "transactions": [
            {
                "date": t.date.strftime("%Y-%m-%d"),
                "category": t.category.name,
                "type": t.category.type,
                "amount": float(t.amount),
                "description": t.description or "",
            }
            for t in transactions_qs
        ],
        "budgets": [
            {
                "category": b.category.name,
                "limit": float(b.limit),
                "month": b.month.strftime("%Y-%m"),
                "spent": float(b.spent),
                "remaining": float(b.remaining),
                "progress": round(b.progress, 1),
            }
            for b in budgets_qs
        ],
        "goals": [
            {
                "name": g.name,
                "target_amount": float(g.target_amount),
                "current_amount": float(g.current_amount),
                "remaining": float(g.remaining),
                "progress": round(g.progress, 1),
                "deadline": g.deadline.strftime("%Y-%m-%d"),
                "status": g.status,
            }
            for g in goals_qs
        ],
        "summary": {
            "total_income": float(total_income),
            "total_expenses": float(total_expenses),
            "net_balance": float(total_income) - float(total_expenses),
            "total_budgets": budgets_qs.count(),
            "total_goals": goals_qs.count(),
            "total_transactions": transactions_qs.count(),
        },
    }

    response = HttpResponse(
        json.dumps(data, indent=2, default=str), content_type="application/json"
    )
    response["Content-Disposition"] = 'attachment; filename="budget_manager_backup.json"'
    return response


# ==================== AI RECOMMENDATIONS ====================


@login_required
def ai_recommendations(request):
    """
    Dedicated page for AI-powered financial recommendations.
    Stats use correct income/expense separation by category type.
    """
    user = request.user
    now = timezone.now()

    recommendations = generate_recommendations(user)

    transactions_qs = Transaction.objects.filter(user=user)

    total_income = (
        transactions_qs.filter(category__type="income").aggregate(total=Sum("amount"))["total"] or 0
    )
    total_expenses = (
        transactions_qs.filter(category__type="expense").aggregate(total=Sum("amount"))["total"] or 0
    )
    monthly_income = (
        transactions_qs.filter(
            category__type="income",
            date__year=now.year,
            date__month=now.month,
        ).aggregate(total=Sum("amount"))["total"]
        or 0
    )
    monthly_expenses = (
        transactions_qs.filter(
            category__type="expense",
            date__year=now.year,
            date__month=now.month,
        ).aggregate(total=Sum("amount"))["total"]
        or 0
    )

    context = {
        "recommendations": recommendations,
        "total_income": round(float(total_income), 2),
        "total_expenses": round(float(total_expenses), 2),
        "monthly_income": round(float(monthly_income), 2),
        "monthly_expenses": round(float(monthly_expenses), 2),
        "active_budgets": Budget.objects.filter(user=user).count(),
        "active_goals": Goal.objects.filter(user=user, status="active").count(),
        "total_recommendations": len(recommendations),
    }

    return render(request, "ai_recommendations.html", context)