import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import sqlite3
from datetime import datetime, timedelta
import json

# ============================
# DATABASE SETUP (File-based)
# ============================
db_path = "mediguide_enhanced.db"
conn = sqlite3.connect(db_path, check_same_thread=False)
c = conn.cursor()

# Create tables
c.execute("""CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)""")

c.execute("""CREATE TABLE IF NOT EXISTS profiles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER UNIQUE NOT NULL,
    height REAL,
    weight REAL,
    blood_type TEXT,
    emergency_contact TEXT,
    age INTEGER,
    FOREIGN KEY(user_id) REFERENCES users(id)
)""")

c.execute("""CREATE TABLE IF NOT EXISTS health_metrics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    date TEXT NOT NULL,
    steps INTEGER DEFAULT 0,
    heart_rate INTEGER,
    blood_pressure TEXT,
    water_intake REAL DEFAULT 0,
    sleep_hours REAL,
    calories INTEGER,
    FOREIGN KEY(user_id) REFERENCES users(id)
)""")

c.execute("""CREATE TABLE IF NOT EXISTS medicines (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    dosage TEXT,
    frequency TEXT,
    time TEXT,
    notes TEXT,
    start_date TEXT,
    FOREIGN KEY(user_id) REFERENCES users(id)
)""")

c.execute("""CREATE TABLE IF NOT EXISTS firstaid_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    item TEXT NOT NULL,
    quantity INTEGER DEFAULT 0,
    expiry_date TEXT,
    category TEXT,
    notes TEXT,
    FOREIGN KEY(user_id) REFERENCES users(id)
)""")

c.execute("""CREATE TABLE IF NOT EXISTS medicine_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    medicine_id INTEGER NOT NULL,
    date TEXT NOT NULL,
    time TEXT NOT NULL,
    taken BOOLEAN DEFAULT 1,
    notes TEXT,
    FOREIGN KEY(medicine_id) REFERENCES medicines(id)
)""")

conn.commit()

# ============================
# DESIGN SYSTEM - Modern Color Palette
# ============================
COLORS = {
    "primary": "#FF6B6B",        # Vibrant red
    "secondary": "#4ECDC4",      # Teal
    "accent": "#FFE66D",         # Golden
    "success": "#95E1D3",        # Mint
    "danger": "#F38181",         # Coral
    "warning": "#FFEAA7",        # Light orange
    "bg_primary": "#F7F9FC",     # Light blue-gray
    "bg_secondary": "#FFFFFF",   # White
    "text_primary": "#2D3436",   # Dark gray
    "text_secondary": "#636E72", # Medium gray
    "border": "#DFE6E9",         # Light gray
}

FONTS = {
    "title": ("Segoe UI", 24, "bold"),
    "heading": ("Segoe UI", 16, "bold"),
    "subheading": ("Segoe UI", 12, "bold"),
    "body": ("Segoe UI", 11),
    "small": ("Segoe UI", 10),
    "xsmall": ("Segoe UI", 9),
}

# ============================
# GLOBAL STATE
# ============================
current_user_id = None
current_page = None
app_root = None

# ============================
# UTILITY FUNCTIONS
# ============================
def create_rounded_button(parent, text, command, bg=COLORS["primary"], fg="white", width=None, height=2):
    """Create a modern button with styling"""
    btn = tk.Button(
        parent, text=text, command=command,
        bg=bg, fg=fg, font=FONTS["body"],
        bd=0, padx=20, pady=10, cursor="hand2",
        activebackground=bg, activeforeground=fg,
        relief="flat"
    )
    if width:
        btn.pack(fill="x", expand=True, padx=4, pady=4)
    else:
        btn.pack(fill="x", pady=6)
    return btn

def create_card(parent, title="", bg=COLORS["bg_secondary"]):
    """Create a card frame with title and a slight border effect"""
    # Use a master frame to simulate a card with padding/margin
    card_container = tk.Frame(parent, bg=COLORS["bg_primary"])
    card_container.pack(fill="x", padx=12, pady=8)

    # Inner frame is the actual "card"
    card = tk.Frame(card_container, bg=bg, relief="flat", bd=1, highlightbackground=COLORS["border"], highlightcolor=COLORS["border"], highlightthickness=1)
    card.pack(fill="x", expand=True)
    
    if title:
        title_label = tk.Label(
            card, text=title, bg=bg, fg=COLORS["text_primary"],
            font=FONTS["subheading"], anchor="w"
        )
        # Use a border bottom for the title
        title_label.pack(fill="x", padx=16, pady=(12, 8))
    
    return card

def create_input_field(parent, label, default=""):
    """Create labeled input field"""
    tk.Label(parent, text=label, bg=COLORS["bg_secondary"], 
             fg=COLORS["text_primary"], font=FONTS["small"]).pack(anchor="w", padx=16, pady=(6, 2))
    
    entry = tk.Entry(parent, font=FONTS["body"], bd=1, relief="solid",
                     bg="white", fg=COLORS["text_primary"],
                     insertbackground=COLORS["primary"], highlightbackground=COLORS["border"], highlightcolor=COLORS["primary"], highlightthickness=1)
    entry.pack(fill="x", padx=16, pady=(0, 10), ipady=4) # Adjusted ipady for sleeker look
    entry.insert(0, default)
    return entry

