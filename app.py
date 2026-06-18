# app.py
"""Flask-based web Expense Tracker

Provides the same functionality as the CLI version but with a pleasant UI.
"""

import json
import os
from pathlib import Path
from flask import Flask, render_template, request, redirect, url_for, flash

app = Flask(__name__)
app.secret_key = os.urandom(24)  # needed for flash messages

# Path to JSON data file (stored alongside app.py)
DATA_FILE = Path(__file__).with_name('expenses.json')

def load_expenses():
    if DATA_FILE.exists():
        try:
            with open(DATA_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return []
    return []

def save_expenses(data):
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=4)

def calculate_totals(expenses):
    total = sum(item['amount'] for item in expenses)
    by_category = {}
    for item in expenses:
        cat = item['category']
        by_category[cat] = by_category.get(cat, 0) + item['amount']
    return total, by_category

@app.route('/')
def index():
    expenses = load_expenses()
    total, by_category = calculate_totals(expenses)
    return render_template('index.html', total=total, categories=by_category)

@app.route('/expenses')
def list_expenses():
    expenses = load_expenses()
    return render_template('expenses.html', expenses=expenses)

@app.route('/add', methods=['GET', 'POST'])
def add_expense():
    if request.method == 'POST':
        try:
            amount = float(request.form['amount'])
            if amount < 0:
                raise ValueError
        except ValueError:
            flash('❌ Invalid amount. Please enter a positive number.', 'error')
            return redirect(url_for('add_expense'))
        category = request.form['category'].strip().title()
        description = request.form['description'].strip()
        if not category or not description:
            flash('❌ Category and description cannot be empty.', 'error')
            return redirect(url_for('add_expense'))
        expenses = load_expenses()
        expenses.append({
            'amount': amount,
            'category': category,
            'description': description,
        })
        save_expenses(expenses)
        flash('✅ Expense added successfully!', 'success')
        return redirect(url_for('list_expenses'))
    return render_template('add.html')

@app.route('/delete/<int:exp_id>', methods=['POST'])
def delete_expense(exp_id):
    expenses = load_expenses()
    if 0 <= exp_id < len(expenses):
        removed = expenses.pop(exp_id)
        save_expenses(expenses)
        flash(f"🗑️ Deleted: {removed['description']} ({removed['amount']:.2f})", 'success')
    else:
        flash('❌ Invalid expense ID.', 'error')
    return redirect(url_for('list_expenses'))

@app.route('/category/<string:cat>')
def view_category(cat):
    cat = cat.title()
    expenses = [e for e in load_expenses() if e['category'] == cat]
    return render_template('category.html', category=cat, expenses=expenses)

@app.route('/search', methods=['GET', 'POST'])
def search():
    if request.method == 'POST':
        cat = request.form['category'].strip().title()
        return redirect(url_for('view_category', cat=cat))
    return render_template('search.html')

@app.route('/stats')
def stats():
    expenses = load_expenses()
    total, by_category = calculate_totals(expenses)
    return render_template('stats.html', total=total, by_category=by_category)

if __name__ == '__main__':
    # Run in debug mode for development; can be changed for production.
    app.run(debug=True)
