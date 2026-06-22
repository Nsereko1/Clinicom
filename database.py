import os

class DatabaseManager:
    """Handles mocked database connections and queries."""
    
    # Class-level variables to hold in-memory state across instances
    mock_patients = [
        {'patient_id': 1, 'full_name': 'John Doe', 'dob': '1990-01-01', 'gender': 'Male', 'contact_info': '123-456-7890', 'address': '123 Main St'},
        {'patient_id': 2, 'full_name': 'Jane Smith', 'dob': '1985-05-15', 'gender': 'Female', 'contact_info': '098-765-4321', 'address': '456 Oak Ave'}
    ]
    mock_appointments = [
        {'appointment_id': 1, 'patient_id': 1, 'patient_name': 'John Doe', 'doctor_name': 'Dr. Smith', 'appointment_date': '2026-06-20 10:00', 'status': 'Scheduled', 'notes': 'Regular checkup'},
        {'appointment_id': 2, 'patient_id': 2, 'patient_name': 'Jane Smith', 'doctor_name': 'Dr. Johnson', 'appointment_date': '2026-06-22 14:30', 'status': 'Scheduled', 'notes': 'Follow-up visit'}
    ]
    mock_doctors = [
        {'doctor_id': 1, 'full_name': 'Dr. Sarah Johnson', 'specialty': 'Cardiology', 'contact': '555-0101', 'email': 'sarah.j@hospital.com', 'hours': '9AM-5PM'},
        {'doctor_id': 2, 'full_name': 'Dr. Michael Chen', 'specialty': 'Neurology', 'contact': '555-0102', 'email': 'michael.c@hospital.com', 'hours': '8AM-4PM'},
        {'doctor_id': 3, 'full_name': 'Dr. Emily Rodriguez', 'specialty': 'Pediatrics', 'contact': '555-0103', 'email': 'emily.r@hospital.com', 'hours': '10AM-6PM'},
        {'doctor_id': 4, 'full_name': 'Dr. James Wilson', 'specialty': 'Orthopedics', 'contact': '555-0104', 'email': 'james.w@hospital.com', 'hours': '9AM-5PM'},
        {'doctor_id': 5, 'full_name': 'Dr. Lisa Park', 'specialty': 'Dermatology', 'contact': '555-0105', 'email': 'lisa.p@hospital.com', 'hours': '8AM-4PM'},
        {'doctor_id': 6, 'full_name': 'Dr. Robert Taylor', 'specialty': 'Psychiatry', 'contact': '555-0106', 'email': 'robert.t@hospital.com', 'hours': '9AM-5PM'},
        {'doctor_id': 7, 'full_name': 'Dr. Maria Garcia', 'specialty': 'Obstetrics', 'contact': '555-0107', 'email': 'maria.g@hospital.com', 'hours': '10AM-6PM'},
        {'doctor_id': 8, 'full_name': 'Dr. David Kim', 'specialty': 'Ophthalmology', 'contact': '555-0108', 'email': 'david.k@hospital.com', 'hours': '9AM-5PM'}
    ]
    mock_prescriptions = [
        {'prescription_id': 1, 'patient_id': 1, 'patient_name': 'John Doe', 'doctor_name': 'Dr. Smith', 'medication': 'Amoxicillin 500mg', 'dosage': '1 tablet 3x daily', 'date': '2026-06-15'},
        {'prescription_id': 2, 'patient_id': 2, 'patient_name': 'Jane Smith', 'doctor_name': 'Dr. Johnson', 'medication': 'Lisinopril 10mg', 'dosage': '1 tablet daily', 'date': '2026-06-16'},
        {'prescription_id': 3, 'patient_id': 1, 'patient_name': 'John Doe', 'doctor_name': 'Dr. Chen', 'medication': 'Metformin 500mg', 'dosage': '1 tablet 2x daily', 'date': '2026-06-17'}
    ]
    mock_lab_tests = [
        {'test_id': 1, 'patient_id': 1, 'patient_name': 'John Doe', 'test_name': 'Complete Blood Count', 'date': '2026-06-10', 'result': 'Normal', 'notes': ''},
        {'test_id': 2, 'patient_id': 2, 'patient_name': 'Jane Smith', 'test_name': 'Lipid Panel', 'date': '2026-06-12', 'result': 'Abnormal', 'notes': 'Elevated cholesterol'},
        {'test_id': 3, 'patient_id': 1, 'patient_name': 'John Doe', 'test_name': 'Liver Function', 'date': '2026-06-14', 'result': 'Normal', 'notes': ''}
    ]
    mock_invoices = [
        {'invoice_id': 1, 'patient_id': 1, 'patient_name': 'John Doe', 'amount': 250.00, 'date': '2026-06-01', 'status': 'Paid', 'description': 'Consultation fee'},
        {'invoice_id': 2, 'patient_id': 2, 'patient_name': 'Jane Smith', 'amount': 180.00, 'date': '2026-06-05', 'status': 'Pending', 'description': 'Lab tests'},
        {'invoice_id': 3, 'patient_id': 1, 'patient_name': 'John Doe', 'amount': 320.00, 'date': '2026-06-08', 'status': 'Paid', 'description': 'Surgery consultation'}
    ]
    mock_case_history = [
        {'case_id': 1, 'patient_id': 1, 'patient_name': 'John Doe', 'diagnosis': 'Hypertension', 'treatment': 'Lisinopril', 'date': '2026-05-10', 'notes': 'Blood pressure controlled'},
        {'case_id': 2, 'patient_id': 2, 'patient_name': 'Jane Smith', 'diagnosis': 'Diabetes Type 2', 'treatment': 'Metformin', 'date': '2026-05-15', 'notes': 'Monitoring glucose levels'}
    ]
    mock_documents = [
        {'doc_id': 1, 'patient_id': 1, 'patient_name': 'John Doe', 'doc_name': 'Lab Results', 'doc_type': 'PDF', 'date': '2026-06-10', 'description': 'Complete Blood Count results'},
        {'doc_id': 2, 'patient_id': 2, 'patient_name': 'Jane Smith', 'doc_name': 'X-Ray', 'doc_type': 'Image', 'date': '2026-06-12', 'description': 'Chest X-Ray'},
        {'doc_id': 3, 'patient_id': 1, 'patient_name': 'John Doe', 'doc_name': 'Prescription', 'doc_type': 'PDF', 'date': '2026-06-15', 'description': 'Amoxicillin prescription'}
    ]
    
    next_patient_id = 3
    next_appointment_id = 3
    next_doctor_id = 9
    next_prescription_id = 4
    next_test_id = 4
    next_invoice_id = 4
    next_case_id = 3
    next_doc_id = 4

    def __init__(self):
        pass

    def connect(self):
        """Mocks establishing a connection."""
        return True

    def disconnect(self):
        """Mocks closing the database connection."""
        pass

    def execute_query(self, query, params=None):
        """Mocks executing an INSERT, UPDATE, or DELETE query."""
        query_lower = query.lower()
        
        if "insert into patients" in query_lower:
            new_patient = {
                'patient_id': DatabaseManager.next_patient_id,
                'full_name': params[0],
                'dob': params[1],
                'gender': params[2],
                'contact_info': params[3],
                'address': params[4]
            }
            DatabaseManager.mock_patients.append(new_patient)
            DatabaseManager.next_patient_id += 1
            return new_patient['patient_id']
            
        elif "insert into appointments" in query_lower:
            patient_name = f"Patient {params[0]}"
            for p in DatabaseManager.mock_patients:
                if str(p['patient_id']) == str(params[0]):
                    patient_name = p['full_name']
                    break
                    
            new_apt = {
                'appointment_id': DatabaseManager.next_appointment_id,
                'patient_id': int(params[0]),
                'patient_name': patient_name,
                'doctor_name': params[1],
                'appointment_date': params[2],
                'status': 'Scheduled',
                'notes': params[3] if len(params) > 3 else ''
            }
            DatabaseManager.mock_appointments.append(new_apt)
            DatabaseManager.next_appointment_id += 1
            return new_apt['appointment_id']
            
        elif "insert into doctors" in query_lower:
            new_doctor = {
                'doctor_id': DatabaseManager.next_doctor_id,
                'full_name': params[0],
                'specialty': params[1],
                'contact': params[2],
                'email': params[3],
                'hours': params[4] if len(params) > 4 else '9AM-5PM'
            }
            DatabaseManager.mock_doctors.append(new_doctor)
            DatabaseManager.next_doctor_id += 1
            return new_doctor['doctor_id']
            
        elif "insert into prescriptions" in query_lower:
            new_prescription = {
                'prescription_id': DatabaseManager.next_prescription_id,
                'patient_id': int(params[0]),
                'patient_name': params[1],
                'doctor_name': params[2],
                'medication': params[3],
                'dosage': params[4],
                'date': params[5]
            }
            DatabaseManager.mock_prescriptions.append(new_prescription)
            DatabaseManager.next_prescription_id += 1
            return new_prescription['prescription_id']
            
        elif "insert into lab_tests" in query_lower:
            new_test = {
                'test_id': DatabaseManager.next_test_id,
                'patient_id': int(params[0]),
                'patient_name': params[1],
                'test_name': params[2],
                'date': params[3],
                'result': params[4],
                'notes': params[5] if len(params) > 5 else ''
            }
            DatabaseManager.mock_lab_tests.append(new_test)
            DatabaseManager.next_test_id += 1
            return new_test['test_id']
            
        elif "insert into invoices" in query_lower:
            new_invoice = {
                'invoice_id': DatabaseManager.next_invoice_id,
                'patient_id': int(params[0]),
                'patient_name': params[1],
                'amount': float(params[2]),
                'date': params[3],
                'status': params[4],
                'description': params[5] if len(params) > 5 else ''
            }
            DatabaseManager.mock_invoices.append(new_invoice)
            DatabaseManager.next_invoice_id += 1
            return new_invoice['invoice_id']
        
        elif "insert into documents" in query_lower:
            new_doc = {
                'doc_id': DatabaseManager.next_doc_id,
                'patient_id': int(params[0]),
                'patient_name': params[1],
                'doc_name': params[2],
                'doc_type': params[3],
                'date': params[4],
                'description': params[5] if len(params) > 5 else ''
            }
            DatabaseManager.mock_documents.append(new_doc)
            DatabaseManager.next_doc_id += 1
            return new_doc['doc_id']
            
        return 1

    def fetch_all(self, query, params=None):
        """Mocks executing a SELECT query and returns results."""
        query_lower = query.lower()
        
        if "patients" in query_lower and "join" not in query_lower:
            return DatabaseManager.mock_patients
        elif "appointments" in query_lower:
            return DatabaseManager.mock_appointments
        elif "doctors" in query_lower:
            return DatabaseManager.mock_doctors
        elif "prescriptions" in query_lower:
            return DatabaseManager.mock_prescriptions
        elif "lab_tests" in query_lower or "lab tests" in query_lower:
            return DatabaseManager.mock_lab_tests
        elif "invoices" in query_lower:
            return DatabaseManager.mock_invoices
        elif "case_history" in query_lower:
            return DatabaseManager.mock_case_history
        elif "documents" in query_lower:
            return DatabaseManager.mock_documents
        return []

    def fetch_one(self, query, params=None):
        """Mocks executing a SELECT query and returns a single result."""
        if "users" in query.lower():
            return {'id': 1, 'username': 'admin', 'password_hash': 'mock', 'role': 'Admin'}
        return None
    
    def get_count(self, table_name):
        """Get count of records in a table."""
        if table_name == "patients":
            return len(DatabaseManager.mock_patients)
        elif table_name == "appointments":
            return len(DatabaseManager.mock_appointments)
        elif table_name == "doctors":
            return len(DatabaseManager.mock_doctors)
        elif table_name == "prescriptions":
            return len(DatabaseManager.mock_prescriptions)
        elif table_name == "lab_tests":
            return len(DatabaseManager.mock_lab_tests)
        elif table_name == "invoices":
            return len(DatabaseManager.mock_invoices)
        elif table_name == "case_history":
            return len(DatabaseManager.mock_case_history)
        elif table_name == "documents":
            return len(DatabaseManager.mock_documents)
        return 0