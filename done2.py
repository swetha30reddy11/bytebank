import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime
import json, os
import hashlib
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# -------------------- USER MANAGEMENT --------------------
USERS_FILE = "users.json"

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def register_user(username, password):
    users = {}
    if os.path.exists(USERS_FILE):
        with open(USERS_FILE, "r") as f:
            users = json.load(f)
    if username in users:
        return False
    users[username] = hash_password(password)
    with open(USERS_FILE, "w") as f:
        json.dump(users, f, indent=4)
    return True

def validate_login(username, password):
    if not os.path.exists(USERS_FILE):
        return False
    with open(USERS_FILE, "r") as f:
        users = json.load(f)
    return username in users and users[username] == hash_password(password)

# -------------------- EXPENSES --------------------
FILE = "expenses.json"
BUDGET_LIMIT = 5000

def load_expenses():
    if os.path.exists(FILE):
        with open(FILE, "r") as f:
            return json.load(f)
    return []

def save_expenses(expenses):
    with open(FILE, "w") as f:
        json.dump(expenses, f, indent=4)

# -------------------- EXPENSE FUNCTIONS --------------------
def add_expense():
    try:
        amount = float(amount_entry.get())
        category = category_entry.get()
        date = date_entry.get()
        if amount > 0 and category:
            expense = {"amount": amount, "category": category, "date": date}
            expenses.append(expense)
            save_expenses(expenses)
            update_listbox()
            clear_entries()
            check_budget_alert()
        else:
            messagebox.showwarning("Input Error", "Please enter valid data.")
    except ValueError:
        messagebox.showerror("Error", "Amount must be a number.")

def delete_expense():
    selected = listbox.curselection()
    if not selected:
        messagebox.showwarning("Selection Error", "Please select an expense to delete.")
        return
    index = selected[0]
    del expenses[index]
    save_expenses(expenses)
    update_listbox()

def search_expenses():
    keyword = search_entry.get().lower()
    listbox.delete(0, tk.END)
    for e in expenses:
        if keyword in e["category"].lower() or keyword in e["date"]:
            listbox.insert(tk.END, f"{e['date']} - {e['category']} - ₹{e['amount']}")

def show_total():
    total = sum(e["amount"] for e in expenses)
    messagebox.showinfo("Total Expenses", f"Total Spent: ₹{total}")

def clear_entries():
    amount_entry.delete(0, tk.END)
    category_entry.delete(0, tk.END)
    date_entry.delete(0, tk.END)
    date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))

def update_listbox():
    listbox.delete(0, tk.END)
    for e in expenses:
        listbox.insert(tk.END, f"{e['date']} - {e['category']} - ₹{e['amount']}")
    show_insights()

def export_to_csv():
    file_path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files", "*.csv")])
    if not file_path:
        return
    with open(file_path, "w") as f:
        f.write("Date,Category,Amount\n")
        for e in expenses:
            f.write(f"{e['date']},{e['category']},{e['amount']}\n")
    messagebox.showinfo("Export", "Data exported successfully!")

# -------------------- ANALYTICS --------------------
def show_chart():
    if not expenses:
        messagebox.showinfo("No Data", "No expenses to display.")
        return
    category_totals = {}
    for e in expenses:
        category_totals[e["category"]] = category_totals.get(e["category"], 0) + e["amount"]
    categories = list(category_totals.keys())
    amounts = list(category_totals.values())
    fig, ax = plt.subplots(figsize=(5, 4))
    ax.pie(amounts, labels=categories, autopct="%1.1f%%", startangle=90, colors=plt.cm.tab20.colors)
    ax.set_title("Category-wise Expense Distribution", color="#333333", fontsize=12)
    chart_window = tk.Toplevel(root)
    chart_window.title("Expense Chart")
    chart_window.configure(bg="#f0f0f0")
    canvas = FigureCanvasTkAgg(fig, master=chart_window)
    canvas.get_tk_widget().pack()
    canvas.draw()

def show_insights():
    if not expenses:
        insight_label.config(text="No expenses yet.")
        return
    category_totals = {}
    for e in expenses:
        category_totals[e["category"]] = category_totals.get(e["category"], 0) + e["amount"]
    top_category = max(category_totals, key=category_totals.get)
    total_spent = sum(category_totals.values())
    insight_label.config(
        text=f"Top Category: {top_category} (₹{category_totals[top_category]}) | Total: ₹{total_spent}",
        foreground="#004d99"
    )

def check_budget_alert():
    total = sum(e["amount"] for e in expenses)
    if total > BUDGET_LIMIT:
        messagebox.showwarning("⚠️ Budget Alert", f"You exceeded your ₹{BUDGET_LIMIT} budget!")