def calculate_bmi(height_cm, weight_kg):
    """Calculate BMI and category"""
    try:
        height_cm = float(height_cm)
        weight_kg = float(weight_kg)
    except:
        return None, None

    if height_cm <= 0 or weight_kg <= 0:
        return None, None
    height_m = height_cm / 100
    bmi = weight_kg / (height_m ** 2)
    
    if bmi < 18.5:
        category = "Underweight"
        color = "#3498DB"
    elif bmi < 25:
        category = "Normal"
        color = COLORS["success"]
    elif bmi < 30:
        category = "Overweight"
        color = COLORS["warning"]
    else:
        category = "Obese"
        color = COLORS["danger"]
    
    return bmi, category

def show_page(page_frame):
    """Switch to a different page"""
    global current_page
    if current_page:
        current_page.pack_forget()
    current_page = page_frame
    current_page.pack(fill="both", expand=True)

# ============================
# LOGIN PAGE
# ============================
def create_login_page():
    """Create login/signup page"""
    frame = tk.Frame(app_root, bg=COLORS["primary"])
    frame.pack(fill="both", expand=True)
    
    # Left side - branding
    left_frame = tk.Frame(frame, bg=COLORS["primary"])
    left_frame.pack(side="left", fill="both", expand=True, padx=40)
    
    tk.Label(left_frame, text="⚕️", font=("Segoe UI", 80), 
             bg=COLORS["primary"], fg="white").pack(pady=20)
    tk.Label(left_frame, text="MediGuide", font=("Segoe UI", 40, "bold"),
             bg=COLORS["primary"], fg="white").pack()
    tk.Label(left_frame, text="Your Personal Health Companion",
             font=FONTS["body"], bg=COLORS["primary"], 
             fg="white", wraplength=300).pack(pady=10)
    
    # Right side - login form
    right_frame = tk.Frame(frame, bg=COLORS["bg_primary"])
    right_frame.pack(side="right", fill="both", expand=True)
    
    form_container = tk.Frame(right_frame, bg=COLORS["bg_secondary"])
    form_container.place(relx=0.5, rely=0.5, anchor="center", width=380, height=450)
    
    tk.Label(form_container, text="Welcome Back",
             font=FONTS["heading"], bg=COLORS["bg_secondary"],
             fg=COLORS["text_primary"]).pack(pady=(20, 8))
    
    tk.Label(form_container, text="Sign in to your account",
             font=FONTS["small"], bg=COLORS["bg_secondary"],
             fg=COLORS["text_secondary"]).pack(pady=(0, 20))
    
    username_entry = create_input_field(form_container, "Username")
    password_entry = create_input_field(form_container, "Password")
    password_entry.config(show="●")
    
    def login_action():
        global current_user_id
        u = username_entry.get().strip()
        p = password_entry.get().strip()
        
        if not u or not p:
            messagebox.showerror("Error", "Please enter username and password")
            return
        
        c.execute("SELECT id FROM users WHERE username=? AND password=?", (u, p))
        result = c.fetchone()
        
        if result:
            current_user_id = result[0]
            # ensure profile row exists
            c.execute("SELECT id FROM profiles WHERE user_id=?", (current_user_id,))
            if not c.fetchone():
                c.execute("INSERT INTO profiles (user_id) VALUES (?)", (current_user_id,))
                conn.commit()
            show_dashboard()
        else:
            messagebox.showerror("Login Failed", "Invalid credentials")
            password_entry.delete(0, tk.END)
    
    def signup_action():
        u = username_entry.get().strip()
        p = password_entry.get().strip()
        
        if not u or not p:
            messagebox.showerror("Error", "Please enter username and password")
            return
        
        if len(p) < 4:
            messagebox.showerror("Error", "Password must be at least 4 characters")
            return
        
        try:
            c.execute("INSERT INTO users (username, password) VALUES (?, ?)", (u, p))
            conn.commit()
            # Create profile stub
            new_id = c.lastrowid
            c.execute("INSERT OR IGNORE INTO profiles (user_id) VALUES (?)", (new_id,))
            conn.commit()
            messagebox.showinfo("Success", "Account created! You can now log in.")
            username_entry.delete(0, tk.END)
            password_entry.delete(0, tk.END)
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "Username already exists")
    
    password_entry.bind("<Return>", lambda e: login_action())
    
    button_frame = tk.Frame(form_container, bg=COLORS["bg_secondary"])
    button_frame.pack(fill="x", padx=16, pady=20)
    
    tk.Button(button_frame, text="Login", command=login_action,
              bg=COLORS["primary"], fg="white", font=FONTS["body"],
              bd=0, padx=20, pady=10, cursor="hand2", relief="flat", activebackground=COLORS["primary"], activeforeground="white").pack(fill="x", pady=(0, 10))
    
    tk.Button(button_frame, text="Create Account", command=signup_action,
              bg=COLORS["secondary"], fg="white", font=FONTS["body"],
              bd=0, padx=20, pady=10, cursor="hand2", relief="flat", activebackground=COLORS["secondary"], activeforeground="white").pack(fill="x")
    
    return frame

