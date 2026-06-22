import matplotlib
matplotlib.use('TkAgg')  # Use TkAgg backend for Tkinter integration
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import seaborn as sns
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import tkinter as tk
from tkinter import ttk, messagebox

class AnalyticsManager:
    """Handles all analytics and reporting functionality."""
    
    def __init__(self, db_manager):
        self.db = db_manager
        # Set style
        plt.style.use('seaborn-v0_8-darkgrid')
        sns.set_palette("husl")
    
    def get_patient_data(self):
        """Get patient data for analytics."""
        patients = self.db.fetch_all("SELECT * FROM patients")
        if patients:
            return pd.DataFrame(patients)
        return pd.DataFrame()
    
    def get_appointment_data(self):
        """Get appointment data for analytics."""
        appointments = self.db.fetch_all("SELECT * FROM appointments")
        if appointments:
            return pd.DataFrame(appointments)
        return pd.DataFrame()
    
    def get_invoice_data(self):
        """Get invoice data for analytics."""
        invoices = self.db.fetch_all("SELECT * FROM invoices")
        if invoices:
            return pd.DataFrame(invoices)
        return pd.DataFrame()
    
    def create_dashboard(self, parent_frame):
        """Create a complete analytics dashboard."""
        # Clear parent frame
        for widget in parent_frame.winfo_children():
            widget.destroy()
        
        # Create notebook (tabbed interface)
        notebook = ttk.Notebook(parent_frame)
        notebook.pack(fill=tk.BOTH, expand=True)
        
        # Create tabs
        tab1 = ttk.Frame(notebook)
        tab2 = ttk.Frame(notebook)
        tab3 = ttk.Frame(notebook)
        tab4 = ttk.Frame(notebook)
        
        notebook.add(tab1, text="📊 Overview")
        notebook.add(tab2, text="👤 Patient Analytics")
        notebook.add(tab3, text="💰 Financial Analytics")
        notebook.add(tab4, text="📈 Appointments")
        
        # Populate tabs
        self.create_overview_tab(tab1)
        self.create_patient_tab(tab2)
        self.create_financial_tab(tab3)
        self.create_appointment_tab(tab4)
    
    def create_overview_tab(self, parent):
        """Create overview tab with key metrics."""
        # Top metrics row
        metrics_frame = tk.Frame(parent, bg='#f8f9fa')
        metrics_frame.pack(fill=tk.X, pady=10)
        
        # Get data
        patients_df = self.get_patient_data()
        appointments_df = self.get_appointment_data()
        invoices_df = self.get_invoice_data()
        
        # Calculate metrics
        total_patients = len(patients_df)
        total_appointments = len(appointments_df)
        total_revenue = invoices_df['amount'].sum() if not invoices_df.empty else 0
        avg_visits = total_appointments / total_patients if total_patients > 0 else 0
        
        # Display metrics
        metrics = [
            ("👥 Total Patients", total_patients, "#24a3b7"),
            ("📅 Total Appointments", total_appointments, "#fcc128"),
            ("💰 Total Revenue", f"${total_revenue:,.2f}", "#25a94b"),
            ("📊 Avg Visits/Patient", f"{avg_visits:.1f}", "#db2e45")
        ]
        
        for i, (label, value, color) in enumerate(metrics):
            card = tk.Frame(metrics_frame, bg='white', relief='ridge', bd=1)
            card.grid(row=0, column=i, padx=10, pady=10, sticky='nsew')
            
            tk.Label(card, text=str(value), font=('Segoe UI', 24, 'bold'),
                    fg=color, bg='white').pack(pady=(10, 0))
            tk.Label(card, text=label, font=('Segoe UI', 10),
                    fg='#6c757d', bg='white').pack(pady=(0, 10))
            
            metrics_frame.grid_columnconfigure(i, weight=1)
        
        # Charts row
        charts_frame = tk.Frame(parent, bg='#f8f9fa')
        charts_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # Left chart: Patient growth
        left_frame = tk.Frame(charts_frame, bg='white', relief='ridge', bd=1)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        
        tk.Label(left_frame, text="Patient Growth Over Time", 
                font=('Segoe UI', 12, 'bold'), bg='white').pack(pady=5)
        
        # Create patient growth chart
        fig1 = Figure(figsize=(4, 3), dpi=100)
        ax1 = fig1.add_subplot(111)
        
        if not patients_df.empty:
            # Simulate growth data
            dates = pd.date_range(start='2026-01-01', periods=min(12, len(patients_df)), freq='M')
            counts = np.cumsum(np.random.randint(1, 5, len(dates)))
            ax1.plot(dates, counts, marker='o', linewidth=2)
            ax1.set_xlabel('Date')
            ax1.set_ylabel('Patients')
            ax1.tick_params(axis='x', rotation=45)
        
        canvas1 = FigureCanvasTkAgg(fig1, left_frame)
        canvas1.draw()
        canvas1.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Right chart: Revenue distribution
        right_frame = tk.Frame(charts_frame, bg='white', relief='ridge', bd=1)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5)
        
        tk.Label(right_frame, text="Revenue by Category", 
                font=('Segoe UI', 12, 'bold'), bg='white').pack(pady=5)
        
        fig2 = Figure(figsize=(4, 3), dpi=100)
        ax2 = fig2.add_subplot(111)
        
        if not invoices_df.empty:
            # Create pie chart
            categories = ['Consultation', 'Lab Tests', 'Prescriptions', 'Other']
            values = [40, 30, 20, 10]  # Mock distribution
            ax2.pie(values, labels=categories, autopct='%1.1f%%')
        
        canvas2 = FigureCanvasTkAgg(fig2, right_frame)
        canvas2.draw()
        canvas2.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
    
    def create_patient_tab(self, parent):
        """Create patient analytics tab."""
        # Get data
        patients_df = self.get_patient_data()
        
        # Demographics section
        demo_frame = tk.Frame(parent, bg='#f8f9fa')
        demo_frame.pack(fill=tk.X, pady=10)
        
        # Gender distribution
        gender_frame = tk.Frame(demo_frame, bg='white', relief='ridge', bd=1)
        gender_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        
        tk.Label(gender_frame, text="Gender Distribution", 
                font=('Segoe UI', 12, 'bold'), bg='white').pack(pady=5)
        
        fig1 = Figure(figsize=(4, 3), dpi=100)
        ax1 = fig1.add_subplot(111)
        
        if not patients_df.empty and 'gender' in patients_df.columns:
            gender_counts = patients_df['gender'].value_counts()
            ax1.bar(gender_counts.index, gender_counts.values, color=['#24a3b7', '#25a94b', '#fcc128'])
            ax1.set_ylabel('Count')
        
        canvas1 = FigureCanvasTkAgg(fig1, gender_frame)
        canvas1.draw()
        canvas1.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Age distribution
        age_frame = tk.Frame(demo_frame, bg='white', relief='ridge', bd=1)
        age_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5)
        
        tk.Label(age_frame, text="Age Distribution", 
                font=('Segoe UI', 12, 'bold'), bg='white').pack(pady=5)
        
        fig2 = Figure(figsize=(4, 3), dpi=100)
        ax2 = fig2.add_subplot(111)
        
        if not patients_df.empty and 'dob' in patients_df.columns:
            # Calculate ages
            ages = []
            for dob in patients_df['dob']:
                try:
                    birth_date = datetime.strptime(dob, '%Y-%m-%d')
                    age = (datetime.now() - birth_date).days // 365
                    ages.append(age)
                except:
                    pass
            
            if ages:
                ax2.hist(ages, bins=10, color='#24a3b7', edgecolor='white')
                ax2.set_xlabel('Age')
                ax2.set_ylabel('Count')
        
        canvas2 = FigureCanvasTkAgg(fig2, age_frame)
        canvas2.draw()
        canvas2.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Patient statistics table
        stats_frame = tk.Frame(parent, bg='white', relief='ridge', bd=1)
        stats_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=10)
        
        tk.Label(stats_frame, text="Patient Statistics", 
                font=('Segoe UI', 12, 'bold'), bg='white').pack(pady=5)
        
        if not patients_df.empty:
            stats_text = tk.Text(stats_frame, height=10, font=('Courier', 10))
            stats_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
            
            stats = [
                f"Total Patients: {len(patients_df)}",
                f"Average Age: {np.mean(ages) if 'ages' in locals() else 'N/A':.1f}",
                f"Gender Ratio (M:F): {self.get_gender_ratio(patients_df)}",
            ]
            stats_text.insert('1.0', '\n'.join(stats))
            stats_text.config(state='disabled')
    
    def create_financial_tab(self, parent):
        """Create financial analytics tab."""
        # Get data
        invoices_df = self.get_invoice_data()
        
        # Revenue charts
        revenue_frame = tk.Frame(parent, bg='#f8f9fa')
        revenue_frame.pack(fill=tk.X, pady=10)
        
        # Monthly revenue
        monthly_frame = tk.Frame(revenue_frame, bg='white', relief='ridge', bd=1)
        monthly_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        
        tk.Label(monthly_frame, text="Monthly Revenue", 
                font=('Segoe UI', 12, 'bold'), bg='white').pack(pady=5)
        
        fig1 = Figure(figsize=(5, 3), dpi=100)
        ax1 = fig1.add_subplot(111)
        
        if not invoices_df.empty and 'date' in invoices_df.columns and 'amount' in invoices_df.columns:
            # Group by month
            try:
                invoices_df['date'] = pd.to_datetime(invoices_df['date'])
                monthly_revenue = invoices_df.groupby(invoices_df['date'].dt.to_period('M'))['amount'].sum()
                ax1.bar(monthly_revenue.index.astype(str), monthly_revenue.values, color='#25a94b')
                ax1.set_xlabel('Month')
                ax1.set_ylabel('Revenue ($)')
                ax1.tick_params(axis='x', rotation=45)
            except:
                pass
        
        canvas1 = FigureCanvasTkAgg(fig1, monthly_frame)
        canvas1.draw()
        canvas1.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Revenue vs expenses
        comparison_frame = tk.Frame(revenue_frame, bg='white', relief='ridge', bd=1)
        comparison_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5)
        
        tk.Label(comparison_frame, text="Revenue vs Expenses", 
                font=('Segoe UI', 12, 'bold'), bg='white').pack(pady=5)
        
        fig2 = Figure(figsize=(5, 3), dpi=100)
        ax2 = fig2.add_subplot(111)
        
        # Mock data for demonstration
        months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun']
        revenue = np.random.randint(5000, 15000, 6)
        expenses = np.random.randint(3000, 10000, 6)
        
        x = np.arange(len(months))
        width = 0.35
        ax2.bar(x - width/2, revenue, width, label='Revenue', color='#25a94b')
        ax2.bar(x + width/2, expenses, width, label='Expenses', color='#db2e45')
        ax2.set_xticks(x)
        ax2.set_xticklabels(months)
        ax2.set_ylabel('Amount ($)')
        ax2.legend()
        
        canvas2 = FigureCanvasTkAgg(fig2, comparison_frame)
        canvas2.draw()
        canvas2.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
    
    def create_appointment_tab(self, parent):
        """Create appointment analytics tab."""
        # Get data
        appointments_df = self.get_appointment_data()
        
        # Appointment charts
        appt_frame = tk.Frame(parent, bg='#f8f9fa')
        appt_frame.pack(fill=tk.X, pady=10)
        
        # Status distribution
        status_frame = tk.Frame(appt_frame, bg='white', relief='ridge', bd=1)
        status_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        
        tk.Label(status_frame, text="Appointment Status", 
                font=('Segoe UI', 12, 'bold'), bg='white').pack(pady=5)
        
        fig1 = Figure(figsize=(4, 3), dpi=100)
        ax1 = fig1.add_subplot(111)
        
        if not appointments_df.empty and 'status' in appointments_df.columns:
            status_counts = appointments_df['status'].value_counts()
            colors = {'Scheduled': '#fcc128', 'Completed': '#25a94b', 'Cancelled': '#db2e45', 'No-Show': '#6c757d'}
            pie_colors = [colors.get(s, '#6c757d') for s in status_counts.index]
            ax1.pie(status_counts.values, labels=status_counts.index, autopct='%1.1f%%', colors=pie_colors)
        
        canvas1 = FigureCanvasTkAgg(fig1, status_frame)
        canvas1.draw()
        canvas1.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Appointments over time
        time_frame = tk.Frame(appt_frame, bg='white', relief='ridge', bd=1)
        time_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5)
        
        tk.Label(time_frame, text="Appointments Over Time", 
                font=('Segoe UI', 12, 'bold'), bg='white').pack(pady=5)
        
        fig2 = Figure(figsize=(4, 3), dpi=100)
        ax2 = fig2.add_subplot(111)
        
        if not appointments_df.empty and 'appointment_date' in appointments_df.columns:
            try:
                appointments_df['date'] = pd.to_datetime(appointments_df['appointment_date'])
                daily_counts = appointments_df.groupby(appointments_df['date'].dt.date).size()
                ax2.plot(daily_counts.index, daily_counts.values, marker='o', linewidth=2, color='#24a3b7')
                ax2.set_xlabel('Date')
                ax2.set_ylabel('Appointments')
                ax2.tick_params(axis='x', rotation=45)
            except:
                pass
        
        canvas2 = FigureCanvasTkAgg(fig2, time_frame)
        canvas2.draw()
        canvas2.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
    
    def get_gender_ratio(self, df):
        """Calculate gender ratio."""
        if df.empty or 'gender' not in df.columns:
            return "N/A"
        male = len(df[df['gender'] == 'Male'])
        female = len(df[df['gender'] == 'Female'])
        if female == 0:
            return f"{male}:0"
        return f"{male/female:.1f}:1"

    def export_report(self, report_type):
        """Export analytics report to CSV."""
        try:
            if report_type == "patients":
                df = self.get_patient_data()
            elif report_type == "appointments":
                df = self.get_appointment_data()
            elif report_type == "invoices":
                df = self.get_invoice_data()
            else:
                return
            
            if df.empty:
                messagebox.showwarning("No Data", "No data available for export")
                return
            
            filename = f"{report_type}_report_{datetime.now().strftime('%Y%m%d')}.csv"
            df.to_csv(filename, index=False)
            messagebox.showinfo("Success", f"Report exported to {filename}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export report: {str(e)}")