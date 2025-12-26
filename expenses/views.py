from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import Expense
from .forms import ExpenseForm
from django.utils import timezone
from datetime import date, timedelta
import csv
from django.http import HttpResponse
from collections import defaultdict

@login_required
def expense_list(request):
    expenses = Expense.objects.filter(user=request.user).order_by('-date')
    # Aggregate category totals for chart and summary
    category_totals = defaultdict(float)
    for expense in expenses:
        category_totals[expense.category] += float(expense.amount)
    category_labels = list(category_totals.keys())
    category_amounts = list(category_totals.values())
    categories_summary = zip(category_labels, category_amounts)
    return render(request, 'expenses/expense_list.html', {
        'expenses': expenses,
        'category_labels': category_labels,
        'category_amounts': category_amounts,
        'categories_summary': categories_summary,
    })

@login_required
def filter_expenses(request, period):
    today = date.today()
    if period == "today":
        filtered_expenses = Expense.objects.filter(user=request.user, date=today)
    elif period == "week":
        start_week = today - timedelta(days=today.weekday())
        end_week = start_week + timedelta(days=6)
        filtered_expenses = Expense.objects.filter(user=request.user, date__gte=start_week, date__lte=end_week)
    elif period == "month":
        filtered_expenses = Expense.objects.filter(user=request.user, date__year=today.year, date__month=today.month)
    else:
        filtered_expenses = Expense.objects.filter(user=request.user)
    # Aggregate totals for the filtered set
    category_totals = defaultdict(float)
    for expense in filtered_expenses:
        category_totals[expense.category] += float(expense.amount)
    category_labels = list(category_totals.keys())
    category_amounts = list(category_totals.values())
    categories_summary = zip(category_labels, category_amounts)
    return render(request, 'expenses/expense_list.html', {
        'expenses': filtered_expenses,
        'category_labels': category_labels,
        'category_amounts': category_amounts,
        'categories_summary': categories_summary,
    })

@login_required
def add_expense(request):
    if request.method == 'POST':
        form = ExpenseForm(request.POST)
        if form.is_valid():
            expense = form.save(commit=False)
            expense.user = request.user
            expense.save()
            return redirect('expense_list')
    else:
        form = ExpenseForm(initial={'date': timezone.now().date()})
    return render(request, 'expenses/add_expense.html', {'form': form})

@login_required
def edit_expense(request, expense_id):
    expense = Expense.objects.get(id=expense_id, user=request.user)
    if request.method == 'POST':
        form = ExpenseForm(request.POST, instance=expense)
        if form.is_valid():
            form.save()
            return redirect('expense_list')
    else:
        form = ExpenseForm(instance=expense)
    return render(request, 'expenses/edit_expense.html', {'form': form})

@login_required
def delete_expense(request, expense_id):
    expense = Expense.objects.get(id=expense_id, user=request.user)
    if request.method == 'POST':
        expense.delete()
        return redirect('expense_list')
    return render(request, 'expenses/delete_expense.html', {'expense': expense})

@login_required
def download_csv(request):
    expenses = Expense.objects.filter(user=request.user).order_by('-date')
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename=expenses.csv'
    writer = csv.writer(response)
    writer.writerow(['Date', 'Description', 'Amount', 'Category', 'Notes'])
    for expense in expenses:
        writer.writerow([
            expense.date,
            expense.description,
            expense.amount,
            expense.category,
            expense.notes
        ])
    return response