# ============================
# WEB-STYLE DASHBOARD (REPLACED)
# ============================
def show_dashboard():
    """Web-style Dashboard Layout"""
    global current_page, app_root, current_user_id
    
    # clear previous page if exists
    if current_page:
        current_page.pack_forget()

    # MAIN CONTAINER
    dashboard = tk.Frame(app_root, bg=COLORS["bg_primary"])
    dashboard.pack(fill="both", expand=True)
    # Configure grid for dashboard: row 0 is topbar, row 1 is content, col 0 is sidebar, col 1 is main content
    dashboard.rowconfigure(1, weight=1)
    dashboard.columnconfigure(1, weight=1)

    # ============================
    # TOP NAVBAR (WEB-LIKE)
    # ============================
    topbar = tk.Frame(dashboard, bg=COLORS["bg_secondary"], height=60)
    topbar.grid(row=0, column=0, columnspan=2, sticky="nsew")
    topbar.grid_propagate(False) # Prevents frame from shrinking to contents

    tk.Label(
        topbar, text="⚕️ MediGuide Dashboard", fg=COLORS["primary"],
        bg=COLORS["bg_secondary"], font=("Segoe UI", 18, "bold")
    ).pack(side="left", padx=20, pady=10)

    tk.Button(
        topbar, text="Logout", command=logout,
        bg=COLORS["danger"], fg="white", font=FONTS["small"],
        bd=0, padx=14, pady=6, cursor="hand2", relief="flat", activebackground=COLORS["danger"], activeforeground="white"
    ).pack(side="right", padx=20, pady=10) # Aligned with title vertically

    # ============================
    # SIDEBAR (WEB-LIKE)
    # ============================
    sidebar = tk.Frame(dashboard, width=220, bg=COLORS["secondary"])
    sidebar.grid(row=1, column=0, sticky="nsew")
    sidebar.grid_propagate(False)

    tk.Label(
        sidebar, text="MENU", fg="white", bg=COLORS["secondary"],
        font=("Segoe UI", 14, "bold")
    ).pack(anchor="w", padx=20, pady=(20, 10))

    # Page buttons
    nav_items = [
        ("🏠  Home", "home"),
        ("👤  Profile", "profile"),
        ("💊  Medicine", "medicine"),
        ("🛠️  Health Tools", "tools"),
        ("🩹  First Aid", "firstaid")
    ]

    # Create content area
    content = tk.Frame(dashboard, bg=COLORS["bg_primary"])
    content.grid(row=1, column=1, sticky="nsew")
    content.grid_rowconfigure(0, weight=1)
    content.grid_columnconfigure(0, weight=1)

    # Build all pages - pages are created once and then switched
    pages = {
        "home": create_home_page(content),
        "profile": create_profile_page(content),
        "medicine": create_medicine_page(content),
        "tools": create_tools_page(content),
        "firstaid": create_firstaid_page(content),
    }

    # Button click → switch page
    def switch_page(name):
        for page in pages.values():
            page.grid_forget()
        pages[name].grid(row=0, column=0, sticky="nsew")
        
        # Specific refresh logic for dynamic content pages
        if name == "home":
            # Re-fetch data and refresh home page elements
            refresh_home_metrics(pages[name])
        elif name == "medicine":
            pages[name].refresh_medicines()
        elif name == "firstaid":
            pages[name].refresh_items()

    # Add nav buttons to sidebar
    for label, key in nav_items:
        tk.Button(
            sidebar, text=label, command=lambda p=key: switch_page(p),
            bg=COLORS["secondary"], fg="white",
            font=("Segoe UI", 12),
            relief="flat", bd=0, anchor="w", cursor="hand2",
            padx=20, pady=12, 
            activebackground="#3AA39F", # Slightly darker teal
            activeforeground="white"
        ).pack(fill="x")

    # Default page
    switch_page("home")

    current_page = dashboard

