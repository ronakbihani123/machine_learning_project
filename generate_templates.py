#!/usr/bin/env python3
"""
Template Generator for Multi-Disease Prediction System
Creates basic HTML templates for auth and admin pages
"""

import os

# Base HTML template
BASE_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title} - Disease Prediction System</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
            padding: 20px;
        }}
        .container {{
            background: white;
            padding: 40px;
            border-radius: 10px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
            width: 100%;
            max-width: {max_width};
        }}
        h1, h2 {{
            color: #333;
            margin-bottom: 20px;
        }}
        .form-group {{
            margin-bottom: 20px;
        }}
        label {{
            display: block;
            margin-bottom: 5px;
            color: #555;
            font-weight: 500;
        }}
        input, select, textarea {{
            width: 100%;
            padding: 12px;
            border: 1px solid #ddd;
            border-radius: 5px;
            font-size: 14px;
        }}
        input:focus, select:focus, textarea:focus {{
            outline: none;
            border-color: #667eea;
        }}
        button {{
            width: 100%;
            padding: 12px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            border-radius: 5px;
            font-size: 16px;
            cursor: pointer;
            transition: transform 0.2s;
        }}
        button:hover {{
            transform: translateY(-2px);
        }}
        .links {{
            text-align: center;
            margin-top: 20px;
        }}
        .links a {{
            color: #667eea;
            text-decoration: none;
        }}
        .links a:hover {{
            text-decoration: underline;
        }}
        .alert {{
            padding: 12px;
            border-radius: 5px;
            margin-bottom: 20px;
        }}
        .alert-success {{
            background: #d4edda;
            color: #155724;
            border: 1px solid #c3e6cb;
        }}
        .alert-danger {{
            background: #f8d7da;
            color: #721c24;
            border: 1px solid #f5c6cb;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin-top: 20px;
        }}
        th, td {{
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }}
        th {{
            background: #f8f9fa;
            font-weight: 600;
        }}
        .badge {{
            padding: 4px 8px;
            border-radius: 3px;
            font-size: 12px;
            font-weight: 500;
        }}
        .badge-success {{
            background: #d4edda;
            color: #155724;
        }}
        .badge-danger {{
            background: #f8d7da;
            color: #721c24;
        }}
        nav {{
            background: white;
            padding: 15px;
            margin-bottom: 20px;
            border-radius: 5px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }}
        nav a {{
            color: #667eea;
            text-decoration: none;
            margin: 0 10px;
        }}
    </style>
</head>
<body>
    {content}
