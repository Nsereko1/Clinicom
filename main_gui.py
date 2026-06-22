import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import sys
import os

# Try to import analytics, but don't fail if not available
try:
    from analytics_dashboard import AnalyticsDashboard
    ANALYTICS_AVAILABLE = True
except ImportError:
    ANALYTICS_AVAILABLE = False
    print("Analytics module not available. Install matplotlib and numpy for analytics features.")

from auth import AuthManager
from controllers import PatientManager, AppointmentManager, RecordManager
from database import DatabaseManager

class DashboardApp:
    def __init__(self, root):
        self.root = root
        self.root.title("CLINICOM - Professional Clinic Management System")
        self.root.geometry("1400x800")
        self.root.configure(bg='#f8f9fa')
        self.root.minsize(1200, 700)
        
        # Initialize managers
        self.auth = AuthManager()
        self.pm = PatientManager()
        self.am = AppointmentManager()
        self.rm = RecordManager()
        self.db = DatabaseManager()
        self.current_user = None
        self.current_frame = None
        
        # ===== EXACT COLOR CODES =====
        self.colors = {
            'bg': '#f8f9fa',
            'white': '#ffffff',
            'primary': '#1e2937',
            'sidebar_bg': '#353a40',
            'sidebar_text': '#ffffff',
            'sidebar_active_text': '#fcc128',
            'sidebar_hover': '#4a5058',
            
            # 8 Stat Card Colors with hover/darker versions
            'doctor': '#24a3b7',
            'doctor_hover': '#1f92a5',
            'patient': '#25a94b',
            'patient_hover': '#209740',
            'appointment': '#fcc128',
            'appointment_hover': '#e4ad23',
            'prescription': '#db2e45',
            'prescription_hover': '#c5283d',
            'case_history': '#25a94b',
            'case_history_hover': '#209740',
            'lab_tests': '#db2e45',
            'lab_tests_hover': '#c5283d',
            'documents': '#24a3b7',
            'documents_hover': '#1f92a5',
            'invoice': '#fcc128',
            'invoice_hover': '#e4ad23',
            
            'gray': '#6c757d',
            'light_gray': '#f1f3f5',
            'border': '#dee2e6',
            'text': '#2c3e50',
        }
        
        # Sidebar menu items with Analytics
        self.menu_items = [
            ("Dashboard", self.show_dashboard_content),
            
            ("Doctors", lambda: self.show_content("doctors")),
            ("Patients", lambda: self.show_content("patients")),
            ("Appointments", lambda: self.show_content("appointments")),
            ("Prescriptions", lambda: self.show_content("prescriptions")),
            ("Lab Tests", lambda: self.show_content("lab_tests")),
            ("Case History", lambda: self.show_content("case_history")),
            ("Documents", lambda: self.show_content("documents")),
            ("Invoices", lambda: self.show_content("invoices")),
            ("Analytics", self.show_analytics),
            ("Reports", lambda: self.show_content("reports")),
            ("Settings", lambda: self.show_content("settings"))
        ]
        
        # Map stat labels to their view functions (open new windows)
        self.stat_actions = {
            "Doctor": lambda: self.open_view_window("doctors"),
            "Patient": lambda: self.open_view_window("patients"),
            "Appointment": lambda: self.open_view_window("appointments"),
            "Prescription": lambda: self.open_view_window("prescriptions"),
            "Case History": lambda: self.open_view_window("case_history"),
            "Lab Tests": lambda: self.open_view_window("lab_tests"),
            "Documents": lambda: self.open_view_window("documents"),
            "Invoice": lambda: self.open_view_window("invoices")
        }
        
        self.main_frame = tk.Frame(root, bg=self.colors['bg'])
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        self.sidebar_labels = []
        self.content_frame = None
        self.current_selection = 0
        
        self.setup_styles()
        self.show_login()
    
    def setup_styles(self):
        style = ttk.Style()
        style.theme_use('clam')
    
    def show_login(self):
        for widget in self.main_frame.winfo_children():
            widget.destroy()
        
        header_frame = tk.Frame(self.main_frame, bg=self.colors['primary'], height=150)
        header_frame.pack(fill=tk.X, side=tk.TOP)
        header_frame.pack_propagate(False)
        
        tk.Label(header_frame, text="CLINICOM", 
                font=('Segoe UI', 32, 'bold'), 
                fg='white', bg=self.colors['primary']).pack(pady=25)
        
        tk.Label(header_frame, text="Professional Clinic Management System",
                font=('Segoe UI', 14), 
                fg='#b0bec5', bg=self.colors['primary']).pack()
        
        login_frame = tk.Frame(self.main_frame, bg=self.colors['white'], 
                              highlightbackground=self.colors['border'],
                              highlightthickness=1, relief='flat')
        login_frame.place(relx=0.5, rely=0.45, anchor=tk.CENTER, width=400, height=320)
        
        tk.Label(login_frame, text="Login", 
                font=('Segoe UI', 20, 'bold'), 
                bg=self.colors['white'], fg=self.colors['primary']).pack(pady=25)
        
        user_frame = tk.Frame(login_frame, bg=self.colors['white'])
        user_frame.pack(pady=5, padx=40, fill=tk.X)
        tk.Label(user_frame, text="Username", font=('Segoe UI', 10),
                bg=self.colors['white'], fg=self.colors['text']).pack(anchor=tk.W)
        self.username_entry = tk.Entry(user_frame, font=('Segoe UI', 11), 
                                       relief='solid', bd=1, bg=self.colors['light_gray'])
        self.username_entry.pack(fill=tk.X, pady=5)
        
        pass_frame = tk.Frame(login_frame, bg=self.colors['white'])
        pass_frame.pack(pady=5, padx=40, fill=tk.X)
        tk.Label(pass_frame, text="Password", font=('Segoe UI', 10),
                bg=self.colors['white'], fg=self.colors['text']).pack(anchor=tk.W)
        self.password_entry = tk.Entry(pass_frame, font=('Segoe UI', 11),
                                       relief='solid', bd=1, bg=self.colors['light_gray'], show="*")
        self.password_entry.pack(fill=tk.X, pady=5)
        
        login_btn = tk.Button(login_frame, text="Login", 
                              font=('Segoe UI', 12, 'bold'),
                              bg=self.colors['appointment'], fg='white',
                              relief='flat', cursor='hand2',
                              command=self.do_login)
        login_btn.pack(pady=25, padx=40, fill=tk.X)
        
        self.root.bind('<Return>', lambda e: self.do_login())
        self.username_entry.focus()
    
    def do_login(self):
        username = self.username_entry.get()
        password = self.password_entry.get()
        
        # Validate input
        if not username or not password:
            messagebox.showerror("Login Failed", "Please enter both username and password")
            return
        
        user = self.auth.login(username, password)
        if user:
            self.current_user = user
            self.build_main_layout()
            self.show_dashboard_content()
        else:
            messagebox.showerror("Login Failed", "Invalid credentials. Please try again.")
            self.password_entry.delete(0, tk.END)
            self.password_entry.focus()
    
    def show_analytics(self):
        """Open the advanced analytics dashboard"""
        if not ANALYTICS_AVAILABLE:
            messagebox.showerror(
                "Analytics Not Available", 
                "Analytics module is not available.\n\n"
                "Please install required packages:\n"
                "pip install matplotlib numpy"
            )
            return
        
        try:
            AnalyticsDashboard(self.root, self.db)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open analytics: {str(e)}")
    
    def build_main_layout(self):
        """Build the main layout with sidebar and content area"""
        for widget in self.main_frame.winfo_children():
            widget.destroy()
        
        # ===== SIDEBAR =====
        sidebar = tk.Frame(self.main_frame, bg=self.colors['sidebar_bg'], width=220)
        sidebar.pack(side=tk.LEFT, fill=tk.Y)
        sidebar.pack_propagate(False)
        
        # Sidebar Logo
        logo_frame = tk.Frame(sidebar, bg=self.colors['sidebar_bg'], height=80)
        logo_frame.pack(fill=tk.X, pady=15)
        logo_frame.pack_propagate(False)
        
        tk.Label(logo_frame, text="CLINICOM", font=('Segoe UI', 18, 'bold'), 
                fg=self.colors['sidebar_text'], bg=self.colors['sidebar_bg']).pack()
        tk.Label(logo_frame, text="v1.0", font=('Segoe UI', 10),
                fg='#8a929a', bg=self.colors['sidebar_bg']).pack()
        
        # Menu Items
        self.sidebar_labels = []
        self.current_selection = 0
        
        for i, (text, cmd) in enumerate(self.menu_items):
            label = tk.Label(
                sidebar, 
                text=text, 
                font=('Segoe UI', 10),
                fg=self.colors['sidebar_active_text'] if i == 0 else self.colors['sidebar_text'],
                bg=self.colors['sidebar_bg'],
                anchor='w',
                padx=20,
                pady=10,
                cursor='hand2'
            )
            label.pack(fill=tk.X, padx=10, pady=1)
            self.sidebar_labels.append(label)
            
            label.bind('<Button-1>', lambda e, idx=i, cmd=cmd: self.on_menu_click(idx, cmd))
            label.bind('<Enter>', lambda e, lbl=label, idx=i: self.on_menu_enter(lbl, idx))
            label.bind('<Leave>', lambda e, lbl=label, idx=i: self.on_menu_leave(lbl, idx))
        
        # Spacer
        tk.Frame(sidebar, bg=self.colors['sidebar_bg']).pack(fill=tk.BOTH, expand=True)
        
        # User Info
        user_frame = tk.Frame(sidebar, bg=self.colors['sidebar_bg'])
        user_frame.pack(fill=tk.X, pady=10, padx=15)
        
        tk.Label(user_frame, text=f"{self.current_user['username']}", 
                font=('Segoe UI', 10, 'bold'), 
                fg=self.colors['sidebar_text'], bg=self.colors['sidebar_bg']).pack(anchor='w')
        tk.Label(user_frame, text=f"Role: {self.current_user['role']}", 
                font=('Segoe UI', 9), fg='#8a929a', bg=self.colors['sidebar_bg']).pack(anchor='w')
        
        # Logout Button
        logout_label = tk.Label(
            sidebar,
            text="Logout",
            font=('Segoe UI', 10),
            fg=self.colors['sidebar_text'],
            bg=self.colors['sidebar_bg'],
            anchor='w',
            padx=15,
            pady=10,
            cursor='hand2',
            relief='solid',
            bd=1
        )
        logout_label.pack(fill=tk.X, padx=15, pady=(0, 20))
        logout_label.bind('<Button-1>', lambda e: self.logout())
        logout_label.bind('<Enter>', lambda e: logout_label.config(fg=self.colors['sidebar_active_text']))
        logout_label.bind('<Leave>', lambda e: logout_label.config(fg=self.colors['sidebar_text']))
        
        # ===== CONTENT AREA =====
        self.content_frame = tk.Frame(self.main_frame, bg=self.colors['bg'])
        self.content_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=25, pady=20)
    
    def on_menu_click(self, index, command):
        # Update active state
        self.current_selection = index
        for i, label in enumerate(self.sidebar_labels):
            if i == index:
                label.config(fg=self.colors['sidebar_active_text'], bg=self.colors['sidebar_bg'])
            else:
                label.config(fg=self.colors['sidebar_text'], bg=self.colors['sidebar_bg'])
        command()
    
    def on_menu_enter(self, label, index):
        if index != self.current_selection:
            label.config(bg=self.colors['sidebar_hover'])
    
    def on_menu_leave(self, label, index):
        if index != self.current_selection:
            label.config(bg=self.colors['sidebar_bg'])
    
    def on_stat_enter(self, card, stat):
        card.config(bg=stat['hover'])
        # Update all children
        for child in card.winfo_children():
            if isinstance(child, tk.Frame):
                child.config(bg=stat['hover'])
                for subchild in child.winfo_children():
                    if isinstance(subchild, tk.Frame):
                        subchild.config(bg=stat['hover'])
                        for subsub in subchild.winfo_children():
                            subsub.config(bg=stat['hover'])
                    else:
                        subchild.config(bg=stat['hover'])
            else:
                child.config(bg=stat['hover'])
    
    def on_stat_leave(self, card, stat):
        card.config(bg=stat['color'])
        # Update all children
        for child in card.winfo_children():
            if isinstance(child, tk.Frame):
                child.config(bg=stat['color'])
                for subchild in child.winfo_children():
                    if isinstance(subchild, tk.Frame):
                        subchild.config(bg=stat['color'])
                        for subsub in subchild.winfo_children():
                            subsub.config(bg=stat['color'])
                    else:
                        subchild.config(bg=stat['color'])
            else:
                child.config(bg=stat['color'])
    
    def on_stat_click(self, stat_label):
        """Handle click on stat card - opens new window"""
        if stat_label in self.stat_actions:
            self.stat_actions[stat_label]()
        else:
            messagebox.showinfo("Info", f"Viewing {stat_label} details")
    
    def get_stats_data(self):
        """Get real data from database"""
        return [
            {"label": "Doctor", "value": str(self.db.get_count("doctors")), "color": "#24a3b7", "hover": "#1f92a5"},
            {"label": "Patient", "value": str(self.db.get_count("patients")), "color": "#25a94b", "hover": "#209740"},
            {"label": "Appointment", "value": str(self.db.get_count("appointments")), "color": "#fcc128", "hover": "#e4ad23"},
            {"label": "Prescription", "value": str(self.db.get_count("prescriptions")), "color": "#db2e45", "hover": "#c5283d"},
            {"label": "Case History", "value": str(self.db.get_count("case_history")), "color": "#25a94b", "hover": "#209740"},
            {"label": "Lab Tests", "value": str(self.db.get_count("lab_tests")), "color": "#db2e45", "hover": "#c5283d"},
            {"label": "Documents", "value": str(self.db.get_count("documents")), "color": "#24a3b7", "hover": "#1f92a5"},
            {"label": "Invoice", "value": str(self.db.get_count("invoices")), "color": "#fcc128", "hover": "#e4ad23"}
        ]
    
    def show_dashboard_content(self):
        """Show dashboard in the content area"""
        if not self.content_frame:
            return
        
        # Clear content frame
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        content = self.content_frame
        
        # Title
        title_frame = tk.Frame(content, bg=self.colors['bg'])
        title_frame.pack(fill=tk.X, pady=(0, 20))
        tk.Label(title_frame, text="Dashboard", font=('Segoe UI', 24, 'bold'),
                fg=self.colors['text'], bg=self.colors['bg']).pack(side=tk.LEFT)
        
        # Get real stats data
        stats_data = self.get_stats_data()
        
        # Stats Cards
        stats_container = tk.Frame(content, bg=self.colors['bg'])
        stats_container.pack(fill=tk.X, pady=(0, 20))
        
        def create_stat_card(parent, stat, row, col):
            card = tk.Frame(parent, bg=stat['color'], relief='flat', bd=0,
                           highlightthickness=1, highlightbackground=stat['color'])
            card.grid(row=row, column=col, padx=8, pady=8, sticky='nsew')
            
            # Make the entire card clickable - opens new window
            card.bind('<Button-1>', lambda e, label=stat['label']: self.on_stat_click(label))
            card.bind('<Enter>', lambda e, c=card, s=stat: self.on_stat_enter(c, s))
            card.bind('<Leave>', lambda e, c=card, s=stat: self.on_stat_leave(c, s))
            
            inner = tk.Frame(card, bg=stat['color'])
            inner.pack(padx=18, pady=15, fill=tk.X)
            inner.bind('<Button-1>', lambda e, label=stat['label']: self.on_stat_click(label))
            
            val_frame = tk.Frame(inner, bg=stat['color'])
            val_frame.pack(fill=tk.X)
            val_frame.bind('<Button-1>', lambda e, label=stat['label']: self.on_stat_click(label))
            
            value_label = tk.Label(val_frame, text=stat['value'], font=('Segoe UI', 30, 'bold'),
                    fg='white', bg=stat['color'], cursor='hand2')
            value_label.pack(side=tk.LEFT)
            value_label.bind('<Button-1>', lambda e, label=stat['label']: self.on_stat_click(label))
            
            for widget in [inner, val_frame, value_label]:
                widget.bind('<Enter>', lambda e, c=card, s=stat: self.on_stat_enter(c, s))
                widget.bind('<Leave>', lambda e, c=card, s=stat: self.on_stat_leave(c, s))
            
            label = tk.Label(card, text=stat['label'], font=('Segoe UI', 13, 'bold'),
                    bg=stat['color'], fg='white', cursor='hand2')
            label.pack(anchor='w', padx=18, pady=(0, 10))
            label.bind('<Button-1>', lambda e, lbl=stat['label']: self.on_stat_click(lbl))
            label.bind('<Enter>', lambda e, c=card, s=stat: self.on_stat_enter(c, s))
            label.bind('<Leave>', lambda e, c=card, s=stat: self.on_stat_leave(c, s))
            
            more_frame = tk.Frame(card, bg=stat['color'], height=30)
            more_frame.pack(fill=tk.X, padx=18, pady=(0, 10))
            more_frame.pack_propagate(False)
            more_frame.bind('<Button-1>', lambda e, label=stat['label']: self.on_stat_click(label))
            
            more = tk.Label(more_frame, text="More Info →", font=('Segoe UI', 9),
                           fg='white', bg=stat['color'], cursor='hand2')
            more.pack(anchor='w')
            more.bind('<Button-1>', lambda e, lbl=stat['label']: self.on_stat_click(lbl))
            
            more_frame.bind('<Enter>', lambda e, c=card, s=stat: self.on_stat_enter(c, s))
            more_frame.bind('<Leave>', lambda e, c=card, s=stat: self.on_stat_leave(c, s))
            more.bind('<Enter>', lambda e, c=card, s=stat: self.on_stat_enter(c, s))
            more.bind('<Leave>', lambda e, c=card, s=stat: self.on_stat_leave(c, s))
            
            return card
        
        for i, stat in enumerate(stats_data[:4]):
            create_stat_card(stats_container, stat, 0, i)
        
        for i, stat in enumerate(stats_data[4:]):
            create_stat_card(stats_container, stat, 1, i)
        
        for i in range(4):
            stats_container.grid_columnconfigure(i, weight=1)
        
        # ===== CHARTS =====
        charts_frame = tk.Frame(content, bg=self.colors['bg'])
        charts_frame.pack(fill=tk.BOTH, expand=True)
        
        chart_left = tk.Frame(charts_frame, bg='white', relief='flat',
                             highlightthickness=1, highlightbackground=self.colors['border'])
        chart_left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        tk.Label(chart_left, text="2026 Per Month Income / Expense", 
                font=('Segoe UI', 13, 'bold'), bg='white', fg=self.colors['text']).pack(anchor='w', padx=20, pady=15)
        
        canvas = tk.Canvas(chart_left, bg='white', height=250, highlightthickness=0)
        canvas.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 15))
        self.draw_chart(canvas)
        
        chart_right = tk.Frame(charts_frame, bg='white', relief='flat',
                              highlightthickness=1, highlightbackground=self.colors['border'])
        chart_right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        tk.Label(chart_right, text="Quick Actions", 
                font=('Segoe UI', 13, 'bold'), bg='white', fg=self.colors['text']).pack(anchor='w', padx=20, pady=15)
        
        actions = [
            ("Add Patient", self.add_patient, self.colors['patient']),
            ("Add Doctor", self.add_doctor, self.colors['doctor']),
            ("Book Appointment", self.book_appointment, self.colors['appointment']),
            ("Add Prescription", self.add_prescription, self.colors['prescription']),
            ("Add Lab Test", self.add_lab_test, self.colors['lab_tests']),
            ("Add Invoice", self.add_invoice, self.colors['invoice']),
            ("📊 Analytics", self.show_analytics, self.colors['appointment'])
        ]
        
        for text, cmd, color in actions:
            btn = tk.Button(chart_right, text=text,
                           font=('Segoe UI', 10),
                           bg=color, fg='white',
                           relief='flat', cursor='hand2',
                           command=cmd)
            btn.pack(pady=7, padx=20, fill=tk.X)
            btn.bind("<Enter>", lambda e, b=btn: b.config(bg='#37474f'))
            btn.bind("<Leave>", lambda e, b=btn, c=color: b.config(bg=c))
    
    def draw_chart(self, canvas):
        months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
        incomes = [45, 52, 38, 65, 58, 72, 68, 55, 70, 80, 62, 58]
        expenses = [30, 35, 28, 40, 38, 45, 42, 36, 48, 55, 40, 38]
        
        width = canvas.winfo_reqwidth() or 600
        bar_width = 22
        spacing = 10
        start_x = 50
        max_val = max(max(incomes), max(expenses))
        chart_height = 180
        bottom_y = 210
        
        for i, val in enumerate([0, 20, 40, 60, 80]):
            y = bottom_y - (val / max_val) * chart_height
            canvas.create_text(35, y, text=str(val), font=('Segoe UI', 8), anchor='e')
            canvas.create_line(40, y, 50, y, fill='#e9ecef')
        
        for i, (month, inc, exp) in enumerate(zip(months, incomes, expenses)):
            x = start_x + i * (bar_width + spacing)
            inc_h = (inc / max_val) * chart_height
            exp_h = (exp / max_val) * chart_height
            
            canvas.create_rectangle(x, bottom_y - inc_h, x + bar_width, bottom_y,
                                   fill=self.colors['patient'], outline='')
            canvas.create_rectangle(x + bar_width + 2, bottom_y - exp_h, 
                                   x + bar_width*2 + 2, bottom_y,
                                   fill=self.colors['lab_tests'], outline='')
            canvas.create_text(x + bar_width, bottom_y + 15, text=month, font=('Segoe UI', 8), anchor='n')
        
        canvas.create_rectangle(20, 10, 35, 25, fill=self.colors['patient'])
        canvas.create_text(40, 18, text='Income', font=('Segoe UI', 9), anchor='w')
        canvas.create_rectangle(110, 10, 125, 25, fill=self.colors['lab_tests'])
        canvas.create_text(130, 18, text='Expense', font=('Segoe UI', 9), anchor='w')
    
    def show_content(self, content_type):
        """Show different content in the main area based on sidebar selection"""
        if not self.content_frame:
            return
        
        # Clear content frame
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        content = self.content_frame
        
        # Title
        title_frame = tk.Frame(content, bg=self.colors['bg'])
        title_frame.pack(fill=tk.X, pady=(0, 20))
        
        title_map = {
            "doctors": "Doctor Management",
            "patients": "Patient List",
            "appointments": "Appointments",
            "prescriptions": "Prescriptions",
            "lab_tests": "Lab Tests",
            "case_history": "Case History",
            "documents": "Documents",
            "invoices": "Invoices",
            "reports": "Reports",
            "settings": "Settings"
        }
        
        title = title_map.get(content_type, content_type.title())
        tk.Label(title_frame, text=title, font=('Segoe UI', 24, 'bold'),
                fg=self.colors['text'], bg=self.colors['bg']).pack(side=tk.LEFT)
        
        # Refresh button
        refresh_btn = tk.Button(title_frame, text="🔄 Refresh", 
                               font=('Segoe UI', 10),
                               bg=self.colors['appointment'], fg='white',
                               relief='flat', cursor='hand2',
                               command=lambda: self.show_content(content_type))
        refresh_btn.pack(side=tk.RIGHT)
        
        # Get data and display in treeview
        data = self.db.fetch_all(f"SELECT * FROM {content_type.replace('_', '_')}")
        
        # Define column configurations for each content type
        columns_map = {
            "doctors": {"columns": ("ID", "Name", "Specialty", "Contact", "Email", "Hours"), 
                       "values": lambda d: (d['doctor_id'], d['full_name'], d['specialty'], d['contact'], d['email'], d['hours'])},
            "patients": {"columns": ("ID", "Name", "DOB", "Gender", "Contact", "Address"),
                        "values": lambda p: (p['patient_id'], p['full_name'], p['dob'], p['gender'], p['contact_info'], p['address'])},
            "appointments": {"columns": ("ID", "Patient", "Doctor", "Date", "Status", "Notes"),
                            "values": lambda a: (a['appointment_id'], a['patient_name'], a['doctor_name'], a['appointment_date'], a['status'], a.get('notes', ''))},
            "prescriptions": {"columns": ("ID", "Patient", "Doctor", "Medication", "Dosage", "Date"),
                             "values": lambda p: (p['prescription_id'], p['patient_name'], p['doctor_name'], p['medication'], p['dosage'], p['date'])},
            "lab_tests": {"columns": ("ID", "Patient", "Test Name", "Date", "Result", "Notes"),
                         "values": lambda l: (l['test_id'], l['patient_name'], l['test_name'], l['date'], l['result'], l.get('notes', ''))},
            "case_history": {"columns": ("ID", "Patient", "Diagnosis", "Treatment", "Date", "Notes"),
                            "values": lambda c: (c['case_id'], c['patient_name'], c['diagnosis'], c['treatment'], c['date'], c.get('notes', ''))},
            "documents": {"columns": ("ID", "Patient", "Document Name", "Type", "Date", "Description"),
                         "values": lambda d: (d['doc_id'], d['patient_name'], d['doc_name'], d['doc_type'], d['date'], d.get('description', ''))},
            "invoices": {"columns": ("ID", "Patient", "Amount", "Date", "Status", "Description"),
                        "values": lambda i: (i['invoice_id'], i['patient_name'], f"${i['amount']:.2f}", i['date'], i['status'], i.get('description', ''))}
        }
        
        if content_type in columns_map:
            config = columns_map[content_type]
            
            # Create Treeview
            tree_frame = tk.Frame(content, bg=self.colors['bg'])
            tree_frame.pack(fill=tk.BOTH, expand=True)
            
            tree = ttk.Treeview(tree_frame, columns=config["columns"], show="headings")
            for col in config["columns"]:
                tree.heading(col, text=col)
                tree.column(col, width=120)
            
            if data:
                for item in data:
                    tree.insert("", tk.END, values=config["values"](item))
            
            scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=tree.yview)
            tree.configure(yscrollcommand=scrollbar.set)
            tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        elif content_type == "reports":
            tk.Label(content, text="Report generation module coming soon!", 
                    font=('Segoe UI', 14), bg=self.colors['bg'], fg=self.colors['text']).pack(pady=50)
        elif content_type == "settings":
            tk.Label(content, text="Settings module coming soon!", 
                    font=('Segoe UI', 14), bg=self.colors['bg'], fg=self.colors['text']).pack(pady=50)
        
        # Add action buttons at bottom
        action_frame = tk.Frame(content, bg=self.colors['bg'])
        action_frame.pack(fill=tk.X, pady=10)
        
        action_map = {
            "doctors": ("Add Doctor", self.add_doctor),
            "patients": ("Add Patient", self.add_patient),
            "appointments": ("Book Appointment", self.book_appointment),
            "prescriptions": ("Add Prescription", self.add_prescription),
            "lab_tests": ("Add Lab Test", self.add_lab_test),
            "invoices": ("Add Invoice", self.add_invoice),
            "documents": ("Add Document", self.add_document)
        }
        
        if content_type in action_map:
            text, cmd = action_map[content_type]
            btn = tk.Button(action_frame, text=text,
                           font=('Segoe UI', 10),
                           bg=self.colors['patient'], fg='white',
                           relief='flat', cursor='hand2',
                           command=cmd)
            btn.pack(side=tk.LEFT, padx=5)
        
        # Add Analytics button to all views
        if ANALYTICS_AVAILABLE:
            analytics_btn = tk.Button(action_frame, text="📊 Analytics",
                                     font=('Segoe UI', 10),
                                     bg=self.colors['appointment'], fg='white',
                                     relief='flat', cursor='hand2',
                                     command=self.show_analytics)
            analytics_btn.pack(side=tk.LEFT, padx=5)
    
    def open_view_window(self, content_type):
        """Open a new window for stat card clicks"""
        win = tk.Toplevel(self.root)
        win.title(content_type.title().replace('_', ' '))
        win.geometry("1000x450")
        win.configure(bg=self.colors['bg'])
        win.transient(self.root)
        
        # Title
        title_frame = tk.Frame(win, bg=self.colors['bg'])
        title_frame.pack(fill=tk.X, pady=10, padx=20)
        
        title_map = {
            "doctors": "Doctor Management",
            "patients": "Patient List",
            "appointments": "Appointments",
            "prescriptions": "Prescriptions",
            "lab_tests": "Lab Tests",
            "case_history": "Case History",
            "documents": "Documents",
            "invoices": "Invoices"
        }
        title = title_map.get(content_type, content_type.title())
        tk.Label(title_frame, text=title, font=('Segoe UI', 20, 'bold'),
                fg=self.colors['text'], bg=self.colors['bg']).pack(side=tk.LEFT)
        
        # Refresh button
        refresh_btn = tk.Button(title_frame, text="🔄 Refresh", 
                               font=('Segoe UI', 10),
                               bg=self.colors['appointment'], fg='white',
                               relief='flat', cursor='hand2',
                               command=lambda: self.refresh_window(win, content_type))
        refresh_btn.pack(side=tk.RIGHT)
        
        # Get data
        data = self.db.fetch_all(f"SELECT * FROM {content_type.replace('_', '_')}")
        
        # Column configurations
        columns_map = {
            "doctors": {"columns": ("ID", "Name", "Specialty", "Contact", "Email", "Hours"), 
                       "values": lambda d: (d['doctor_id'], d['full_name'], d['specialty'], d['contact'], d['email'], d['hours'])},
            "patients": {"columns": ("ID", "Name", "DOB", "Gender", "Contact", "Address"),
                        "values": lambda p: (p['patient_id'], p['full_name'], p['dob'], p['gender'], p['contact_info'], p['address'])},
            "appointments": {"columns": ("ID", "Patient", "Doctor", "Date", "Status", "Notes"),
                            "values": lambda a: (a['appointment_id'], a['patient_name'], a['doctor_name'], a['appointment_date'], a['status'], a.get('notes', ''))},
            "prescriptions": {"columns": ("ID", "Patient", "Doctor", "Medication", "Dosage", "Date"),
                             "values": lambda p: (p['prescription_id'], p['patient_name'], p['doctor_name'], p['medication'], p['dosage'], p['date'])},
            "lab_tests": {"columns": ("ID", "Patient", "Test Name", "Date", "Result", "Notes"),
                         "values": lambda l: (l['test_id'], l['patient_name'], l['test_name'], l['date'], l['result'], l.get('notes', ''))},
            "case_history": {"columns": ("ID", "Patient", "Diagnosis", "Treatment", "Date", "Notes"),
                            "values": lambda c: (c['case_id'], c['patient_name'], c['diagnosis'], c['treatment'], c['date'], c.get('notes', ''))},
            "documents": {"columns": ("ID", "Patient", "Document Name", "Type", "Date", "Description"),
                         "values": lambda d: (d['doc_id'], d['patient_name'], d['doc_name'], d['doc_type'], d['date'], d.get('description', ''))},
            "invoices": {"columns": ("ID", "Patient", "Amount", "Date", "Status", "Description"),
                        "values": lambda i: (i['invoice_id'], i['patient_name'], f"${i['amount']:.2f}", i['date'], i['status'], i.get('description', ''))}
        }
        
        if content_type in columns_map:
            config = columns_map[content_type]
            
            tree_frame = tk.Frame(win, bg=self.colors['bg'])
            tree_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
            
            tree = ttk.Treeview(tree_frame, columns=config["columns"], show="headings")
            for col in config["columns"]:
                tree.heading(col, text=col)
                tree.column(col, width=130)
            
            if data:
                for item in data:
                    tree.insert("", tk.END, values=config["values"](item))
            
            scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=tree.yview)
            tree.configure(yscrollcommand=scrollbar.set)
            tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Close button
        btn_frame = tk.Frame(win, bg=self.colors['bg'])
        btn_frame.pack(pady=10)
        
        if ANALYTICS_AVAILABLE:
            analytics_btn = tk.Button(btn_frame, text="📊 Analytics",
                                     font=('Segoe UI', 10),
                                     bg=self.colors['appointment'], fg='white',
                                     relief='flat', cursor='hand2',
                                     command=self.show_analytics)
            analytics_btn.pack(side=tk.LEFT, padx=5)
        
        tk.Button(btn_frame, text="Close", command=win.destroy,
                 font=('Segoe UI', 10), bg=self.colors['gray'], fg='white',
                 relief='flat', cursor='hand2', padx=20).pack(side=tk.LEFT, padx=5)
    
    def refresh_window(self, window, content_type):
        """Refresh a window by destroying and recreating it"""
        window.destroy()
        self.open_view_window(content_type)
    
    # ===== ADD FUNCTIONS =====
    def add_patient(self):
        win = tk.Toplevel(self.root)
        win.title("Add New Patient")
        win.geometry("400x550")
        win.configure(bg=self.colors['bg'])
        win.transient(self.root)
        win.grab_set()
        
        fields = [
            ("Full Name:", "name"),
            ("Date of Birth (YYYY-MM-DD):", "dob"),
            ("Gender (Male/Female/Other):", "gender"),
            ("Contact Number:", "contact"),
            ("Address:", "address")
        ]
        
        entries = {}
        for i, (label, key) in enumerate(fields):
            tk.Label(win, text=label, bg=self.colors['bg'], font=('Segoe UI', 10)).grid(row=i, column=0, pady=5, padx=10, sticky="e")
            entry = tk.Entry(win, font=('Segoe UI', 10), relief='solid', bd=1, width=25)
            entry.grid(row=i, column=1, pady=5, padx=10)
            entries[key] = entry
        
        def submit():
            if not all([entries['name'].get(), entries['dob'].get(), entries['gender'].get(), 
                       entries['contact'].get(), entries['address'].get()]):
                messagebox.showwarning("Incomplete", "Please fill all fields")
                return
            
            query = "INSERT INTO patients (full_name, dob, gender, contact_info, address) VALUES (?, ?, ?, ?, ?)"
            params = [entries['name'].get(), entries['dob'].get(), entries['gender'].get(), 
                     entries['contact'].get(), entries['address'].get()]
            result = self.db.execute_query(query, params)
            
            if result:
                messagebox.showinfo("Success", "Patient added successfully!")
                win.destroy()
                self.show_dashboard_content()
                self.show_content("patients")
            else:
                messagebox.showerror("Error", "Failed to add patient")
        
        tk.Button(win, text="Add Patient", command=submit,
                 bg=self.colors['patient'], fg='white', relief='flat',
                 font=('Segoe UI', 11, 'bold')).grid(row=len(fields), column=0, columnspan=2, pady=20)
    
    def add_doctor(self):
        win = tk.Toplevel(self.root)
        win.title("Add New Doctor")
        win.geometry("400x550")
        win.configure(bg=self.colors['bg'])
        win.transient(self.root)
        win.grab_set()
        
        fields = [
            ("Full Name:", "name"),
            ("Specialty:", "specialty"),
            ("Contact Number:", "contact"),
            ("Email:", "email"),
            ("Office Hours:", "hours")
        ]
        
        entries = {}
        for i, (label, key) in enumerate(fields):
            tk.Label(win, text=label, bg=self.colors['bg'], font=('Segoe UI', 10)).grid(row=i, column=0, pady=5, padx=10, sticky="e")
            entry = tk.Entry(win, font=('Segoe UI', 10), relief='solid', bd=1, width=25)
            entry.grid(row=i, column=1, pady=5, padx=10)
            entries[key] = entry
        
        def submit():
            if not all([entries['name'].get(), entries['specialty'].get(), 
                       entries['contact'].get(), entries['email'].get()]):
                messagebox.showwarning("Incomplete", "Please fill required fields")
                return
            
            query = "INSERT INTO doctors (full_name, specialty, contact, email, hours) VALUES (?, ?, ?, ?, ?)"
            params = [entries['name'].get(), entries['specialty'].get(), 
                     entries['contact'].get(), entries['email'].get(), 
                     entries['hours'].get() if entries['hours'].get() else '9AM-5PM']
            result = self.db.execute_query(query, params)
            
            if result:
                messagebox.showinfo("Success", f"Doctor {entries['name'].get()} added successfully!")
                win.destroy()
                self.show_dashboard_content()
                self.show_content("doctors")
            else:
                messagebox.showerror("Error", "Failed to add doctor")
        
        tk.Button(win, text="Add Doctor", command=submit,
                 bg=self.colors['doctor'], fg='white', relief='flat',
                 font=('Segoe UI', 11, 'bold')).grid(row=len(fields), column=0, columnspan=2, pady=20)
    
    def add_prescription(self):
        win = tk.Toplevel(self.root)
        win.title("Add Prescription")
        win.geometry("400x600")
        win.configure(bg=self.colors['bg'])
        win.transient(self.root)
        win.grab_set()
        
        fields = [
            ("Patient ID:", "patient_id"),
            ("Patient Name:", "patient_name"),
            ("Doctor Name:", "doctor_name"),
            ("Medication:", "medication"),
            ("Dosage:", "dosage"),
            ("Date (YYYY-MM-DD):", "date")
        ]
        
        entries = {}
        for i, (label, key) in enumerate(fields):
            tk.Label(win, text=label, bg=self.colors['bg'], font=('Segoe UI', 10)).grid(row=i, column=0, pady=5, padx=10, sticky="e")
            entry = tk.Entry(win, font=('Segoe UI', 10), relief='solid', bd=1, width=25)
            entry.grid(row=i, column=1, pady=5, padx=10)
            entries[key] = entry
        
        def submit():
            if not all([entries['patient_id'].get(), entries['patient_name'].get(), 
                       entries['doctor_name'].get(), entries['medication'].get(),
                       entries['dosage'].get(), entries['date'].get()]):
                messagebox.showwarning("Incomplete", "Please fill all fields")
                return
            
            query = "INSERT INTO prescriptions (patient_id, patient_name, doctor_name, medication, dosage, date) VALUES (?, ?, ?, ?, ?, ?)"
            params = [int(entries['patient_id'].get()), entries['patient_name'].get(), 
                     entries['doctor_name'].get(), entries['medication'].get(),
                     entries['dosage'].get(), entries['date'].get()]
            result = self.db.execute_query(query, params)
            
            if result:
                messagebox.showinfo("Success", "Prescription added successfully!")
                win.destroy()
                self.show_dashboard_content()
                self.show_content("prescriptions")
            else:
                messagebox.showerror("Error", "Failed to add prescription")
        
        tk.Button(win, text="Add Prescription", command=submit,
                 bg=self.colors['prescription'], fg='white', relief='flat',
                 font=('Segoe UI', 11, 'bold')).grid(row=len(fields), column=0, columnspan=2, pady=20)
    
    def add_lab_test(self):
        win = tk.Toplevel(self.root)
        win.title("Add Lab Test")
        win.geometry("400x600")
        win.configure(bg=self.colors['bg'])
        win.transient(self.root)
        win.grab_set()
        
        fields = [
            ("Patient ID:", "patient_id"),
            ("Patient Name:", "patient_name"),
            ("Test Name:", "test_name"),
            ("Date (YYYY-MM-DD):", "date"),
            ("Result (Normal/Abnormal):", "result"),
            ("Notes:", "notes")
        ]
        
        entries = {}
        for i, (label, key) in enumerate(fields):
            tk.Label(win, text=label, bg=self.colors['bg'], font=('Segoe UI', 10)).grid(row=i, column=0, pady=5, padx=10, sticky="e")
            entry = tk.Entry(win, font=('Segoe UI', 10), relief='solid', bd=1, width=25)
            entry.grid(row=i, column=1, pady=5, padx=10)
            entries[key] = entry
        
        def submit():
            if not all([entries['patient_id'].get(), entries['patient_name'].get(), 
                       entries['test_name'].get(), entries['date'].get(),
                       entries['result'].get()]):
                messagebox.showwarning("Incomplete", "Please fill all fields")
                return
            
            query = "INSERT INTO lab_tests (patient_id, patient_name, test_name, date, result, notes) VALUES (?, ?, ?, ?, ?, ?)"
            params = [int(entries['patient_id'].get()), entries['patient_name'].get(), 
                     entries['test_name'].get(), entries['date'].get(),
                     entries['result'].get(), entries['notes'].get() if entries['notes'].get() else '']
            result = self.db.execute_query(query, params)
            
            if result:
                messagebox.showinfo("Success", "Lab test added successfully!")
                win.destroy()
                self.show_dashboard_content()
                self.show_content("lab_tests")
            else:
                messagebox.showerror("Error", "Failed to add lab test")
        
        tk.Button(win, text="Add Lab Test", command=submit,
                 bg=self.colors['lab_tests'], fg='white', relief='flat',
                 font=('Segoe UI', 11, 'bold')).grid(row=len(fields), column=0, columnspan=2, pady=20)
    
    def add_invoice(self):
        win = tk.Toplevel(self.root)
        win.title("Add Invoice")
        win.geometry("400x600")
        win.configure(bg=self.colors['bg'])
        win.transient(self.root)
        win.grab_set()
        
        fields = [
            ("Patient ID:", "patient_id"),
            ("Patient Name:", "patient_name"),
            ("Amount ($):", "amount"),
            ("Date (YYYY-MM-DD):", "date"),
            ("Status (Paid/Pending):", "status"),
            ("Description:", "description")
        ]
        
        entries = {}
        for i, (label, key) in enumerate(fields):
            tk.Label(win, text=label, bg=self.colors['bg'], font=('Segoe UI', 10)).grid(row=i, column=0, pady=5, padx=10, sticky="e")
            entry = tk.Entry(win, font=('Segoe UI', 10), relief='solid', bd=1, width=25)
            entry.grid(row=i, column=1, pady=5, padx=10)
            entries[key] = entry
        
        def submit():
            if not all([entries['patient_id'].get(), entries['patient_name'].get(), 
                       entries['amount'].get(), entries['date'].get(),
                       entries['status'].get()]):
                messagebox.showwarning("Incomplete", "Please fill all fields")
                return
            
            try:
                amount = float(entries['amount'].get())
            except ValueError:
                messagebox.showerror("Error", "Please enter a valid amount")
                return
            
            query = "INSERT INTO invoices (patient_id, patient_name, amount, date, status, description) VALUES (?, ?, ?, ?, ?, ?)"
            params = [int(entries['patient_id'].get()), entries['patient_name'].get(), 
                     amount, entries['date'].get(),
                     entries['status'].get(), entries['description'].get() if entries['description'].get() else '']
            result = self.db.execute_query(query, params)
            
            if result:
                messagebox.showinfo("Success", "Invoice added successfully!")
                win.destroy()
                self.show_dashboard_content()
                self.show_content("invoices")
            else:
                messagebox.showerror("Error", "Failed to add invoice")
        
        tk.Button(win, text="Add Invoice", command=submit,
                 bg=self.colors['invoice'], fg='white', relief='flat',
                 font=('Segoe UI', 11, 'bold')).grid(row=len(fields), column=0, columnspan=2, pady=20)
    
    def add_document(self):
        win = tk.Toplevel(self.root)
        win.title("Add Document")
        win.geometry("400x600")
        win.configure(bg=self.colors['bg'])
        win.transient(self.root)
        win.grab_set()
        
        fields = [
            ("Patient ID:", "patient_id"),
            ("Patient Name:", "patient_name"),
            ("Document Name:", "doc_name"),
            ("Document Type (PDF/Image):", "doc_type"),
            ("Date (YYYY-MM-DD):", "date"),
            ("Description:", "description")
        ]
        
        entries = {}
        for i, (label, key) in enumerate(fields):
            tk.Label(win, text=label, bg=self.colors['bg'], font=('Segoe UI', 10)).grid(row=i, column=0, pady=5, padx=10, sticky="e")
            entry = tk.Entry(win, font=('Segoe UI', 10), relief='solid', bd=1, width=25)
            entry.grid(row=i, column=1, pady=5, padx=10)
            entries[key] = entry
        
        def submit():
            if not all([entries['patient_id'].get(), entries['patient_name'].get(), 
                       entries['doc_name'].get(), entries['doc_type'].get(),
                       entries['date'].get()]):
                messagebox.showwarning("Incomplete", "Please fill all fields")
                return
            
            query = "INSERT INTO documents (patient_id, patient_name, doc_name, doc_type, date, description) VALUES (?, ?, ?, ?, ?, ?)"
            params = [int(entries['patient_id'].get()), entries['patient_name'].get(), 
                     entries['doc_name'].get(), entries['doc_type'].get(),
                     entries['date'].get(), entries['description'].get() if entries['description'].get() else '']
            result = self.db.execute_query(query, params)
            
            if result:
                messagebox.showinfo("Success", "Document added successfully!")
                win.destroy()
                self.show_dashboard_content()
                self.show_content("documents")
            else:
                messagebox.showerror("Error", "Failed to add document")
        
        tk.Button(win, text="Add Document", command=submit,
                 bg=self.colors['documents'], fg='white', relief='flat',
                 font=('Segoe UI', 11, 'bold')).grid(row=len(fields), column=0, columnspan=2, pady=20)
    
    def book_appointment(self):
        win = tk.Toplevel(self.root)
        win.title("Book Appointment")
        win.geometry("400x500")
        win.configure(bg=self.colors['bg'])
        win.transient(self.root)
        win.grab_set()
        
        fields = [
            ("Patient ID:", "patient_id"),
            ("Doctor Name:", "doctor_name"),
            ("Date (YYYY-MM-DD HH:MM):", "date"),
            ("Notes (Optional):", "notes")
        ]
        
        entries = {}
        for i, (label, key) in enumerate(fields):
            tk.Label(win, text=label, bg=self.colors['bg'], font=('Segoe UI', 10)).grid(row=i, column=0, pady=5, padx=10, sticky="e")
            entry = tk.Entry(win, font=('Segoe UI', 10), relief='solid', bd=1, width=25)
            entry.grid(row=i, column=1, pady=5, padx=10)
            entries[key] = entry
        
        def submit():
            if not all([entries['patient_id'].get(), entries['doctor_name'].get(), 
                       entries['date'].get()]):
                messagebox.showwarning("Incomplete", "Please fill required fields")
                return
            
            # Get patient name from ID
            patient_name = f"Patient {entries['patient_id'].get()}"
            for p in self.db.fetch_all("SELECT * FROM patients"):
                if str(p['patient_id']) == str(entries['patient_id'].get()):
                    patient_name = p['full_name']
                    break
            
            query = "INSERT INTO appointments (patient_id, patient_name, doctor_name, appointment_date, status, notes) VALUES (?, ?, ?, ?, ?, ?)"
            params = [int(entries['patient_id'].get()), patient_name, entries['doctor_name'].get(), 
                     entries['date'].get(), 'Scheduled', entries['notes'].get() if entries['notes'].get() else '']
            result = self.db.execute_query(query, params)
            
            if result:
                messagebox.showinfo("Success", "Appointment booked successfully!")
                win.destroy()
                self.show_dashboard_content()
                self.show_content("appointments")
            else:
                messagebox.showerror("Error", "Failed to book appointment")
        
        tk.Button(win, text="Book Appointment", command=submit,
                 bg=self.colors['appointment'], fg='white', relief='flat',
                 font=('Segoe UI', 11, 'bold')).grid(row=len(fields), column=0, columnspan=2, pady=20)
    
    def logout(self):
        if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
            self.current_user = None
            self.show_login()

if __name__ == "__main__":
    root = tk.Tk()
    app = DashboardApp(root)
    root.mainloop()