# ============================
# PAGE: HOME
# ============================
def create_home_page(parent):
    """Home page with health overview"""
    frame = tk.Frame(parent, bg=COLORS["bg_primary"])

    # Scrollable container setup
    canvas = tk.Canvas(frame, bg=COLORS["bg_primary"], highlightthickness=0)
    scrollbar = ttk.Scrollbar(frame, orient="vertical", command=canvas.yview)
    scrollable = tk.Frame(canvas, bg=COLORS["bg_primary"])

    scrollable.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all"), width=canvas.winfo_width()))
    canvas.create_window((0, 0), window=scrollable, anchor="nw", width=1) # Width=1 ensures it fills canvas width initially

    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")
    
    # Need a way to update the scrollable frame width when canvas resizes
    def on_canvas_resize(event):
        canvas.itemconfig(canvas.find_all()[-1], width=event.width)
    canvas.bind('<Configure>', on_canvas_resize)

    # Title
    tk.Label(scrollable, text="Today's Health Overview",
             font=FONTS["heading"], bg=COLORS["bg_primary"],
             fg=COLORS["text_primary"]).pack(anchor="w", padx=12, pady=(12, 8))

    # Today's date
    today = datetime.now().strftime("%A, %B %d, %Y")
    tk.Label(scrollable, text=today, font=FONTS["small"],
             bg=COLORS["bg_primary"], fg=COLORS["text_secondary"]).pack(anchor="w", padx=12, pady=(0, 12))

    # Metrics display cards
    metrics_frame = tk.Frame(scrollable, bg=COLORS["bg_primary"])
    metrics_frame.pack(fill="x", padx=12, pady=8)
    metrics_frame.columnconfigure(0, weight=1)
    metrics_frame.columnconfigure(1, weight=1)
    metrics_frame.columnconfigure(2, weight=1)
    metrics_frame.columnconfigure(3, weight=1)
    
    # Store labels to update later
    metric_labels = {}
    
    metric_configs = [
        (" Steps", "steps_label", COLORS["accent"], " steps"),
        (" Heart Rate", "hr_label", COLORS["danger"], " bpm"),
        (" Water", "water_label", COLORS["secondary"], " L"),
        (" Sleep", "sleep_label", COLORS["primary"], " hrs"),
    ]
    
    # Create the structure for metric cards
    for i, (label_text, key, color, suffix) in enumerate(metric_configs):
        card_item = tk.Frame(metrics_frame, bg=COLORS["bg_secondary"], relief="flat", bd=1, highlightbackground=COLORS["border"], highlightcolor=COLORS["border"], highlightthickness=1)
        card_item.grid(row=0, column=i, sticky="nsew", padx=8, pady=4)
        
        # Inner frame for colored background
        inner_frame = tk.Frame(card_item, bg=color)
        inner_frame.pack(fill="x")
        
        tk.Label(inner_frame, text=label_text, font=FONTS["body"], bg=color, fg="white", anchor="w").pack(fill="x", padx=12, pady=(8, 2))
        
        value_label = tk.Label(inner_frame, text="-", font=("Segoe UI", 20, "bold"), bg=color, fg="white", anchor="w")
        value_label.pack(fill="x", padx=12, pady=(0, 8))
        metric_labels[key] = (value_label, suffix)

    # Function to refresh metrics display
    def refresh_home_metrics(home_frame=frame):
        # Fetch current day's metrics
        c.execute("SELECT steps, heart_rate, blood_pressure, water_intake, sleep_hours FROM health_metrics WHERE user_id=? AND date=?",
                  (current_user_id, datetime.now().strftime("%Y-%m-%d")))
        metrics = c.fetchone()
        
        # Update metric labels
        data = {
            "steps_label": metrics[0] if metrics and metrics[0] else 0,
            "hr_label": metrics[1] if metrics and metrics[1] else '-',
            "water_label": metrics[3] if metrics and metrics[3] else 0,
            "sleep_label": metrics[4] if metrics and metrics[4] else 0,
        }
        
        for key, (label_widget, suffix) in metric_labels.items():
            value = data.get(key, '-')
            label_widget.config(text=f"{value}{suffix}")

    # Call refresh initially
    refresh_home_metrics()

    # Update metrics section
    card = create_card(scrollable, " Update Today's Metrics")

    metrics_inputs = {}
    # Use tuple for order and default value
    metric_fields = [
        ("Steps", 0), ("Heart Rate (bpm)", 0), ("Blood Pressure", ""), 
        ("Water Intake (L)", 0.0), ("Sleep Hours", 0.0), ("Calories", 0)
    ]
    
    # Populate inputs with current data if available
    today_str = datetime.now().strftime("%Y-%m-%d")
    c.execute("SELECT steps, heart_rate, blood_pressure, water_intake, sleep_hours, calories FROM health_metrics WHERE user_id=? AND date=?",
              (current_user_id, today_str))
    current_metrics = c.fetchone()

    for i, (label, default) in enumerate(metric_fields):
        current_value = ""
        if current_metrics and current_metrics[i] is not None:
             # Handle floats/ints/strings based on the column order
            if isinstance(default, (int, float)):
                current_value = str(current_metrics[i])
            else:
                current_value = current_metrics[i]
                
        metrics_inputs[label] = create_input_field(card, label, current_value)


    def save_metrics():
        today_str = datetime.now().strftime("%Y-%m-%d")
        c.execute("SELECT id FROM health_metrics WHERE user_id=? AND date=?", (current_user_id, today_str))
        exists = c.fetchone()

        try:
            steps = int(metrics_inputs["Steps"].get() or 0)
            hr = int(metrics_inputs["Heart Rate (bpm)"].get() or 0)
            bp = metrics_inputs["Blood Pressure"].get()
            water = float(metrics_inputs["Water Intake (L)"].get() or 0)
            sleep = float(metrics_inputs["Sleep Hours"].get() or 0)
            cal = int(metrics_inputs["Calories"].get() or 0)

            values = (steps, hr, bp, water, sleep, cal, current_user_id, today_str)
        except ValueError:
            messagebox.showerror("Error", "Please enter valid numbers where required")
            return

        if exists:
            c.execute("""UPDATE health_metrics SET steps=?, heart_rate=?, blood_pressure=?, 
                        water_intake=?, sleep_hours=?, calories=? WHERE user_id=? AND date=?""", values)
        else:
            c.execute("""INSERT INTO health_metrics (steps, heart_rate, blood_pressure, 
                        water_intake, sleep_hours, calories, user_id, date) VALUES (?, ?, ?, ?, ?, ?, ?, ?)""", values)
        conn.commit()
        
        # Refresh the display after saving
        refresh_home_metrics(frame)
        messagebox.showinfo("Success", "Metrics saved and updated!")
        
        # Refresh inputs with saved data
        c.execute("SELECT steps, heart_rate, blood_pressure, water_intake, sleep_hours, calories FROM health_metrics WHERE user_id=? AND date=?",
              (current_user_id, today_str))
        updated_metrics = c.fetchone()
        
        for i, (label, default) in enumerate(metric_fields):
            metrics_inputs[label].delete(0, tk.END)
            metrics_inputs[label].insert(0, str(updated_metrics[i]) if updated_metrics and updated_metrics[i] is not None else str(default))
            


    tk.Button(card, text="Save Metrics", command=save_metrics,
              bg=COLORS["primary"], fg="white", font=FONTS["body"],
              bd=0, padx=20, pady=10, cursor="hand2", relief="flat", activebackground=COLORS["primary"], activeforeground="white").pack(fill="x", padx=16, pady=(0, 12))

    # Attach refresh function for external calls
    frame.refresh_home_metrics = refresh_home_metrics
    
    return frame

