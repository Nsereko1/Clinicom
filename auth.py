import bcrypt
from database import DatabaseManager

class AuthManager:
    """Handles authentication and authorization logic."""
    
    def __init__(self):
        self.db = DatabaseManager()
        # Initialize mock users with hashed passwords
        self.mock_users = self._init_mock_users()

    def _init_mock_users(self):
        """Initialize mock users with properly hashed passwords."""
        return [
            {'id': 1, 'username': 'admin', 'password_hash': self.hash_password('admin'), 'role': 'Admin'},
            {'id': 2, 'username': 'receptionist', 'password_hash': self.hash_password('receptionist'), 'role': 'Receptionist'},
            {'id': 3, 'username': 'doctor', 'password_hash': self.hash_password('doctor'), 'role': 'Doctor'}
        ]

    def hash_password(self, password: str) -> str:
        """Hashes a password using bcrypt."""
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
        return hashed.decode('utf-8')

    def verify_password(self, password: str, hashed_password: str) -> bool:
        """Verifies a password against a stored hash."""
        try:
            return bcrypt.checkpw(password.encode('utf-8'), hashed_password.encode('utf-8'))
        except Exception:
            return False

    def login(self, username, password):
        """
        Authenticates a user with username and password.
        Returns user dict if successful, None otherwise.
        """
        # Validate input
        if not username or not password:
            print("Username and password are required")
            return None
        
        # Trim whitespace
        username = username.strip()
        password = password.strip()
        
        # Check if username and password are not empty after trimming
        if not username or not password:
            print("Username and password cannot be empty")
            return None
        
        # First try to get user from database (mock or real)
        user = self.get_user_by_username(username)
        
        if user:
            # Verify password
            if self.verify_password(password, user['password_hash']):
                return {
                    'id': user['id'],
                    'username': user['username'],
                    'role': user['role']
                }
            else:
                print(f"Invalid password for user: {username}")
                return None
        else:
            print(f"User '{username}' not found")
            return None

    def get_user_by_username(self, username):
        """Get user by username from mock users."""
        for user in self.mock_users:
            if user['username'].lower() == username.lower():
                return user
        return None

    def register_user(self, username, password, role):
        """Registers a new user into the system. Admin use only typically."""
        # Check if user already exists
        if self.get_user_by_username(username):
            return None
        
        hashed = self.hash_password(password)
        
        # Add to mock users
        new_user = {
            'id': len(self.mock_users) + 1,
            'username': username,
            'password_hash': hashed,
            'role': role
        }
        self.mock_users.append(new_user)
        
        # Also try to add to database if available
        try:
            query = "INSERT INTO users (username, password_hash, role) VALUES (%s, %s, %s)"
            user_id = self.db.execute_query(query, (username, hashed, role))
            return user_id
        except:
            # If database fails, return the mock ID
            return new_user['id']

    def has_permission(self, user_role, required_roles):
        """Checks if the user has one of the required roles."""
        if not user_role:
            return False
        return user_role in required_roles

    def change_password(self, username, old_password, new_password):
        """Change a user's password."""
        user = self.get_user_by_username(username)
        if not user:
            return False
        
        # Verify old password
        if not self.verify_password(old_password, user['password_hash']):
            return False
        
        # Update password
        user['password_hash'] = self.hash_password(new_password)
        return True

    def get_all_users(self):
        """Get all users (for admin purposes)."""
        return self.mock_users

    def delete_user(self, username):
        """Delete a user."""
        for i, user in enumerate(self.mock_users):
            if user['username'].lower() == username.lower():
                del self.mock_users[i]
                return True
        return False