# -------------------- LOGIN/REGISTER UI --------------------
class AuthWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("ByteBank Login/Register")
        self.geometry("400x300")
        self.configure(bg="#e6f2ff")
        self.create_widgets()

    def create_widgets(self):
        tk.Label(self, text="💰 Welcome to ByteBank", font=("Segoe UI", 16, "bold"), bg="#e6f2ff").pack(pady=15)
        frame = tk.Frame(self, bg="#e6f2ff")
        frame.pack(pady=10)

        tk.Label(frame, text="Username:", bg="#e6f2ff", font=("Segoe UI", 10, "bold")).grid(row=0, column=0, pady=5, sticky='w')
        self.username_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.username_var).grid(row=0, column=1, pady=5)

        tk.Label(frame, text="Password:", bg="#e6f2ff", font=("Segoe UI", 10, "bold")).grid(row=1, column=0, pady=5, sticky='w')
        self.password_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.password_var, show="*").grid(row=1, column=1, pady=5)

        ttk.Button(self, text="Login", command=self.login_user).pack(pady=10)
        ttk.Button(self, text="Register", command=self.register_user).pack()

    def login_user(self):
        u = self.username_var.get().strip()
        p = self.password_var.get().strip()
        if validate_login(u,p):
            messagebox.showinfo("Login", "Login Successful!")
            self.destroy()
            ExpenseApp(u)
        else:
            messagebox.showerror("Error", "Invalid credentials!")

    def register_user(self):
        u = self.username_var.get().strip()
        p = self.password_var.get().strip()
        if not u or not p:
            messagebox.showwarning("Input", "Enter both username and password!")
            return
        if register_user(u,p):
            messagebox.showinfo("Success","User registered! You can login now.")
        else:
            messagebox.showerror("Error","Username already exists!")

# -------------------- MAIN APP --------------------
class ExpenseApp:
    def __init__(self, username):
        global root, amount_entry, category_entry, date_entry, listbox, search_entry, insight_label, expenses
        root = tk.Tk()
        root.title(f"💰 ByteBank - {username}'s Dashboard")
        root.configure(bg="#e6f2ff")
        root.state('zoomed')

        # Frames
        top_frame = tk.Frame(root, bg="#cce0ff", pady=10)
        top_frame.pack(fill="x", padx=10, pady=5)
        list_frame = tk.LabelFrame(root, text="Expenses List", bg="#f2f9ff", fg="#004d99",
                                   font=("Segoe UI", 10, "bold"), padx=10, pady=10)
        list_frame.pack(fill="both", expand=True, padx=10, pady=5)
        bottom_frame = tk.Frame(root, bg="#cce0ff", pady=10)
        bottom_frame.pack(fill="x", padx=10, pady=5)

        # Input Fields
        tk.Label(top_frame, text="Amount:", bg="#cce0ff", fg="#003366", font=("Segoe UI", 10, "bold")).grid(row=0, column=0, padx=5, pady=5)
        amount_entry = ttk.Entry(top_frame)
        amount_entry.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(top_frame, text="Category:", bg="#cce0ff", fg="#003366", font=("Segoe UI", 10, "bold")).grid(row=0, column=2, padx=5, pady=5)
        category_entry = ttk.Entry(top_frame)
        category_entry.grid(row=0, column=3, padx=5, pady=5)

        tk.Label(top_frame, text="Date (YYYY-MM-DD):", bg="#cce0ff", fg="#003366", font=("Segoe UI", 10, "bold")).grid(row=0, column=4, padx=5, pady=5)
        date_entry = ttk.Entry(top_frame)
        date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        date_entry.grid(row=0, column=5, padx=5, pady=5)

        # Buttons
        button_style = {"font": ("Segoe UI", 10, "bold"), "bg": "#3399ff", "fg": "white",
                        "activebackground": "#2673cc", "activeforeground": "white", "bd":0, "relief":"raised"}

        tk.Button(top_frame, text="➕ Add", command=add_expense, **button_style).grid(row=1, column=0, padx=5, pady=5)
        tk.Button(top_frame, text="🗑 Delete", command=delete_expense, **button_style).grid(row=1, column=1, padx=5, pady=5)
        tk.Button(top_frame, text="📈 Show Chart", command=show_chart, **button_style).grid(row=1, column=2, padx=5, pady=5)
        tk.Button(top_frame, text="💾 Export CSV", command=export_to_csv, **button_style).grid(row=1, column=3, padx=5, pady=5)
        tk.Button(top_frame, text="💰 Total", command=show_total, **button_style).grid(row=1, column=4, padx=5, pady=5)

        # Listbox + Scrollbar
        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side="right", fill="y")
        listbox = tk.Listbox(list_frame, height=15, yscrollcommand=scrollbar.set, font=("Segoe UI", 10),
                             bg="#e6f7ff", fg="#003366", selectbackground="#3399ff", selectforeground="white")
        listbox.pack(fill="both", expand=True)
        scrollbar.config(command=listbox.yview)

        # Search Section
        tk.Label(bottom_frame, text="🔍 Search:", bg="#cce0ff", fg="#003366", font=("Segoe UI", 10, "bold")).pack(side="left", padx=5)
        search_entry = ttk.Entry(bottom_frame)
        search_entry.pack(side="left", padx=5)
        tk.Button(bottom_frame, text="Search", command=search_expenses, **button_style).pack(side="left", padx=5)
        tk.Button(bottom_frame, text="Show All", command=update_listbox, **button_style).pack(side="left", padx=5)

        # Insights Label
        insight_label = tk.Label(root, text="No expenses yet.", font=("Segoe UI", 11, "italic"), bg="#e6f2ff", fg="#004d99")
        insight_label.pack(pady=10)

        # Initialization
        expenses = load_expenses()
        update_listbox()
        root.mainloop()

# -------------------- RUN --------------------
if __name__=="__main__":
    auth = AuthWindow()
    auth.mainloop()