# ============================
# PAGE: PROFILE
# ============================
def create_profile_page(parent):
    """Profile management page"""
    frame = tk.Frame(parent, bg=COLORS["bg_primary"])

    canvas = tk.Canvas(frame, bg=COLORS["bg_primary"], highlightthickness=0)
    scrollbar = ttk.Scrollbar(frame, orient="vertical", command=canvas.yview)
    scrollable = tk.Frame(canvas, bg=COLORS["bg_primary"])

    scrollable.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all"), width=canvas.winfo_width()))
    canvas.create_window((0, 0), window=scrollable, anchor="nw", width=1)
    canvas.configure(yscrollcommand=scrollbar.set)

    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")
    
    def on_canvas_resize(event):
        canvas.itemconfig(canvas.find_all()[-1], width=event.width)
    canvas.bind('<Configure>', on_canvas_resize)

    tk.Label(scrollable, text="Personal Profile",
             font=FONTS["heading"], bg=COLORS["bg_primary"],
             fg=COLORS["text_primary"]).pack(anchor="w", padx=12, pady=(12, 8))

    card = create_card(scrollable, " Personal Information")
    
    # Load existing profile data
    def load_profile_data():
        c.execute("SELECT height, weight, blood_type, emergency_contact, age FROM profiles WHERE user_id=?", (current_user_id,))
        return c.fetchone() or (None, None, "", "", None)

    profile_data = load_profile_data()

    inputs = {}
    bmi_label = None # Declare outside to be used in refresh

    def refresh_profile_ui():
        nonlocal bmi_label
        # Load fresh data
        profile_data = load_profile_data()

        # Update inputs
        fields = ["Age", "Height", "Weight", "Blood Type", "Emergency"]
        values = [str(profile_data[4] or ""), str(profile_data[0] or ""), str(profile_data[1] or ""), profile_data[2] or "", profile_data[3] or ""]

        for i, field in enumerate(fields):
            if field in inputs:
                inputs[field].delete(0, tk.END)
                inputs[field].insert(0, values[i])
            else:
                 # Create inputs if not already created
                key = field if field != "Emergency" else "Emergency"
                label = field + (" (years)" if field == "Age" else " (cm)" if field == "Height" else " (kg)" if field == "Weight" else " Contact")
                inputs[key] = create_input_field(card, label, values[i])

        # Update BMI Display
        if bmi_label:
            bmi_label.destroy()
            bmi_label = None

        try:
            height = float(profile_data[0]) if profile_data[0] else None
            weight = float(profile_data[1]) if profile_data[1] else None
            
            if height and weight:
                bmi, category = calculate_bmi(height, weight)
                if bmi:
                    bmi_label = tk.Label(card, text=f"BMI: {bmi:.1f} - {category}",
                                         font=FONTS["body"], bg=COLORS["bg_secondary"],
                                         fg=COLORS["text_primary"])
                    bmi_label.pack(anchor="w", padx=16, pady=8)
        except:
            pass # Ignore if calculation fails due to bad data
            
    # Initial creation of inputs (relies on refresh_profile_ui)
    refresh_profile_ui()


    def save_profile():
        try:
            age_str = inputs["Age"].get().strip()
            height_str = inputs["Height"].get().strip()
            weight_str = inputs["Weight"].get().strip()
            
            age = int(age_str) if age_str else None
            height = float(height_str) if height_str else None
            weight = float(weight_str) if weight_str else None
            blood = inputs["Blood Type"].get().strip()
            emergency = inputs["Emergency"].get().strip()

            c.execute("""UPDATE profiles SET age=?, height=?, weight=?, blood_type=?, emergency_contact=? 
                        WHERE user_id=?""",
                     (age, height, weight, blood, emergency, current_user_id))
            conn.commit()
            
            # Refresh UI to show new BMI
            refresh_profile_ui()
            messagebox.showinfo("Success", "Profile updated successfully!")
        except ValueError:
            messagebox.showerror("Error", "Please enter valid numbers for Age, Height, and Weight")

    tk.Button(card, text="Save Profile", command=save_profile,
              bg=COLORS["primary"], fg="white", font=FONTS["body"],
              bd=0, padx=20, pady=10, cursor="hand2", relief="flat", activebackground=COLORS["primary"], activeforeground="white").pack(fill="x", padx=16, pady=(0, 12))

    frame.refresh_profile_ui = refresh_profile_ui
    
    return frame

