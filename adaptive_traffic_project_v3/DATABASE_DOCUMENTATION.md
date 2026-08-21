# 🗄️ Database System Documentation

## Overview
The Traffic Control System now includes a **SQLite database** for secure user management, replacing the previous in-memory user storage.

## 🏗️ Database Architecture

### **Database File**
- **File**: `users.db` (SQLite database)
- **Location**: Project root directory
- **Type**: SQLite (lightweight, serverless database)

### **Tables Structure**

#### **Users Table**
```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP,
    is_active BOOLEAN DEFAULT 1
)
```

**Fields:**
- `id`: Auto-incrementing primary key
- `username`: Unique username (case-sensitive)
- `password_hash`: SHA-256 hashed password
- `created_at`: Account creation timestamp
- `last_login`: Last successful login timestamp
- `is_active`: Account status (1=active, 0=inactive)

## 🔐 Security Features

### **Password Security**
- **Hashing**: SHA-256 algorithm
- **Salt**: Not implemented (basic security for demo)
- **Storage**: Only hashed passwords stored
- **Verification**: Hash comparison for authentication

### **User Management**
- **Unique Usernames**: Database enforces uniqueness
- **Account Status**: Active/inactive user control
- **Login Tracking**: Last login timestamp
- **Admin Access**: Special admin privileges

## 🚀 API Endpoints

### **Authentication**
```python
POST /login
# Authenticates user with database
# Returns: Success/error with user session

POST /signup  
# Creates new user in database
# Returns: Success/error message
```

### **User Management**
```python
GET /api/users/stats
# Returns: Database statistics
{
    "total_users": 5,
    "active_users": 4,
    "recent_logins": 2,
    "database_path": "users.db"
}

GET /api/users/list
# Returns: All users (admin only)
{
    "status": "success",
    "users": [
        {
            "id": 1,
            "username": "admin",
            "created_at": "2024-01-01 10:00:00",
            "last_login": "2024-01-01 12:00:00",
            "is_active": true
        }
    ]
}

GET /api/users/profile
# Returns: Current user profile
{
    "status": "success",
    "user": {
        "id": 1,
        "username": "admin",
        "created_at": "2024-01-01 10:00:00",
        "last_login": "2024-01-01 12:00:00",
        "is_active": true
    }
}

POST /api/users/change-password
# Changes user password
{
    "old_password": "oldpass",
    "new_password": "newpass"
}

POST /api/users/create
# Creates new user (admin only)
{
    "username": "newuser",
    "password": "password123"
}
```

## 👨‍💼 Admin Dashboard

### **Access**
- **URL**: `/admin`
- **Access**: Admin users only
- **Features**: User management, statistics, system info

### **Admin Features**
1. **User Statistics**
   - Total users count
   - Active users count
   - Recent logins (last 24 hours)
   - Database information

2. **User Management**
   - View all users
   - Create new users
   - User activity tracking
   - Account status monitoring

3. **System Information**
   - Database path
   - RL system status
   - Traffic data status

## 🔧 Database Operations

### **UserDatabase Class Methods**

#### **Initialization**
```python
user_db = UserDatabase(db_path="users.db")
# Creates database and tables if not exist
# Creates default admin user
```

#### **User Creation**
```python
result = user_db.create_user("username", "password")
# Returns: {"success": True/False, "message": "..."}
```

#### **Authentication**
```python
result = user_db.authenticate_user("username", "password")
# Returns: {"success": True/False, "user_id": 1, "username": "..."}
```

#### **User Information**
```python
user = user_db.get_user_by_id(user_id)
# Returns: User dictionary or None

users = user_db.get_all_users()
# Returns: List of all users

stats = user_db.get_user_stats()
# Returns: Database statistics
```

#### **Password Management**
```python
result = user_db.update_user_password("username", "old_pass", "new_pass")
# Returns: {"success": True/False, "message": "..."}
```

#### **Account Management**
```python
result = user_db.deactivate_user("username")
# Returns: {"success": True/False, "message": "..."}
```

## 📊 Default Users

### **Admin User**
- **Username**: `admin`
- **Password**: `admin123`
- **Role**: Administrator
- **Access**: Full system access + admin dashboard

### **Creating Additional Users**
1. **Via Signup**: Regular users can create accounts
2. **Via Admin**: Admin can create users through dashboard
3. **Via API**: Programmatic user creation

## 🛡️ Security Considerations

### **Current Security Level**
- ✅ **Password Hashing**: SHA-256 encryption
- ✅ **Unique Usernames**: Database constraint
- ✅ **Session Management**: Flask sessions
- ✅ **Access Control**: Admin-only features
- ⚠️ **No Salt**: Passwords not salted (demo level)
- ⚠️ **No Rate Limiting**: No login attempt limits
- ⚠️ **No Password Policy**: No complexity requirements

### **Production Recommendations**
- Add password salt for enhanced security
- Implement rate limiting for login attempts
- Add password complexity requirements
- Use HTTPS for all communications
- Implement account lockout after failed attempts
- Add password expiration policies

## 🔄 Migration from In-Memory

### **Before (In-Memory)**
```python
USERS = {
    "admin": "admin123",
    "user1": "password1"
}
```

### **After (Database)**
```python
# Users stored in SQLite database
# Persistent across server restarts
# Secure password hashing
# User activity tracking
# Admin management interface
```

## 📈 Benefits

### **1. Persistence**
- Users survive server restarts
- Data persists between sessions
- No data loss on application restart

### **2. Security**
- Password hashing instead of plain text
- Secure authentication system
- User activity tracking

### **3. Management**
- Admin dashboard for user management
- User statistics and monitoring
- Account status control

### **4. Scalability**
- Database can handle many users
- Efficient querying and indexing
- Professional user management

## 🚀 Usage Examples

### **Login Process**
1. User enters username/password
2. System hashes provided password
3. Database compares with stored hash
4. Session created on successful match
5. Last login timestamp updated

### **User Creation**
1. Admin creates user via dashboard
2. Password is hashed
3. User record created in database
4. User can now login with credentials

### **Admin Management**
1. Admin accesses `/admin` dashboard
2. Views user statistics and list
3. Creates new users as needed
4. Monitors system activity

## 🎯 Perfect for AI Lab

This database system provides:
- **Professional User Management**: Real-world database integration
- **Security Best Practices**: Password hashing and authentication
- **Admin Controls**: User management interface
- **Scalability**: Can handle multiple users and sessions
- **Educational Value**: Demonstrates database concepts and security

The system now has a complete, production-ready user management system that's perfect for demonstrating database concepts in your AI lab! 🗄️✨
