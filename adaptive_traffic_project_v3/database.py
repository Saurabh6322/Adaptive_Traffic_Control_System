"""
Database module for user management
Simple SQLite database for storing user credentials
"""

import sqlite3
import hashlib
import os
from datetime import datetime

class UserDatabase:
    """
    Simple user database using SQLite
    Stores user ID and password with basic security
    """
    
    def __init__(self, db_path="users.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize database and create tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_login TIMESTAMP,
                is_active BOOLEAN DEFAULT 1
            )
        ''')
        
        # Create admin user if not exists
        cursor.execute('SELECT COUNT(*) FROM users WHERE username = ?', ('admin',))
        if cursor.fetchone()[0] == 0:
            admin_hash = self.hash_password('admin123')
            cursor.execute('''
                INSERT INTO users (username, password_hash) 
                VALUES (?, ?)
            ''', ('admin', admin_hash))
        
        conn.commit()
        conn.close()
    
    def hash_password(self, password):
        """Hash password using SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def create_user(self, username, password):
        """Create a new user"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Check if user already exists
            cursor.execute('SELECT COUNT(*) FROM users WHERE username = ?', (username,))
            if cursor.fetchone()[0] > 0:
                return {"success": False, "message": "Username already exists"}
            
            # Hash password and insert user
            password_hash = self.hash_password(password)
            cursor.execute('''
                INSERT INTO users (username, password_hash) 
                VALUES (?, ?)
            ''', (username, password_hash))
            
            conn.commit()
            conn.close()
            
            return {"success": True, "message": "User created successfully"}
            
        except Exception as e:
            return {"success": False, "message": f"Error creating user: {str(e)}"}
    
    def authenticate_user(self, username, password):
        """Authenticate user login"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            password_hash = self.hash_password(password)
            cursor.execute('''
                SELECT id, username, is_active FROM users 
                WHERE username = ? AND password_hash = ? AND is_active = 1
            ''', (username, password_hash))
            
            user = cursor.fetchone()
            
            if user:
                # Update last login
                cursor.execute('''
                    UPDATE users SET last_login = CURRENT_TIMESTAMP 
                    WHERE id = ?
                ''', (user[0],))
                conn.commit()
                
                conn.close()
                return {"success": True, "user_id": user[0], "username": user[1]}
            else:
                conn.close()
                return {"success": False, "message": "Invalid username or password"}
                
        except Exception as e:
            return {"success": False, "message": f"Authentication error: {str(e)}"}
    
    def get_user_by_id(self, user_id):
        """Get user information by ID"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT id, username, created_at, last_login, is_active 
                FROM users WHERE id = ?
            ''', (user_id,))
            
            user = cursor.fetchone()
            conn.close()
            
            if user:
                return {
                    "id": user[0],
                    "username": user[1],
                    "created_at": user[2],
                    "last_login": user[3],
                    "is_active": user[4]
                }
            return None
            
        except Exception as e:
            return None
    
    def get_all_users(self):
        """Get all users (admin function)"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT id, username, created_at, last_login, is_active 
                FROM users ORDER BY created_at DESC
            ''')
            
            users = cursor.fetchall()
            conn.close()
            
            return [
                {
                    "id": user[0],
                    "username": user[1],
                    "created_at": user[2],
                    "last_login": user[3],
                    "is_active": user[4]
                }
                for user in users
            ]
            
        except Exception as e:
            return []
    
    def update_user_password(self, username, old_password, new_password):
        """Update user password"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Verify old password
            old_hash = self.hash_password(old_password)
            cursor.execute('''
                SELECT id FROM users 
                WHERE username = ? AND password_hash = ?
            ''', (username, old_hash))
            
            if not cursor.fetchone():
                conn.close()
                return {"success": False, "message": "Current password is incorrect"}
            
            # Update password
            new_hash = self.hash_password(new_password)
            cursor.execute('''
                UPDATE users SET password_hash = ? 
                WHERE username = ?
            ''', (new_hash, username))
            
            conn.commit()
            conn.close()
            
            return {"success": True, "message": "Password updated successfully"}
            
        except Exception as e:
            return {"success": False, "message": f"Error updating password: {str(e)}"}
    
    def deactivate_user(self, username):
        """Deactivate user account"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE users SET is_active = 0 
                WHERE username = ?
            ''', (username,))
            
            conn.commit()
            conn.close()
            
            return {"success": True, "message": "User deactivated successfully"}
            
        except Exception as e:
            return {"success": False, "message": f"Error deactivating user: {str(e)}"}
    
    def get_user_stats(self):
        """Get database statistics"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Total users
            cursor.execute('SELECT COUNT(*) FROM users')
            total_users = cursor.fetchone()[0]
            
            # Active users
            cursor.execute('SELECT COUNT(*) FROM users WHERE is_active = 1')
            active_users = cursor.fetchone()[0]
            
            # Recent logins (last 24 hours)
            cursor.execute('''
                SELECT COUNT(*) FROM users 
                WHERE last_login > datetime('now', '-1 day')
            ''')
            recent_logins = cursor.fetchone()[0]
            
            conn.close()
            
            return {
                "total_users": total_users,
                "active_users": active_users,
                "recent_logins": recent_logins,
                "database_path": self.db_path
            }
            
        except Exception as e:
            return {"error": str(e)}

# Global database instance
user_db = UserDatabase()