# ============================
# PAGE: MEDICINE TRACKER
# ============================
def create_medicine_page(parent):
    """Medicine tracking page"""
    frame = tk.Frame(parent, bg=COLORS["bg_primary"])

    canvas = tk.Canvas(frame, bg=COLORS["bg_primary"], highlightthickness=0)
    scrollbar = ttk.Scrollbar(frame, orient="vertical", command=canvas.yview)
    scrollable = tk.Frame(canvas, bg=COLORS["bg_primary"])

    scrollable.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all"), width=canvas.winfo_width()))
    canvas.create_window((0, 0), window=scrollable, anchor="nw", width=1)
    canvas.configure(yscrollcommand=scrollbar.set)

    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")
    
    def on_canvas_resize(event):
        canvas.itemconfig(canvas.find_all()[-1], width=event.width)
    canvas.bind('<Configure>', on_canvas_resize)


    tk.Label(scrollable, text=" Medicine Tracker",
             font=FONTS["heading"], bg=COLORS["bg_primary"],
             fg=COLORS["text_primary"]).pack(anchor="w", padx=12, pady=(12, 8))

    # Add medicine section
    add_card = create_card(scrollable, " Add New Medicine")

    add_inputs = {
        "Name": create_input_field(add_card, "Medicine Name"),
        "Dosage": create_input_field(add_card, "Dosage (e.g., 500mg)"),
        "Frequency": create_input_field(add_card, "Frequency (e.g., 3 times daily)"),
        "Time": create_input_field(add_card, "Time (e.g., 8:00 AM)"),
        "Notes": create_input_field(add_card, "Notes (optional)"),
    }

    # Medicines list container
    list_card = create_card(scrollable, " Your Medicines")
    
    def refresh_medicines():
        # clear children except title (title is the first widget of the card)
        for widget in list_card.winfo_children()[1:]:
            widget.destroy()

        c.execute("SELECT id, name, dosage, frequency, time FROM medicines WHERE user_id=?", (current_user_id,))
        medicines = c.fetchall()

        if not medicines:
            tk.Label(list_card, text="No medicines added yet",
                     font=FONTS["body"], bg=COLORS["bg_secondary"],
                     fg=COLORS["text_secondary"]).pack(anchor="w", padx=16, pady=12)
        else:
            for med_id, name, dosage, freq, time in medicines:
                # Use a separator frame
                med_item = tk.Frame(list_card, bg=COLORS["bg_secondary"], bd=0, relief="flat")
                med_item.pack(fill="x", padx=16, pady=4)
                
                # Internal frame for content
                content_frame = tk.Frame(med_item, bg=COLORS["bg_secondary"])
                content_frame.pack(side="left", fill="x", expand=True)

                tk.Label(content_frame, text=f"💊 {name}", font=FONTS["subheading"],
                         bg=COLORS["bg_secondary"], fg=COLORS["text_primary"], anchor="w").pack(fill="x", padx=0, pady=(4, 0))

                details = f"Dosage: {dosage or '-'} | Frequency: {freq or '-'} | Time: {time or '-'}"
                tk.Label(content_frame, text=details,
                         font=FONTS["small"], bg=COLORS["bg_secondary"],
                         fg=COLORS["text_secondary"], anchor="w").pack(fill="x", padx=0, pady=(0, 4))
                
                # Log button
                tk.Button(med_item, text="Log Taken", command=lambda m_id=med_id: log_medicine(m_id),
                          bg=COLORS["success"], fg="white", font=FONTS["small"],
                          bd=0, padx=10, pady=5, cursor="hand2", relief="flat", activebackground=COLORS["success"], activeforeground="white"
                          ).pack(side="right", padx=(8, 0), pady=4)

    def log_medicine(med_id):
        today_date = datetime.now().strftime("%Y-%m-%d")
        now_time = datetime.now().strftime("%H:%M:%S")
        
        c.execute("""INSERT INTO medicine_logs (medicine_id, date, time, taken) 
                    VALUES (?, ?, ?, ?)""",
                 (med_id, today_date, now_time, 1))
        conn.commit()
        messagebox.showinfo("Log Success", f"Logged medicine (ID: {med_id}) as taken at {now_time}")


    def add_medicine():
        name = add_inputs["Name"].get().strip()
        if not name:
            messagebox.showerror("Error", "Please enter medicine name")
            return

        c.execute("""INSERT INTO medicines (user_id, name, dosage, frequency, time, notes, start_date) 
                    VALUES (?, ?, ?, ?, ?, ?, ?)""",
                 (current_user_id, name, add_inputs["Dosage"].get(), add_inputs["Frequency"].get(),
                  add_inputs["Time"].get(), add_inputs["Notes"].get(), datetime.now().strftime("%Y-%m-%d")))
        conn.commit()
        messagebox.showinfo("Success", "Medicine added!")
        for entry in add_inputs.values():
            entry.delete(0, tk.END)
        refresh_medicines() # Refresh list after adding

    tk.Button(add_card, text="Add Medicine", command=add_medicine,
              bg=COLORS["secondary"], fg="white", font=FONTS["body"],
              bd=0, padx=20, pady=10, cursor="hand2", relief="flat", activebackground=COLORS["secondary"], activeforeground="white").pack(fill="x", padx=16, pady=(0, 12))

    refresh_medicines()
    
    # Attach refresh function for external calls
    frame.refresh_medicines = refresh_medicines

    return frame

