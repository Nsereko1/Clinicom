# analytics_dashboard.py
import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import numpy as np
from datetime import datetime
import pandas as pd

class AnalyticsDashboard:
    """Advanced Analytics Dashboard for CLINICOM - Using REAL Data"""
    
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
    
    def get_real_patient_data(self):
        """Get real patient data from database"""
        patients = self.db.fetch_all("SELECT * FROM patients")
        if patients:
            df = pd.DataFrame(patients)
            # Calculate ages from DOB
            if 'dob' in df.columns:
                df['age'] = df['dob'].apply(lambda x: self.calculate_age(x) if x else None)
            return df
        return pd.DataFrame()
    
    def get_real_appointment_data(self):
        """Get real appointment data from database"""
        appointments = self.db.fetch_all("SELECT * FROM appointments")
        if appointments:
            return pd.DataFrame(appointments)
        return pd.DataFrame()
    
    def get_real_invoice_data(self):
        """Get real invoice data from database"""
        invoices = self.db.fetch_all("SELECT * FROM invoices")
        if invoices:
            return pd.DataFrame(invoices)
        return pd.DataFrame()
    
    def calculate_age(self, dob):
        """Calculate age from date of birth"""
        try:
            birth_date = datetime.strptime(dob, '%Y-%m-%d')
            today = datetime.now()
            age = today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))
            return age
        except:
            return None
    
    def show_overview(self):
        """Show overview dashboard with REAL data"""
        # Get real data
        patients_df = self.get_real_patient_data()
        appointments_df = self.get_real_appointment_data()
        invoices_df = self.get_real_invoice_data()
        doctors = self.db.fetch_all("SELECT * FROM doctors")
        
        # KPI Cards with REAL data
        kpi_frame = tk.Frame(self.content_frame, bg='#f8f9fa')
        kpi_frame.pack(fill=tk.X, pady=5)
        
        total_patients = len(patients_df)
        total_appointments = len(appointments_df)
        total_revenue = invoices_df['amount'].sum() if not invoices_df.empty and 'amount' in invoices_df.columns else 0
        total_doctors = len(doctors)
        
        kpis = [
            ("👥 Total Patients", total_patients, "#24a3b7"),
            ("📅 Total Appointments", total_appointments, "#fcc128"),
            ("💰 Total Revenue", f"${total_revenue:,.2f}", "#25a94b"),
            ("👨‍⚕️ Total Doctors", total_doctors, "#db2e45")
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
        
        # Left chart: Patient Growth (if we have date data)
        left_frame = tk.Frame(charts_frame, bg='white', relief='ridge', bd=1)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        
        tk.Label(left_frame, text="Patient Statistics", 
                font=('Segoe UI', 12, 'bold'), bg='white').pack(pady=5)
        
        fig1 = Figure(figsize=(5, 3.5), dpi=100)
        ax1 = fig1.add_subplot(111)
        
        if not patients_df.empty:
            # Show gender distribution or age distribution
            if 'gender' in patients_df.columns:
                gender_counts = patients_df['gender'].value_counts()
                if not gender_counts.empty:
                    ax1.bar(gender_counts.index, gender_counts.values, 
                           color=['#24a3b7', '#25a94b', '#fcc128'])
                    ax1.set_title('Gender Distribution')
                    ax1.set_ylabel('Count')
                else:
                    ax1.text(0.5, 0.5, 'No gender data available', 
                            ha='center', va='center', transform=ax1.transAxes)
            else:
                ax1.text(0.5, 0.5, 'No patient data available', 
                        ha='center', va='center', transform=ax1.transAxes)
        else:
            ax1.text(0.5, 0.5, 'No patient data available', 
                    ha='center', va='center', transform=ax1.transAxes)
        
        canvas1 = FigureCanvasTkAgg(fig1, left_frame)
        canvas1.draw()
        canvas1.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Right chart: Appointment Status (REAL data)
        right_frame = tk.Frame(charts_frame, bg='white', relief='ridge', bd=1)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5)
        
        tk.Label(right_frame, text="Appointment Status", 
                font=('Segoe UI', 12, 'bold'), bg='white').pack(pady=5)
        
        fig2 = Figure(figsize=(5, 3.5), dpi=100)
        ax2 = fig2.add_subplot(111)
        
        if not appointments_df.empty and 'status' in appointments_df.columns:
            status_counts = appointments_df['status'].value_counts()
            if not status_counts.empty:
                colors = {'Scheduled': '#fcc128', 'Completed': '#25a94b', 
                         'Cancelled': '#db2e45', 'No-Show': '#6c757d'}
                pie_colors = [colors.get(s, '#6c757d') for s in status_counts.index]
                ax2.pie(status_counts.values, labels=status_counts.index, 
                       autopct='%1.1f%%', colors=pie_colors)
            else:
                ax2.text(0.5, 0.5, 'No appointment data', 
                        ha='center', va='center', transform=ax2.transAxes)
        else:
            ax2.text(0.5, 0.5, 'No appointment data available', 
                    ha='center', va='center', transform=ax2.transAxes)
        
        canvas2 = FigureCanvasTkAgg(fig2, right_frame)
        canvas2.draw()
        canvas2.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
    
    def show_patient_analytics(self):
        """Show patient analytics with REAL data"""
        patients_df = self.get_real_patient_data()
        
        left = tk.Frame(self.content_frame, bg='#f8f9fa')
        left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        
        right = tk.Frame(self.content_frame, bg='#f8f9fa')
        right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5)
        
        # Age Distribution (REAL data)
        age_frame = tk.Frame(left, bg='white', relief='ridge', bd=1)
        age_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        tk.Label(age_frame, text="Age Distribution", 
                font=('Segoe UI', 12, 'bold'), bg='white').pack(pady=5)
        
        fig1 = Figure(figsize=(5, 4), dpi=100)
        ax1 = fig1.add_subplot(111)
        
        if not patients_df.empty and 'age' in patients_df.columns:
            ages = patients_df['age'].dropna()
            if not ages.empty:
                ax1.hist(ages, bins=min(10, len(ages.unique())), 
                        color='#24a3b7', edgecolor='white', alpha=0.7)
                ax1.set_xlabel('Age')
                ax1.set_ylabel('Count')
                ax1.set_title('Age Distribution of Patients')
            else:
                ax1.text(0.5, 0.5, 'No age data available', 
                        ha='center', va='center', transform=ax1.transAxes)
        else:
            ax1.text(0.5, 0.5, 'No patient data available', 
                    ha='center', va='center', transform=ax1.transAxes)
        
        canvas1 = FigureCanvasTkAgg(fig1, age_frame)
        canvas1.draw()
        canvas1.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Gender Breakdown (REAL data)
        gender_frame = tk.Frame(right, bg='white', relief='ridge', bd=1)
        gender_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        tk.Label(gender_frame, text="Gender Breakdown", 
                font=('Segoe UI', 12, 'bold'), bg='white').pack(pady=5)
        
        fig2 = Figure(figsize=(5, 4), dpi=100)
        ax2 = fig2.add_subplot(111)
        
        if not patients_df.empty and 'gender' in patients_df.columns:
            gender_counts = patients_df['gender'].value_counts()
            if not gender_counts.empty:
                bars = ax2.bar(gender_counts.index, gender_counts.values, 
                              color=['#24a3b7', '#25a94b', '#fcc128'])
                ax2.set_ylabel('Count')
                ax2.set_title('Gender Distribution')
                
                for bar in bars:
                    height = bar.get_height()
                    ax2.text(bar.get_x() + bar.get_width()/2., height,
                            f'{int(height)}', ha='center', va='bottom')
            else:
                ax2.text(0.5, 0.5, 'No gender data available', 
                        ha='center', va='center', transform=ax2.transAxes)
        else:
            ax2.text(0.5, 0.5, 'No patient data available', 
                    ha='center', va='center', transform=ax2.transAxes)
        
        canvas2 = FigureCanvasTkAgg(fig2, gender_frame)
        canvas2.draw()
        canvas2.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Patient statistics summary (REAL data)
        stats_frame = tk.Frame(self.content_frame, bg='white', relief='ridge', bd=1)
        stats_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(stats_frame, text="Patient Statistics Summary", 
                font=('Segoe UI', 12, 'bold'), bg='white').pack(pady=5)
        
        stats_text = tk.Text(stats_frame, height=6, font=('Courier', 10), bg='#f8f9fa')
        stats_text.pack(fill=tk.X, padx=20, pady=10)
        
        if not patients_df.empty:
            stats = [
                f"Total Patients: {len(patients_df)}",
                f"Gender Ratio (M:F): {self.get_gender_ratio(patients_df)}",
                f"Average Age: {patients_df['age'].mean():.1f} years" if 'age' in patients_df.columns and not patients_df['age'].isna().all() else "Average Age: N/A",
                f"Age Range: {patients_df['age'].min():.0f} - {patients_df['age'].max():.0f} years" if 'age' in patients_df.columns and not patients_df['age'].isna().all() else "Age Range: N/A"
            ]
            stats_text.insert('1.0', '\n'.join(stats))
        else:
            stats_text.insert('1.0', 'No patient data available')
        stats_text.config(state='disabled')
    
    def get_gender_ratio(self, df):
        """Calculate gender ratio from dataframe"""
        if df.empty or 'gender' not in df.columns:
            return "N/A"
        male = len(df[df['gender'] == 'Male'])
        female = len(df[df['gender'] == 'Female'])
        if female == 0:
            return f"{male}:0"
        return f"{male/female:.1f}:1"
    
    def show_financial_analytics(self):
        """Show financial analytics with REAL data"""
        invoices_df = self.get_real_invoice_data()
        
        if invoices_df.empty:
            # Show message if no invoice data
            msg_frame = tk.Frame(self.content_frame, bg='white', relief='ridge', bd=1)
            msg_frame.pack(fill=tk.BOTH, expand=True, pady=5)
            tk.Label(msg_frame, text="No Invoice Data Available", 
                    font=('Segoe UI', 18, 'bold'), fg='#6c757d', bg='white').pack(expand=True)
            tk.Label(msg_frame, text="Add some invoices to see financial analytics", 
                    font=('Segoe UI', 12), fg='#6c757d', bg='white').pack()
            return
        
        # Revenue Breakdown by Category (REAL data if 'description' column exists)
        pie_frame = tk.Frame(self.content_frame, bg='white', relief='ridge', bd=1)
        pie_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        tk.Label(pie_frame, text="Revenue Breakdown", 
                font=('Segoe UI', 12, 'bold'), bg='white').pack(pady=5)
        
        fig1 = Figure(figsize=(6, 5), dpi=100)
        ax1 = fig1.add_subplot(111)
        
        if 'description' in invoices_df.columns and not invoices_df.empty:
            # Group by description
            revenue_by_category = invoices_df.groupby('description')['amount'].sum()
            if not revenue_by_category.empty:
                ax1.pie(revenue_by_category.values, labels=revenue_by_category.index, 
                       autopct='%1.1f%%', colors=['#24a3b7', '#25a94b', '#fcc128', '#db2e45', '#6c757d'])
                ax1.set_title('Revenue by Category')
            else:
                ax1.text(0.5, 0.5, 'No revenue data', ha='center', va='center', transform=ax1.transAxes)
        else:
            # If no description, show total revenue
            total_revenue = invoices_df['amount'].sum() if 'amount' in invoices_df.columns else 0
            ax1.text(0.5, 0.5, f'Total Revenue: ${total_revenue:,.2f}', 
                    ha='center', va='center', transform=ax1.transAxes, fontsize=14)
        
        canvas1 = FigureCanvasTkAgg(fig1, pie_frame)
        canvas1.draw()
        canvas1.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Revenue Summary
        summary_frame = tk.Frame(self.content_frame, bg='white', relief='ridge', bd=1)
        summary_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(summary_frame, text="Financial Summary", 
                font=('Segoe UI', 12, 'bold'), bg='white').pack(pady=5)
        
        summary_text = tk.Text(summary_frame, height=4, font=('Courier', 10), bg='#f8f9fa')
        summary_text.pack(fill=tk.X, padx=20, pady=10)
        
        if not invoices_df.empty and 'amount' in invoices_df.columns:
            total = invoices_df['amount'].sum()
            avg = invoices_df['amount'].mean()
            count = len(invoices_df)
            paid = invoices_df[invoices_df['status'] == 'Paid']['amount'].sum() if 'status' in invoices_df.columns else 0
            
            summary = [
                f"Total Revenue: ${total:,.2f}",
                f"Average Invoice: ${avg:,.2f}",
                f"Total Invoices: {count}",
                f"Paid Invoices: ${paid:,.2f}"
            ]
            summary_text.insert('1.0', '\n'.join(summary))
        else:
            summary_text.insert('1.0', 'No invoice data available')
        summary_text.config(state='disabled')
    
    def show_appointment_analytics(self):
        """Show appointment analytics with REAL data"""
        appointments_df = self.get_real_appointment_data()
        
        left = tk.Frame(self.content_frame, bg='#f8f9fa')
        left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        
        right = tk.Frame(self.content_frame, bg='#f8f9fa')
        right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5)
        
        # Status Distribution (REAL data)
        status_frame = tk.Frame(left, bg='white', relief='ridge', bd=1)
        status_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        tk.Label(status_frame, text="Appointment Status", 
                font=('Segoe UI', 12, 'bold'), bg='white').pack(pady=5)
        
        fig1 = Figure(figsize=(5, 4), dpi=100)
        ax1 = fig1.add_subplot(111)
        
        if not appointments_df.empty and 'status' in appointments_df.columns:
            status_counts = appointments_df['status'].value_counts()
            if not status_counts.empty:
                colors = {'Scheduled': '#fcc128', 'Completed': '#25a94b', 
                         'Cancelled': '#db2e45', 'No-Show': '#6c757d'}
                pie_colors = [colors.get(s, '#6c757d') for s in status_counts.index]
                ax1.pie(status_counts.values, labels=status_counts.index, 
                       autopct='%1.1f%%', colors=pie_colors)
                ax1.set_title('Appointment Status Distribution')
            else:
                ax1.text(0.5, 0.5, 'No appointment data', 
                        ha='center', va='center', transform=ax1.transAxes)
        else:
            ax1.text(0.5, 0.5, 'No appointment data available', 
                    ha='center', va='center', transform=ax1.transAxes)
        
        canvas1 = FigureCanvasTkAgg(fig1, status_frame)
        canvas1.draw()
        canvas1.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Appointment Count (REAL data)
        count_frame = tk.Frame(right, bg='white', relief='ridge', bd=1)
        count_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        tk.Label(count_frame, text="Appointment Statistics", 
                font=('Segoe UI', 12, 'bold'), bg='white').pack(pady=5)
        
        fig2 = Figure(figsize=(5, 4), dpi=100)
        ax2 = fig2.add_subplot(111)
        
        if not appointments_df.empty:
            # Show counts by doctor or status
            if 'doctor_name' in appointments_df.columns:
                doctor_counts = appointments_df['doctor_name'].value_counts()
                if not doctor_counts.empty:
                    ax2.bar(doctor_counts.index[:min(5, len(doctor_counts))], 
                           doctor_counts.values[:min(5, len(doctor_counts))],
                           color='#24a3b7', alpha=0.7)
                    ax2.set_xlabel('Doctor')
                    ax2.set_ylabel('Appointments')
                    ax2.set_title('Appointments by Doctor')
                    ax2.tick_params(axis='x', rotation=45)
                else:
                    ax2.text(0.5, 0.5, 'No doctor data', 
                            ha='center', va='center', transform=ax2.transAxes)
            else:
                total = len(appointments_df)
                ax2.text(0.5, 0.5, f'Total Appointments: {total}', 
                        ha='center', va='center', transform=ax2.transAxes, fontsize=14)
        else:
            ax2.text(0.5, 0.5, 'No appointment data available', 
                    ha='center', va='center', transform=ax2.transAxes)
        
        canvas2 = FigureCanvasTkAgg(fig2, count_frame)
        canvas2.draw()
        canvas2.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
    
    def show_trend_analytics(self):
        """Show trend analytics with REAL data"""
        # Get real data for trends
        patients_df = self.get_real_patient_data()
        appointments_df = self.get_real_appointment_data()
        invoices_df = self.get_real_invoice_data()
        
        forecast_frame = tk.Frame(self.content_frame, bg='white', relief='ridge', bd=1)
        forecast_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        tk.Label(forecast_frame, text="Data Overview & Trends", 
                font=('Segoe UI', 14, 'bold'), bg='white').pack(pady=10)
        
        fig = Figure(figsize=(10, 5), dpi=100)
        ax = fig.add_subplot(111)
        
        # Show real data counts
        total_patients = len(patients_df)
        total_appointments = len(appointments_df)
        total_revenue = invoices_df['amount'].sum() if not invoices_df.empty and 'amount' in invoices_df.columns else 0
        
        # Create a bar chart showing data counts
        categories = ['Patients', 'Appointments']
        values = [total_patients, total_appointments]
        
        if total_revenue > 0:
            categories.append('Revenue ($)')
            values.append(total_revenue)
        
        bars = ax.bar(categories, values, color=['#24a3b7', '#fcc128', '#25a94b'])
        ax.set_title('CLINICOM Data Overview')
        ax.set_ylabel('Count / Amount')
        
        # Add value labels on bars
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{height:,.0f}', ha='center', va='bottom')
        
        canvas = FigureCanvasTkAgg(fig, forecast_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Detailed stats summary
        stats_frame = tk.Frame(self.content_frame, bg='white', relief='ridge', bd=1)
        stats_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(stats_frame, text="System Statistics", 
                font=('Segoe UI', 12, 'bold'), bg='white').pack(pady=5)
        
        stats_text = tk.Text(stats_frame, height=6, font=('Courier', 10), bg='#f8f9fa')
        stats_text.pack(fill=tk.X, padx=20, pady=10)
        
        stats = [
            f"Total Patients: {total_patients}",
            f"Total Appointments: {total_appointments}",
            f"Total Revenue: ${total_revenue:,.2f}",
            f"Total Doctors: {len(self.db.fetch_all('SELECT * FROM doctors'))}",
            f"Total Prescriptions: {len(self.db.fetch_all('SELECT * FROM prescriptions'))}",
            f"Total Lab Tests: {len(self.db.fetch_all('SELECT * FROM lab_tests'))}",
            f"Total Invoices: {len(invoices_df)}",
            f"Total Documents: {len(self.db.fetch_all('SELECT * FROM documents'))}"
        ]
        stats_text.insert('1.0', '\n'.join(stats))
        stats_text.config(state='disabled')
    
    def export_report(self):
        """Export current report"""
        try:
            filename = f"analytics_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            plt.savefig(filename, dpi=300, bbox_inches='tight')
            messagebox.showinfo("Success", f"Report exported to {filename}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export: {str(e)}")