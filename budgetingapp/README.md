# Personal Budget Management System

#### Video Demo: https://www.youtube.com/watch?v=aqvx0cAIXIA

#### Description:

The Personal Budget Management System is a web-based financial management application built with Django, HTML, CSS, JavaScript, and SQLite. The purpose of this project is to help users manage their personal finances in one organized place. Users can register, log in, add income and expense transactions, create budgets, track savings goals, view financial reports, receive notifications, export their data, and get AI-style financial insights based on their spending behavior.

The main idea behind the project is to turn daily financial activity into useful information. Instead of only storing transactions, the system summarizes the user’s balance, calculates monthly income and expenses, tracks budget progress, visualizes reports using charts, and generates recommendations. This makes the application more than a basic CRUD project because it includes analysis, dynamic feedback, and user-centered financial guidance.

The project was implemented using Django’s MVT architecture. The models define the database structure, the views handle backend logic and requests, and the templates display the user interface. SQLite was used as the database because it is lightweight, simple to configure, and suitable for the scope of this project. Django was chosen because it provides built-in authentication, routing, ORM support, CSRF protection, and a clean structure for building web applications.

The `manage.py` file is the main Django command-line file used to run the server, apply migrations, and manage the project. The main application folder contains the core files for the budgeting system. The `models.py` file defines the main database entities used in the project, including users, transactions, categories, budgets, goals, notifications, and user preferences. These models represent the data layer of the application and are responsible for storing financial records and relationships between objects.

The `views.py` file contains most of the backend logic. It handles user requests, retrieves data from the database, performs calculations, validates input, creates notifications, and sends data to the templates. For example, the dashboard view calculates total balance, monthly income, monthly expenses, active budgets, active goals, and recent transactions. Other views handle adding, editing, and deleting transactions, budgets, goals, and categories.

The `urls.py` file maps browser URLs to their matching view functions. For example, `/transactions/` opens the transactions page, `/budgets/` opens the budgets page, `/reports/` opens the reports page, and `/ai-recommendations/` opens the AI Insights page. This file is important because it connects the user interface actions to the backend logic.

The `templates` folder contains the HTML files that make up the frontend of the application. `login.html` and `register.html` handle authentication screens. `dashboard.html` displays the main financial overview. `transactions.html` allows users to manage income and expense records. `budgets.html` manages spending limits. `goals.html` tracks savings goals. `reports.html` displays charts and analytics. `notifications.html` displays user alerts. `categories.html` manages income and expense categories. `profile.html` allows users to update account information and preferences. `export.html` allows users to download their financial data. The edit templates such as `edit_budget.html`, `edit_transaction.html`, and `edit_category.html` provide separate pages for updating existing records.

The `static` folder contains CSS and JavaScript files. The CSS files define the visual identity of the project, including the green finance-based color theme, card layouts, sidebar navigation, buttons, tables, and dark mode styling. JavaScript is used for interactive behavior such as modals, filtering, dark mode toggling, and chart rendering.

The reports feature uses Chart.js to display financial data visually. The reports page includes a pie chart for expenses by category, a bar chart for income versus expenses, and a line chart for spending trends over time. A Django API endpoint returns report data as JSON, and JavaScript fetches this data to render the charts dynamically. This design separates backend data processing from frontend visualization.

The AI Insights feature was implemented as a rule-based recommendation system. It analyzes the user’s transactions, budgets, expenses, and goals, then generates personalized recommendations. For example, it can warn the user if expenses are too high, suggest reviewing a budget, or encourage progress toward savings goals. I chose a rule-based approach instead of machine learning because it is reliable, understandable, and appropriate for the project scope.

The notification system alerts users about important financial events, especially budget-related warnings. Notifications can be marked as read or deleted. The notification badge only appears when there are unread notifications, which improves the interface and avoids unnecessary visual clutter.

The export system allows users to download their data as CSV or JSON files. Transactions, budgets, goals, and complete data backups can be exported. This feature improves usability because users can keep copies of their financial records or open them in spreadsheet tools.

One design choice I considered was whether to keep all logic inside views or separate some logic into services. I chose to move recommendation logic into a service-style structure because it makes the code easier to maintain and closer to layered architecture. Another design choice was whether AI Insights should appear inside the dashboard or have its own page. I chose a separate AI Insights page because it keeps the dashboard clean and makes the feature easier to expand later.

The project also includes dark mode and user preferences. Dark mode was implemented using CSS variables and JavaScript. This makes the design easier to maintain because colors can be changed globally. User preferences such as theme, language, and currency improve personalization.

Overall, this project demonstrates full-stack web development using Django, frontend design, database modeling, dynamic reports, API usage, authentication, data export, notifications, and modular software design. It helped me better understand how backend logic, frontend interfaces, databases, and user experience work together in a real web application.