# ============================
# PAGE: HEALTH TOOLS
# ============================
def create_tools_page(parent):
    """Health tools page"""
    frame = tk.Frame(parent, bg=COLORS["bg_primary"])

    canvas = tk.Canvas(frame, bg=COLORS["bg_primary"], highlightthickness=0)
    scrollbar = ttk.Scrollbar(frame, orient="vertical", command=canvas.yview)
    scrollable = tk.Frame(canvas, bg=COLORS["bg_primary"])

    scrollable.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all"), width=canvas.winfo_width()))
    canvas.create_window((0, 0), window=scrollable, anchor="nw", width=1)
    canvas.configure(yscrollcommand=scrollbar.set)

    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")
    
    def on_canvas_resize(event):
        canvas.itemconfig(canvas.find_all()[-1], width=event.width)
    canvas.bind('<Configure>', on_canvas_resize)

    tk.Label(scrollable, text=" Health Tools",
             font=FONTS["heading"], bg=COLORS["bg_primary"],
             fg=COLORS["text_primary"]).pack(anchor="w", padx=12, pady=(12, 8))
    
    # Placeholder for general info/links
    info_card = create_card(scrollable, " General Health Info")
    tk.Label(info_card, text="Utilize these tools for quick health calculations.",
             font=FONTS["body"], bg=COLORS["bg_secondary"],
             fg=COLORS["text_secondary"]).pack(anchor="w", padx=16, pady=(0, 10))

    # BMI Calculator
    bmi_card = create_card(scrollable, " BMI Calculator")

    height_input = create_input_field(bmi_card, "Height (cm)")
    weight_input = create_input_field(bmi_card, "Weight (kg)")

    result_label = tk.Label(bmi_card, text="Enter your details and hit 'Calculate'", font=FONTS["subheading"],
                            bg=COLORS["bg_secondary"], fg=COLORS["text_secondary"], pady=12)
    result_label.pack(fill="x", padx=16, pady=12)

    def calculate():
        try:
            h = float(height_input.get().strip())
            w = float(weight_input.get().strip())
            
            if h <= 0 or w <= 0:
                messagebox.showerror("Error", "Height and Weight must be positive numbers")
                return
                
            bmi, category = calculate_bmi(h, w)
            if bmi:
                result_label.config(text=f"BMI: {bmi:.1f}\nCategory: {category}", 
                                    fg=COLORS["text_primary"])
        except ValueError:
            messagebox.showerror("Error", "Please enter valid numbers for Height and Weight")

    tk.Button(bmi_card, text="Calculate BMI", command=calculate,
              bg=COLORS["primary"], fg="white", font=FONTS["body"],
              bd=0, padx=20, pady=10, cursor="hand2", relief="flat", activebackground=COLORS["primary"], activeforeground="white").pack(fill="x", padx=16, pady=(0, 12))

    return frame

