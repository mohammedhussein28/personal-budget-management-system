from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    # Auth
    path("register/", views.register_view, name="register"),
    path("login/", auth_views.LoginView.as_view(template_name="login.html"), name="login"),
    
    # Logout - redirects to login page
    path("logout/", auth_views.LogoutView.as_view(next_page="/login/"), name="logout"),
    
    # Dashboard
    path("", views.dashboard, name="dashboard"),
    path("dashboard/", views.dashboard, name="dashboard"),
    
    # Categories
    path("categories/", views.categories, name="categories"),
    path("add_category/", views.add_category, name="add_category"),
    path("categories/edit/<int:id>/", views.edit_category, name="edit_category"),
    path("categories/delete/<int:id>/", views.delete_category, name="delete_category"),
    
    # Transactions
    path("transactions/", views.transactions, name="transactions"),
    path("add_transaction/", views.add_transaction, name="add_transaction"),
    path("transactions/edit/<int:id>/", views.edit_transaction, name="edit_transaction"),
    path("transactions/delete/<int:id>/", views.delete_transaction, name="delete_transaction"),
    
    # Budgets
    path("budgets/", views.budgets, name="budgets"),
    path("add_budget/", views.add_budget, name="add_budget"),
    path("budgets/edit/<int:id>/", views.edit_budget, name="edit_budget"),
    path("budgets/delete/<int:id>/", views.delete_budget, name="delete_budget"),
    
    # Goals
    path("goals/", views.goals, name="goals"),
    path("add_goal/", views.add_goal, name="add_goal"),
    path("goals/edit/<int:id>/", views.edit_goal, name="edit_goal"),
    path("goals/delete/<int:id>/", views.delete_goal, name="delete_goal"),
    path("goals/update/<int:id>/", views.update_goal_progress, name="update_goal"),
    
    # Reports
    path("reports/", views.reports, name="reports"),
    path("reports/api/", views.reports_api, name="reports_api"),
    
    # Notifications
    path("notifications/", views.notifications, name="notifications"),
    path("notifications/mark-all/", views.mark_all_notifications_read, name="mark_all_notifications"),
    path("notifications/mark/<int:id>/", views.mark_notification_read, name="mark_notification"),
    path("notifications/delete/<int:id>/", views.delete_notification, name="delete_notification"),
    
    # Profile & Export
    path("profile/", views.profile, name="profile"),
    path("export/", views.export, name="export"),
    path("export/transactions/", views.export_transactions_csv, name="export_transactions"),
    path("export/budgets/", views.export_budgets_csv, name="export_budgets"),
    path("export/goals/", views.export_goals_csv, name="export_goals"),
    path("export/all/", views.export_all_data_json, name="export_all"),
    # Add to urlpatterns
    path("ai-recommendations/", views.ai_recommendations, name="ai_recommendations"),
]