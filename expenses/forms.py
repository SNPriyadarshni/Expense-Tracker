from django import forms
from .models import Expense

def predict_category(description):
    keyword_map = {
        'uber': 'Travel',
        'taxi': 'Travel',
        'bus': 'Travel',
        'train': 'Travel',
        'flight': 'Travel',
        'pizza': 'Food',
        'burger': 'Food',
        'grocery': 'Groceries',
        'vegetable': 'Groceries',
        'fruit': 'Groceries',
        'book': 'Education',
        'fee': 'Education',
        'movie': 'Entertainment',
        'recharge': 'Utilities',
        'electricity': 'Utilities',
        'rent': 'Bills',
        'medical': 'Health',
        'doctor': 'Health',
        'hospital': 'Health',
    }
    desc = description.lower()
    for keyword, category in keyword_map.items():
        if keyword in desc:
            return category
    return "Other"

class ExpenseForm(forms.ModelForm):
    class Meta:
        model = Expense
        fields = ['description', 'amount', 'category', 'date', 'notes']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'})
        }

    def save(self, commit=True):
        instance = super().save(commit=False)
        if not instance.category or instance.category.strip() == '':
            instance.category = predict_category(instance.description)
        if commit:
            instance.save()
        return instance
