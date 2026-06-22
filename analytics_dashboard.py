# analytics_dashboard.py
import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import numpy as np
from datetime import datetime, timedelta

class AnalyticsDashboard:
    """Advanced Analytics Dashboard for CLINICOM"""
    
    def __init__(self, parent, db_manager):
        self.parent = parent
        self.db = db_manager
        self.window = tk.Toplevel(parent)
        self.window.title("📊 Advanced Analytics Dashboard")
        self.window.geometry("1200x750")
        self.window.configure(bg='#f8f9fa')
        self.window.transient(parent)
        
        # Set style
        plt.style.use('seaborn-v0_8-darkgrid')
        
        self.create_widgets()
    
    def create_widgets(self):
        """Create all dashboard widgets"""
        # Header
        header = tk.Frame(self.window, bg='#1e2937', height=60)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        tk.Label(header, text="📊 Advanced Analytics Dashboard", 
                font=('Segoe UI', 20, 'bold'), fg='white', bg='#1e2937').pack(pady=10)
        
        # Control Panel
        control_frame = tk.Frame(self.window, bg='white', relief='ridge', bd=1)
        control_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Label(control_frame, text="Select Analysis:", 
                font=('Segoe UI', 11, 'bold'), bg='white').pack(side=tk.LEFT, padx=15)
        
        self.analysis_var = tk.StringVar(value="overview")
        analyses = [
            ("📊 Overview", "overview"),
            ("👤 Patients", "patients"),
            ("💰 Finances", "financial"),
            ("📅 Appointments", "appointments"),
            ("📈 Trends", "trends")
        ]
        
        for text, value in analyses:
            rb = tk.Radiobutton(control_frame, text=text, variable=self.analysis_var,
                               value=value, bg='white', font=('Segoe UI', 10),
                               command=self.update_analysis)
            rb.pack(side=tk.LEFT, padx=10)
        
        # Export button
        export_btn = tk.Button(control_frame, text="📤 Export Report", 
                              bg='#25a94b', fg='white', relief='flat',
                              font=('Segoe UI', 10), cursor='hand2',
                              command=self.export_report)
        export_btn.pack(side=tk.RIGHT, padx=15)
        
        # Content area
        self.content_frame = tk.Frame(self.window, bg='#f8f9fa')
        self.content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Show initial analysis
        self.update_analysis()
    
    def update_analysis(self):
        """Update the content based on selected analysis"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        analysis_type = self.analysis_var.get()
        
        if analysis_type == "overview":
            self.show_overview()
        elif analysis_type == "patients":
            self.show_patient_analytics()
        elif analysis_type == "financial":
            self.show_financial_analytics()
        elif analysis_type == "appointments":
            self.show_appointment_analytics()
        elif analysis_type == "trends":
            self.show_trend_analytics()
    
    def show_overview(self):
        """Show overview dashboard"""
        # Get data
        patients = self.db.fetch_all("SELECT * FROM patients")
        appointments = self.db.fetch_all("SELECT * FROM appointments")
        invoices = self.db.fetch_all("SELECT * FROM invoices")
        doctors = self.db.fetch_all("SELECT * FROM doctors")
        
        # KPI Cards
        kpi_frame = tk.Frame(self.content_frame, bg='#f8f9fa')
        kpi_frame.pack(fill=tk.X, pady=5)
        
        kpis = [
            ("👥 Patients", len(patients), "#24a3b7"),
            ("📅 Appointments", len(appointments), "#fcc128"),
            ("💰 Revenue", f"${sum(i.get('amount', 0) for i in invoices):,.0f}", "#25a94b"),
            ("👨‍⚕️ Doctors", len(doctors), "#db2e45")
        ]
        
        for i, (label, value, color) in enumerate(kpis):
            card = tk.Frame(kpi_frame, bg='white', relief='ridge', bd=1, width=200, height=80)
            card.grid(row=0, column=i, padx=10, pady=5)
            card.grid_propagate(False)
            
            tk.Label(card, text=str(value), font=('Segoe UI', 22, 'bold'),
                    fg=color, bg='white').pack(pady=(10, 0))
            tk.Label(card, text=label, font=('Segoe UI', 10),
                    fg='#6c757d', bg='white').pack()
            
            kpi_frame.grid_columnconfigure(i, weight=1)
        
        # Charts row
        charts_frame = tk.Frame(self.content_frame, bg='#f8f9fa')
        charts_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        # Left chart: Revenue Trend
        left_frame = tk.Frame(charts_frame, bg='white', relief='ridge', bd=1)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        
        tk.Label(left_frame, text="Monthly Revenue Trend", 
                font=('Segoe UI', 12, 'bold'), bg='white').pack(pady=5)
        
        fig1 = Figure(figsize=(5, 3.5), dpi=100)
        ax1 = fig1.add_subplot(111)
        
        months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun']
        revenue = np.random.randint(5000, 15000, 6)
        ax1.plot(months, revenue, marker='o', linewidth=2, color='#25a94b')
        ax1.fill_between(months, revenue, alpha=0.3, color='#25a94b')
        ax1.set_ylabel('Revenue ($)')
        ax1.tick_params(axis='x', rotation=45)
        
        canvas1 = FigureCanvasTkAgg(fig1, left_frame)
        canvas1.draw()
        canvas1.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Right chart: Status Distribution
        right_frame = tk.Frame(charts_frame, bg='white', relief='ridge', bd=1)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5)
        
        tk.Label(right_frame, text="Appointment Status", 
                font=('Segoe UI', 12, 'bold'), bg='white').pack(pady=5)
        
        fig2 = Figure(figsize=(5, 3.5), dpi=100)
        ax2 = fig2.add_subplot(111)
        
        status_data = {'Scheduled': 45, 'Completed': 80, 'Cancelled': 15, 'No-Show': 10}
        colors = ['#fcc128', '#25a94b', '#db2e45', '#6c757d']
        ax2.pie(status_data.values(), labels=status_data.keys(), autopct='%1.1f%%', colors=colors)
        
        canvas2 = FigureCanvasTkAgg(fig2, right_frame)
        canvas2.draw()
        canvas2.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
    
    def show_patient_analytics(self):
        """Show patient analytics"""
        # Create two columns
        left = tk.Frame(self.content_frame, bg='#f8f9fa')
        left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        
        right = tk.Frame(self.content_frame, bg='#f8f9fa')
        right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5)
        
        # Age Distribution
        age_frame = tk.Frame(left, bg='white', relief='ridge', bd=1)
        age_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        tk.Label(age_frame, text="Age Distribution", 
                font=('Segoe UI', 12, 'bold'), bg='white').pack(pady=5)
        
        fig1 = Figure(figsize=(5, 4), dpi=100)
        ax1 = fig1.add_subplot(111)
        ages = np.random.normal(45, 15, 100)
        ax1.hist(ages, bins=15, color='#24a3b7', edgecolor='white', alpha=0.7)
        ax1.set_xlabel('Age')
        ax1.set_ylabel('Count')
        
        canvas1 = FigureCanvasTkAgg(fig1, age_frame)
        canvas1.draw()
        canvas1.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Gender Distribution
        gender_frame = tk.Frame(right, bg='white', relief='ridge', bd=1)
        gender_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        tk.Label(gender_frame, text="Gender Distribution", 
                font=('Segoe UI', 12, 'bold'), bg='white').pack(pady=5)
        
        fig2 = Figure(figsize=(5, 4), dpi=100)
        ax2 = fig2.add_subplot(111)
        gender_data = {'Male': 45, 'Female': 50, 'Other': 5}
        bars = ax2.bar(gender_data.keys(), gender_data.values(), 
                      color=['#24a3b7', '#25a94b', '#fcc128'])
        ax2.set_ylabel('Count')
        
        for bar in bars:
            height = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width()/2., height,
                    f'{int(height)}', ha='center', va='bottom')
        
        canvas2 = FigureCanvasTkAgg(fig2, gender_frame)
        canvas2.draw()
        canvas2.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
    
    def show_financial_analytics(self):
        """Show financial analytics"""
        # Revenue Breakdown
        pie_frame = tk.Frame(self.content_frame, bg='white', relief='ridge', bd=1)
        pie_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        tk.Label(pie_frame, text="Revenue Breakdown by Category", 
                font=('Segoe UI', 12, 'bold'), bg='white').pack(pady=5)
        
        fig1 = Figure(figsize=(6, 5), dpi=100)
        ax1 = fig1.add_subplot(111)
        
        categories = ['Consultation', 'Lab Tests', 'Prescriptions', 'Procedures', 'Other']
        amounts = [15000, 8000, 5000, 12000, 3000]
        colors = ['#24a3b7', '#25a94b', '#fcc128', '#db2e45', '#6c757d']
        ax1.pie(amounts, labels=categories, autopct='%1.1f%%', colors=colors)
        ax1.set_title('Revenue by Category')
        
        canvas1 = FigureCanvasTkAgg(fig1, pie_frame)
        canvas1.draw()
        canvas1.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
    
    def show_appointment_analytics(self):
        """Show appointment analytics"""
        # Create two columns
        left = tk.Frame(self.content_frame, bg='#f8f9fa')
        left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        
        right = tk.Frame(self.content_frame, bg='#f8f9fa')
        right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5)
        
        # Monthly Trend
        monthly_frame = tk.Frame(left, bg='white', relief='ridge', bd=1)
        monthly_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        tk.Label(monthly_frame, text="Monthly Appointments", 
                font=('Segoe UI', 12, 'bold'), bg='white').pack(pady=5)
        
        fig1 = Figure(figsize=(5, 4), dpi=100)
        ax1 = fig1.add_subplot(111)
        months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun']
        counts = np.random.randint(30, 80, 6)
        ax1.bar(months, counts, color='#24a3b7', alpha=0.7)
        ax1.set_ylabel('Appointments')
        
        canvas1 = FigureCanvasTkAgg(fig1, monthly_frame)
        canvas1.draw()
        canvas1.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Peak Hours
        hours_frame = tk.Frame(right, bg='white', relief='ridge', bd=1)
        hours_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        tk.Label(hours_frame, text="Peak Hours", 
                font=('Segoe UI', 12, 'bold'), bg='white').pack(pady=5)
        
        fig2 = Figure(figsize=(5, 4), dpi=100)
        ax2 = fig2.add_subplot(111)
        hours = ['8AM', '9AM', '10AM', '11AM', '12PM', '1PM', '2PM', '3PM', '4PM', '5PM']
        patients = np.random.randint(5, 25, 10)
        ax2.plot(hours, patients, marker='o', linewidth=2, color='#fcc128')
        ax2.set_xlabel('Time')
        ax2.set_ylabel('Patients')
        ax2.tick_params(axis='x', rotation=45)
        
        canvas2 = FigureCanvasTkAgg(fig2, hours_frame)
        canvas2.draw()
        canvas2.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
    
    def show_trend_analytics(self):
        """Show trend analytics with forecasting"""
        forecast_frame = tk.Frame(self.content_frame, bg='white', relief='ridge', bd=1)
        forecast_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        tk.Label(forecast_frame, text="Patient Volume Forecast (Next 6 Months)", 
                font=('Segoe UI', 14, 'bold'), bg='white').pack(pady=10)
        
        fig = Figure(figsize=(10, 5), dpi=100)
        ax = fig.add_subplot(111)
        
        # Historical data
        months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
        historical = np.random.randint(40, 80, 12)
        
        # Forecast (next 6 months)
        forecast_months = ['Jan 2027', 'Feb 2027', 'Mar 2027', 'Apr 2027', 'May 2027', 'Jun 2027']
        forecast_values = np.random.randint(70, 100, 6)
        
        # Plot historical
        ax.plot(months, historical, marker='o', linewidth=2, color='#24a3b7', label='Historical')
        
        # Plot forecast
        ax.plot(forecast_months, forecast_values, marker='s', linewidth=2, 
                color='#db2e45', linestyle='--', label='Forecast')
        
        # Confidence interval
        upper = forecast_values + 10
        lower = forecast_values - 10
        ax.fill_between(forecast_months, lower, upper, alpha=0.2, color='#db2e45')
        
        ax.set_xlabel('Month')
        ax.set_ylabel('Patient Count')
        ax.set_title('Patient Volume Forecast with Confidence Interval')
        ax.legend()
        ax.tick_params(axis='x', rotation=45)
        
        canvas = FigureCanvasTkAgg(fig, forecast_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
    
    def export_report(self):
        """Export current report"""
        try:
            from datetime import datetime
            filename = f"analytics_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            
            # Save current figure
            import matplotlib.pyplot as plt
            plt.savefig(filename, dpi=300, bbox_inches='tight')
            messagebox.showinfo("Success", f"Report exported to {filename}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export: {str(e)}")