# ============================
# PAGE: FIRST AID KIT
# ============================
def create_firstaid_page(parent):
    """First aid kit management page"""
    frame = tk.Frame(parent, bg=COLORS["bg_primary"])

    canvas = tk.Canvas(frame, bg=COLORS["bg_primary"], highlightthickness=0)
    scrollbar = ttk.Scrollbar(frame, orient="vertical", command=canvas.yview)
    scrollable = tk.Frame(canvas, bg=COLORS["bg_primary"])

    scrollable.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all"), width=canvas.winfo_width()))
    canvas.create_window((0, 0), window=scrollable, anchor="nw", width=1)
    canvas.configure(yscrollcommand=scrollbar.set)

    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")
    
    def on_canvas_resize(event):
        canvas.itemconfig(canvas.find_all()[-1], width=event.width)
    canvas.bind('<Configure>', on_canvas_resize)

    tk.Label(scrollable, text=" First Aid Kit",
             font=FONTS["heading"], bg=COLORS["bg_primary"],
             fg=COLORS["text_primary"]).pack(anchor="w", padx=12, pady=(12, 8))

    # Add item
    add_card = create_card(scrollable, " Add Item")

    item_input = create_input_field(add_card, "Item Name")
    qty_input = create_input_field(add_card, "Quantity")
    category_input = create_input_field(add_card, "Category (e.g., Bandages, Medications)")

    # Items list container
    list_card = create_card(scrollable, " Your Items")

    def refresh_items():
        # clear children except title (title is the first widget of the card)
        for widget in list_card.winfo_children()[1:]:
            widget.destroy()

        c.execute("SELECT id, item, quantity, category FROM firstaid_items WHERE user_id=?", (current_user_id,))
        items = c.fetchall()

        if not items:
            tk.Label(list_card, text="No items in your first aid kit",
                     font=FONTS["body"], bg=COLORS["bg_secondary"],
                     fg=COLORS["text_secondary"]).pack(anchor="w", padx=16, pady=12)
        else:
            for item_id, item, qty, cat in items:
                item_frame = tk.Frame(list_card, bg=COLORS["bg_secondary"], relief="flat", bd=0)
                item_frame.pack(fill="x", padx=16, pady=4)
                
                content_frame = tk.Frame(item_frame, bg=COLORS["bg_secondary"])
                content_frame.pack(side="left", fill="x", expand=True)

                tk.Label(content_frame, text=f"🩹 {item}", font=FONTS["subheading"],
                         bg=COLORS["bg_secondary"], fg=COLORS["text_primary"], anchor="w").pack(fill="x", padx=0, pady=(4, 0))

                details = f"Quantity: {qty} | Category: {cat or '-'}"
                tk.Label(content_frame, text=details,
                         font=FONTS["small"], bg=COLORS["bg_secondary"],
                         fg=COLORS["text_secondary"], anchor="w").pack(fill="x", padx=0, pady=(0, 4))
                
                # Placeholder for action button (e.g., Edit/Delete)
                tk.Button(item_frame, text="Update", command=lambda i_id=item_id: messagebox.showinfo("Feature", f"Update item ID {i_id} (Not fully implemented)"),
                          bg=COLORS["warning"], fg="white", font=FONTS["small"],
                          bd=0, padx=10, pady=5, cursor="hand2", relief="flat", activebackground=COLORS["warning"], activeforeground="white"
                          ).pack(side="right", padx=(8, 0), pady=4)


    def add_item():
        item = item_input.get().strip()
        if not item:
            messagebox.showerror("Error", "Please enter item name")
            return

        try:
            qty = int(qty_input.get() or 0)
        except:
            messagebox.showerror("Error", "Quantity must be an integer")
            return

        c.execute("""INSERT INTO firstaid_items (user_id, item, quantity, category) 
                    VALUES (?, ?, ?, ?)""",
                 (current_user_id, item, qty, category_input.get()))
        conn.commit()
        messagebox.showinfo("Success", "Item added!")
        item_input.delete(0, tk.END)
        qty_input.delete(0, tk.END)
        category_input.delete(0, tk.END)
        refresh_items() # Refresh list after adding

    tk.Button(add_card, text="Add Item", command=add_item,
              bg=COLORS["secondary"], fg="white", font=FONTS["body"],
              bd=0, padx=20, pady=10, cursor="hand2", relief="flat", activebackground=COLORS["secondary"], activeforeground="white").pack(fill="x", padx=16, pady=(0, 12))

    refresh_items()
    
    # Attach refresh function for external calls
    frame.refresh_items = refresh_items

    return frame

# ============================
# LOGOUT
# ============================
def logout():
    """Logout and return to login"""
    global current_user_id, current_page
    current_user_id = None
    if current_page:
        current_page.pack_forget()
    # Destroy any existing children of app_root to reset layout
    for child in app_root.winfo_children():
        child.destroy()
    login_page = create_login_page()
    show_page(login_page)

# ============================
# MAIN APPLICATION
# ============================
def main():
    global app_root

    app_root = tk.Tk()
    app_root.title("MediGuide - Health Management System")
    # Increased initial size for better dashboard visibility
    app_root.geometry("1200x700") 
    app_root.config(bg=COLORS["bg_primary"])

    login_page = create_login_page()
    show_page(login_page)

    app_root.mainloop()

if __name__ == "__main__":
    main()