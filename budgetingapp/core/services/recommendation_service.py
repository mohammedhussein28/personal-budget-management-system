# core/services/recommendation_service.py
from decimal import Decimal
from django.db.models import Sum
from django.utils import timezone
from core.models import Transaction, Budget, Goal


def generate_recommendations(user):
    """
    Generates AI-style financial recommendations based on user data.
    """
    recommendations = []
    now = timezone.now()
    current_month = now.month
    current_year = now.year

    # Get expenses and incomes using category type
    expenses = Transaction.objects.filter(
        user=user,
        category__type='expense',
        date__year=current_year,
        date__month=current_month
    )
    
    incomes = Transaction.objects.filter(
        user=user,
        category__type='income',
        date__year=current_year,
        date__month=current_month
    )

    # Monthly expenses
    monthly_expenses = expenses.aggregate(total=Sum('amount'))['total'] or Decimal('0')
    monthly_expenses_float = float(monthly_expenses)

    if monthly_expenses_float > 5000:
        recommendations.append({
            "type": "warning",
            "icon": "warning",
            "message": "Your monthly expenses are unusually high ($5,000+). Consider reviewing your spending habits.",
            "action": "Review Transactions"
        })
    elif monthly_expenses_float > 3000:
        recommendations.append({
            "type": "info",
            "icon": "info",
            "message": f"Your monthly expenses are ${monthly_expenses_float:,.2f}. Try to save at least 20% of your income.",
            "action": "View Budgets"
        })

    # Budget analysis
    budgets = Budget.objects.filter(user=user)
    
    for budget in budgets:
        if budget.limit > 0:
            spent_float = float(budget.spent)
            limit_float = float(budget.limit)
            spent_percentage = (spent_float / limit_float) * 100
            
            if spent_percentage >= 100:
                recommendations.append({
                    "type": "danger",
                    "icon": "error",
                    "message": f"Budget exceeded for {budget.category.name}! Spent ${spent_float:,.2f} / ${limit_float:,.2f}",
                    "action": "Adjust Budget"
                })
            elif spent_percentage >= 85:
                recommendations.append({
                    "type": "warning",
                    "icon": "warning",
                    "message": f"Near limit: {budget.category.name} budget is at {spent_percentage:.0f}% used.",
                    "action": "View Budgets"
                })

    # Goal analysis
    goals = Goal.objects.filter(user=user, status='active')
    
    for goal in goals:
        if goal.target_amount > 0:
            current_float = float(goal.current_amount)
            target_float = float(goal.target_amount)
            progress = (current_float / target_float) * 100
            
            if progress >= 80:
                recommendations.append({
                    "type": "success",
                    "icon": "celebration",
                    "message": f"Almost there! Goal '{goal.name}' is {progress:.0f}% complete.",
                    "action": "Update Goal"
                })

    # Income vs Expenses
    monthly_income = incomes.aggregate(total=Sum('amount'))['total'] or Decimal('0')
    monthly_income_float = float(monthly_income)

    if monthly_income_float > 0:
        savings_rate = ((monthly_income_float - monthly_expenses_float) / monthly_income_float) * 100
        
        if savings_rate < 10:
            recommendations.append({
                "type": "warning",
                "icon": "savings",
                "message": f"Your savings rate is only {savings_rate:.0f}%. Aim for at least 20%.",
                "action": "Create Goal"
            })
        elif savings_rate > 30:
            recommendations.append({
                "type": "success",
                "icon": "celebration",
                "message": f"Excellent! You're saving {savings_rate:.0f}% of your income.",
                "action": "View Goals"
            })

    # Top spending category
    top_category = expenses.values('category__name').annotate(
        total=Sum('amount')
    ).order_by('-total').first()

    if top_category and top_category['total']:
        top_category_total = float(top_category['total'])
        if top_category_total > monthly_expenses_float * 0.4:
            recommendations.append({
                "type": "info",
                "icon": "category",
                "message": f"Your largest expense is {top_category['category__name']} (${top_category_total:,.2f}). Consider setting a budget.",
                "action": "Create Budget"
            })

    # Default message
    if not recommendations:
        recommendations.append({
            "type": "success",
            "icon": "check_circle",
            "message": "Great job! Your finances look healthy. Keep up the good work!",
            "action": "View Dashboard"
        })

    return recommendations