</body>
</html>
"""

# Template definitions
TEMPLATES = {
    'auth/login.html': {
        'title': 'Login',
        'max_width': '400px',
        'content': '''
    <div class="container">
        <h2>🔐 Login</h2>
        <div id="alert" style="display:none;" class="alert"></div>
        <form id="loginForm">
            <div class="form-group">
                <label for="email">Email</label>
                <input type="email" id="email" name="email" required>
            </div>
            <div class="form-group">
                <label for="password">Password</label>
                <input type="password" id="password" name="password" required>
            </div>
            <button type="submit">Login</button>
        </form>
        <div class="links">
            <p>Don't have an account? <a href="/auth/register">Register</a></p>
            <p><a href="/auth/forgot-password">Forgot Password?</a></p>
            <p><a href="/">← Back to Home</a></p>
        </div>
    </div>
    <script>
        document.getElementById('loginForm').addEventListener('submit', async (e) => {
            e.preventDefault();
            const formData = new FormData(e.target);
            const data = Object.fromEntries(formData);
            
            try {
                const response = await fetch('/auth/login', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify(data)
                });
                const result = await response.json();
                
                if (result.success) {
                    window.location.href = result.redirect;
                } else {
                    const alert = document.getElementById('alert');
                    alert.className = 'alert alert-danger';
                    alert.textContent = result.error;
                    alert.style.display = 'block';
                }
            } catch (error) {
                alert('An error occurred. Please try again.');
            }
        });
    </script>
'''
    },
    
    'auth/register.html': {
        'title': 'Register',
        'max_width': '400px',
        'content': '''
    <div class="container">
        <h2>📝 Register</h2>
        <div id="alert" style="display:none;" class="alert"></div>
        <form id="registerForm">
            <div class="form-group">
                <label for="name">Full Name</label>
                <input type="text" id="name" name="name" required>
            </div>
            <div class="form-group">
                <label for="email">Email</label>
                <input type="email" id="email" name="email" required>
            </div>
            <div class="form-group">
                <label for="phone">Phone (Optional)</label>
                <input type="tel" id="phone" name="phone">
            </div>
            <div class="form-group">
                <label for="password">Password</label>
                <input type="password" id="password" name="password" required minlength="8">
            </div>
            <button type="submit">Register</button>
        </form>
        <div class="links">
            <p>Already have an account? <a href="/auth/login">Login</a></p>
            <p><a href="/">← Back to Home</a></p>
        </div>
    </div>
    <script>
        document.getElementById('registerForm').addEventListener('submit', async (e) => {
            e.preventDefault();
            const formData = new FormData(e.target);
            const data = Object.fromEntries(formData);
            
            try {
                const response = await fetch('/auth/register', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify(data)
                });
                const result = await response.json();
                
                const alert = document.getElementById('alert');
                if (result.success) {
                    alert.className = 'alert alert-success';
                    alert.textContent = result.message;
                    alert.style.display = 'block';
                    document.getElementById('registerForm').reset();
                } else {
                    alert.className = 'alert alert-danger';
                    alert.textContent = result.error;
                    alert.style.display = 'block';
                }
            } catch (error) {
                alert('An error occurred. Please try again.');
            }
        });
    </script>
'''
    },
    
    'admin/dashboard.html': {
        'title': 'Admin Dashboard',
        'max_width': '1200px',
        'content': '''
    <nav>
        <h2>👨‍💼 Admin Dashboard</h2>
        <div>
            <a href="/admin/users">Users</a>
            <a href="/admin/predictions">Predictions</a>
            <a href="/admin/statistics">Statistics</a>
            <a href="/auth/logout">Logout</a>
        </div>
    </nav>
    <div class="container">
        <h1>Dashboard Overview</h1>
        <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px; margin-bottom: 30px;">
            <div style="background: #e3f2fd; padding: 20px; border-radius: 8px;">
                <h3>Total Users</h3>
                <p style="font-size: 32px; font-weight: bold; color: #1976d2;">{{ stats.total_users }}</p>
            </div>
            <div style="background: #e8f5e9; padding: 20px; border-radius: 8px;">
                <h3>Active Users</h3>
                <p style="font-size: 32px; font-weight: bold; color: #388e3c;">{{ stats.active_users }}</p>
            </div>
            <div style="background: #fff3e0; padding: 20px; border-radius: 8px;">
                <h3>Verified Users</h3>
                <p style="font-size: 32px; font-weight: bold; color: #f57c00;">{{ stats.verified_users }}</p>
            </div>
            <div style="background: #fce4ec; padding: 20px; border-radius: 8px;">
                <h3>Admins</h3>
                <p style="font-size: 32px; font-weight: bold; color: #c2185b;">{{ stats.total_admins }}</p>
            </div>
        </div>
        
        <h2>Recent Users</h2>
        <table>
            <thead>
                <tr>
                    <th>Name</th>
                    <th>Email</th>
                    <th>Role</th>
                    <th>Status</th>
                    <th>Created</th>
                </tr>
            </thead>
            <tbody>
                {% for user in recent_users %}
                <tr>
                    <td>{{ user.name }}</td>
                    <td>{{ user.email }}</td>
                    <td><span class="badge badge-success">{{ user.role }}</span></td>
                    <td>
                        {% if user.is_active %}
                        <span class="badge badge-success">Active</span>
                        {% else %}
                        <span class="badge badge-danger">Inactive</span>
                        {% endif %}
                    </td>
                    <td>{{ user.created_at }}</td>
                </tr>
                {% endfor %}
            </tbody>
        </table>
    </div>
'''
    },
    
    'admin/users.html': {
        'title': 'User Management',
        'max_width': '1200px',
        'content': '''
    <nav>
        <h2>👥 User Management</h2>
        <div>
            <a href="/admin/dashboard">Dashboard</a>
            <a href="/admin/predictions">Predictions</a>
            <a href="/auth/logout">Logout</a>
        </div>
    </nav>
    <div class="container">
        <h1>All Users</h1>
        <table>
            <thead>
                <tr>
                    <th>ID</th>
                    <th>Name</th>
                    <th>Email</th>
                    <th>Role</th>
                    <th>Status</th>
                    <th>Actions</th>
                </tr>
            </thead>
            <tbody>
                {% for user in users %}
                <tr>
                    <td>{{ user.id }}</td>
                    <td>{{ user.name }}</td>
                    <td>{{ user.email }}</td>
                    <td>{{ user.role }}</td>
                    <td>
                        {% if user.is_active %}
                        <span class="badge badge-success">Active</span>
                        {% else %}
                        <span class="badge badge-danger">Inactive</span>
                        {% endif %}
                    </td>
                    <td>
                        <a href="/admin/users/{{ user.id }}">View</a>
                    </td>
                </tr>
                {% endfor %}
            </tbody>
        </table>
    </div>
'''
    },
    
    'auth/profile.html': {
        'title': 'My Profile',
        'max_width': '600px',
        'content': '''
    <div class="container">
        <h2>👤 My Profile</h2>
        <div id="alert" style="display:none;" class="alert"></div>
        
        <h3>Profile Information</h3>
        <form id="profileForm">
            <div class="form-group">
                <label for="name">Full Name</label>
                <input type="text" id="name" name="name" value="{{ user.name }}" required>
            </div>
            <div class="form-group">
                <label for="email">Email</label>
                <input type="email" id="email" value="{{ user.email }}" disabled>
            </div>
            <div class="form-group">
                <label for="phone">Phone</label>
                <input type="tel" id="phone" name="phone" value="{{ user.phone or '' }}">
            </div>
            <button type="submit">Update Profile</button>
        </form>
        
        <h3 style="margin-top: 40px;">Change Password</h3>
        <form id="passwordForm">
            <div class="form-group">
                <label for="current_password">Current Password</label>
                <input type="password" id="current_password" name="current_password" required>
            </div>
            <div class="form-group">
                <label for="new_password">New Password</label>
                <input type="password" id="new_password" name="new_password" required minlength="8">
            </div>
            <button type="submit">Change Password</button>
        </form>
        
        <div class="links">
            <p><a href="/">← Back to Home</a></p>
        </div>
    </div>
    <script>
        // Profile update
        document.getElementById('profileForm').addEventListener('submit', async (e) => {
            e.preventDefault();
            const formData = new FormData(e.target);
            const data = Object.fromEntries(formData);
            
            const response = await fetch('/auth/update-profile', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify(data)
            });
            const result = await response.json();
            
            const alert = document.getElementById('alert');
            alert.className = result.success ? 'alert alert-success' : 'alert alert-danger';
            alert.textContent = result.message || result.error;
            alert.style.display = 'block';
        });
        
        // Password change
        document.getElementById('passwordForm').addEventListener('submit', async (e) => {
            e.preventDefault();
            const formData = new FormData(e.target);
            const data = Object.fromEntries(formData);
            
            const response = await fetch('/auth/change-password', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify(data)
            });
            const result = await response.json();
            
            const alert = document.getElementById('alert');
            alert.className = result.success ? 'alert alert-success' : 'alert alert-danger';
            alert.textContent = result.message || result.error;
            alert.style.display = 'block';
            
            if (result.success) {
                e.target.reset();
            }
        });
    </script>
'''
    }
}

def create_templates():
    """Create template files"""
    print("\n" + "="*70)
    print("📄 Template Generator for Multi-Disease Prediction System")
    print("="*70 + "\n")
    
    created = 0
    skipped = 0
    
    for template_path, template_data in TEMPLATES.items():
        file_path = os.path.join('templates', template_path)
        
        # Create directory if it doesn't exist
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        
        # Check if file exists
        if os.path.exists(file_path):
            print(f"⚠️  Skipped (already exists): {template_path}")
            skipped += 1
            continue
        
        # Create template
        content = BASE_TEMPLATE.format(
            title=template_data['title'],
            max_width=template_data['max_width'],
            content=template_data['content']
        )
        
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f"✅ Created: {template_path}")
        created += 1
    
    print("\n" + "="*70)
    print(f"✅ Generated {created} templates")
    if skipped > 0:
        print(f"⚠️  Skipped {skipped} existing templates")
    print("="*70 + "\n")
    
    print("📝 Note: These are basic starter templates.")
    print("   Customize them according to your design requirements.\n")
    
    print("📂 Template Structure:")
    print("   templates/")
    print("   ├── auth/")
    print("   │   ├── login.html")
    print("   │   ├── register.html")
    print("   │   └── profile.html")
    print("   └── admin/")
    print("       ├── dashboard.html")
    print("       └── users.html")
    print("\n" + "="*70 + "\n")

if __name__ == '__main__':
    create_templates()