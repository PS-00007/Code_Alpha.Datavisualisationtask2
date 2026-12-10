"""
ADVANCED DATA VISUALIZATION GUI
Beginner-friendly Python project using Tkinter, Pandas, Matplotlib and Seaborn.

Install once:
    pip install pandas numpy matplotlib seaborn

Run:
    python data_visualization_gui.py

CSV format expected:
    Month, Category, Region, Sales, Profit
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# -------------------- WINDOW SETTINGS --------------------

sns.set_theme(style="whitegrid")

root = tk.Tk()
root.title("Business Data Visualization Dashboard")
root.geometry("1400x900")
root.minsize(1100, 750)
root.configure(bg="#f3f5f9")

# -------------------- SAMPLE DATA --------------------

def make_sample_data():
    """Create sample business data so the dashboard works immediately."""
    np.random.seed(42)
    rows = 240

    return pd.DataFrame({
        "Month": np.random.choice(
            ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
             "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], rows
        ),
        "Category": np.random.choice(
            ["Electronics", "Clothing", "Furniture", "Food"], rows
        ),
        "Region": np.random.choice(
            ["North", "South", "East", "West"], rows
        ),
        "Sales": np.random.randint(1000, 15000, rows),
        "Profit": np.random.randint(100, 5000, rows)
    })


df = make_sample_data()

# -------------------- HELPER FUNCTIONS --------------------

def money(value):
    return f"₹{value:,.0f}"


def show_message(title, message):
    messagebox.showinfo(title, message)


def load_csv():
    """Open a CSV file and load it into the dashboard."""
    global df

    file_path = filedialog.askopenfilename(
        title="Select your CSV file",
        filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
    )

    if not file_path:
        return

    try:
        new_data = pd.read_csv(file_path)

        # Check that the CSV has the columns needed by this dashboard.
        required = ["Month", "Category", "Region", "Sales", "Profit"]
        missing = [column for column in required if column not in new_data.columns]

        if missing:
            messagebox.showerror(
                "Missing columns",
                "Your CSV must contain these columns:\n"
                "Month, Category, Region, Sales, Profit\n\n"
                "Missing: " + ", ".join(missing)
            )
            return

        new_data["Sales"] = pd.to_numeric(new_data["Sales"], errors="coerce")
        new_data["Profit"] = pd.to_numeric(new_data["Profit"], errors="coerce")
        new_data = new_data.dropna(subset=required)

        if new_data.empty:
            messagebox.showerror("No usable data", "The CSV has no valid rows.")
            return

        df = new_data
        update_dashboard()
        status_label.config(text=f"Loaded: {file_path.split('/')[-1]}")
    except Exception as error:
        messagebox.showerror("File error", f"Could not open the file.\n\n{error}")


def use_sample_data():
    """Reload the built-in sample dataset."""
    global df
    df = make_sample_data()
    update_dashboard()
    status_label.config(text="Showing sample business data")


def save_chart():
    """Save the current dashboard charts as a PNG image."""
    if not hasattr(root, "current_figure"):
        return

    file_path = filedialog.asksaveasfilename(
        defaultextension=".png",
        filetypes=[("PNG image", "*.png")],
        initialfile="Business_Dashboard.png"
    )

    if file_path:
        root.current_figure.savefig(file_path, dpi=300, bbox_inches="tight")
        show_message("Saved", "Dashboard image saved successfully.")


# -------------------- HEADER --------------------

header = tk.Frame(root, bg="#172554", height=90)
header.pack(fill="x")
header.pack_propagate(False)

title_label = tk.Label(
    header,
    text="BUSINESS ANALYTICS DASHBOARD",
    font=("Arial", 23, "bold"),
    fg="white",
    bg="#172554"
)
title_label.pack(side="left", padx=28, pady=22)

subtitle = tk.Label(
    header,
    text="Turn raw data into clear business insights",
    font=("Arial", 11),
    fg="#cbd5e1",
    bg="#172554"
)
subtitle.pack(side="left", padx=5, pady=30)

# -------------------- TOOLBAR --------------------

toolbar = tk.Frame(root, bg="#f3f5f9")
toolbar.pack(fill="x", padx=22, pady=(15, 8))

button_style = {
    "font": ("Arial", 10, "bold"),
    "relief": "flat",
    "padx": 15,
    "pady": 9,
    "cursor": "hand2"
}

upload_button = tk.Button(
    toolbar, text="Upload CSV", command=load_csv,
    bg="#2563eb", fg="white", **button_style
)
upload_button.pack(side="left", padx=(0, 8))

sample_button = tk.Button(
    toolbar, text="Use Sample Data", command=use_sample_data,
    bg="#475569", fg="white", **button_style
)
sample_button.pack(side="left", padx=8)

save_button = tk.Button(
    toolbar, text="Save Dashboard PNG", command=save_chart,
    bg="#15803d", fg="white", **button_style
)
save_button.pack(side="left", padx=8)

status_label = tk.Label(
    toolbar, text="Showing sample business data",
    bg="#f3f5f9", fg="#475569", font=("Arial", 10)
)
status_label.pack(side="right", padx=8)

# -------------------- KPI CARDS --------------------

kpi_frame = tk.Frame(root, bg="#f3f5f9")
kpi_frame.pack(fill="x", padx=22, pady=8)

def create_kpi(parent, heading, value, color):
    card = tk.Frame(parent, bg="white", highlightthickness=1,
                    highlightbackground="#e2e8f0")
    card.pack(side="left", expand=True, fill="both", padx=6, ipady=12)

    tk.Label(
        card, text=heading, bg="white", fg="#64748b",
        font=("Arial", 10, "bold")
    ).pack(anchor="w", padx=16, pady=(10, 5))

    value_label = tk.Label(
        card, text=value, bg="white", fg=color,
        font=("Arial", 21, "bold")
    )
    value_label.pack(anchor="w", padx=16, pady=(0, 10))
    return value_label


sales_kpi = create_kpi(kpi_frame, "TOTAL SALES", "₹0", "#2563eb")
profit_kpi = create_kpi(kpi_frame, "TOTAL PROFIT", "₹0", "#15803d")
average_kpi = create_kpi(kpi_frame, "AVERAGE SALE", "₹0", "#7c3aed")
orders_kpi = create_kpi(kpi_frame, "TOTAL RECORDS", "0", "#ea580c")

# -------------------- CHART AREA --------------------

chart_container = tk.Frame(root, bg="white", highlightthickness=1,
                           highlightbackground="#e2e8f0")
chart_container.pack(fill="both", expand=True, padx=28, pady=(10, 18))

# -------------------- DASHBOARD UPDATE --------------------

def update_dashboard():
    """Update KPI cards and all six charts using the current data."""

    global df

    # Update KPI numbers.
    sales_kpi.config(text=money(df["Sales"].sum()))
    profit_kpi.config(text=money(df["Profit"].sum()))
    average_kpi.config(text=money(df["Sales"].mean()))
    orders_kpi.config(text=f"{len(df):,}")

    # Remove the old chart before drawing a new one.
    for widget in chart_container.winfo_children():
        widget.destroy()

    # Create a figure with six chart areas.
    fig, axes = plt.subplots(2, 3, figsize=(14, 7.1))
    fig.suptitle(
        "SALES AND PROFIT PERFORMANCE",
        fontsize=17, fontweight="bold", y=0.99
    )
    fig.patch.set_facecolor("white")

    # 1. Monthly sales trend.
    month_order = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                   "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    monthly = df.groupby("Month")["Sales"].sum().reindex(month_order).dropna()

    axes[0, 0].plot(
        monthly.index, monthly.values,
        marker="o", linewidth=2.5
    )
    axes[0, 0].set_title("Monthly Sales Trend", fontweight="bold")
    axes[0, 0].set_xlabel("Month")
    axes[0, 0].set_ylabel("Sales (₹)")
    axes[0, 0].tick_params(axis="x", rotation=35)

    # 2. Category sales comparison.
    category_sales = df.groupby("Category")["Sales"].sum().sort_values()
    axes[0, 1].barh(category_sales.index, category_sales.values)
    axes[0, 1].set_title("Sales by Category", fontweight="bold")
    axes[0, 1].set_xlabel("Sales (₹)")

    # 3. Regional sales share.
    region_sales = df.groupby("Region")["Sales"].sum()
    axes[0, 2].pie(
        region_sales.values,
        labels=region_sales.index,
        autopct="%1.1f%%",
        startangle=90,
        wedgeprops={"edgecolor": "white"}
    )
    axes[0, 2].set_title("Regional Sales Share", fontweight="bold")

    # 4. Sales and profit relationship.
    sns.scatterplot(
        data=df, x="Sales", y="Profit",
        hue="Region", ax=axes[1, 0], s=45
    )
    axes[1, 0].set_title("Sales vs Profit", fontweight="bold")

    # 5. Profit by category.
    category_profit = df.groupby("Category")["Profit"].sum().sort_values()
    axes[1, 1].bar(
        category_profit.index, category_profit.values
    )
    axes[1, 1].set_title("Profit by Category", fontweight="bold")
    axes[1, 1].set_ylabel("Profit (₹)")
    axes[1, 1].tick_params(axis="x", rotation=25)

    # 6. Correlation heatmap.
    numeric_data = df[["Sales", "Profit"]]
    sns.heatmap(
        numeric_data.corr(),
        annot=True,
        cmap="coolwarm",
        vmin=-1, vmax=1,
        ax=axes[1, 2]
    )
    axes[1, 2].set_title("Sales & Profit Correlation", fontweight="bold")

    # Improve spacing between charts.
    fig.tight_layout(rect=[0, 0, 1, 0.96])

    # Put the Matplotlib figure inside the Tkinter window.
    canvas = FigureCanvasTkAgg(fig, master=chart_container)
    canvas.draw()
    canvas.get_tk_widget().pack(fill="both", expand=True)

    root.current_figure = fig


# -------------------- START APPLICATION --------------------

update_dashboard()
root.mainloop()
