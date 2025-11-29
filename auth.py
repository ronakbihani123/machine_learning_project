from flask import Blueprint, render_template, request, jsonify, session, redirect, url_for
from werkzeug.security import generate_password_hash, check_password_hash
from db_config import get_mysql_connection, close_connection
import functools

auth_bp = Blueprint('auth', __name__)

# Decorator for login required - FIXED
def login_required(view):
    @functools.wraps(view)
    def wrapped_view(*args, **kwargs):  # Changed: Added *args
        if 'user_id' not in session:
            return redirect(url_for('auth.login'))
        return view(*args, **kwargs)  # Changed: Added *args
    return wrapped_view

# Decorator for admin required - FIXED
def admin_required(view):
    @functools.wraps(view)
    def wrapped_view(*args, **kwargs):  # Changed: Added *args
        if 'user_id' not in session:
            return redirect(url_for('auth.login'))
        if session.get('role') not in ['admin', 'superuser']:
            return jsonify({'error': 'Admin access required'}), 403
        return view(*args, **kwargs)  # Changed: Added *args
    return wrapped_view

# Decorator for superuser required - FIXED
def superuser_required(view):
    @functools.wraps(view)
    def wrapped_view(*args, **kwargs):  # Changed: Added *args
        if 'user_id' not in session:
            return redirect(url_for('auth.login'))
        if session.get('role') != 'superuser':
            return jsonify({'error': 'Superuser access required'}), 403
        return view(*args, **kwargs)  # Changed: Added *args
    return wrapped_view

# Login route
@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'GET':
        return render_template('login.html')
    
    # POST request - handle login
    try:
        # Try to get JSON data first
        if request.is_json:
            data = request.get_json()
        else:
            # Fallback to form data
            data = request.form.to_dict()
        
        email = data.get('email', '').strip()
        password = data.get('password', '')
        
        if not email or not password:
            return jsonify({'success': False, 'error': 'Email and password required'})
        
        # Connect to MySQL
        connection = get_mysql_connection()
        if not connection:
            return jsonify({'success': False, 'error': 'Database connection failed'})
        
        try:
            cursor = connection.cursor(dictionary=True)
            cursor.execute('SELECT * FROM users WHERE email = %s', (email,))
            user = cursor.fetchone()
            
            if not user:
                return jsonify({'success': False, 'error': 'Invalid email or password'})
            
            # Check password
            if not check_password_hash(user['password'], password):
                return jsonify({'success': False, 'error': 'Invalid email or password'})
            
            # Check if user is active
            if user.get('is_active', 1) == 0:
                return jsonify({'success': False, 'error': 'Account is disabled'})
            
            # Store user info in session
            session['user_id'] = user['id']
            session['user_name'] = user['name']
            session['user_email'] = user['email']
            session['role'] = user.get('role', 'user')
            
            # Determine redirect based on role
            if user.get('role', 'user') in ['admin', 'superuser']:
                redirect_url = '/admin/dashboard'
            else:
                redirect_url = '/dashboard'
            
            return jsonify({
                'success': True,
                'message': 'Login successful!',
                'redirect': redirect_url
            })
            
        except Exception as e:
            print(f"Login database error: {e}")
            return jsonify({'success': False, 'error': 'An error occurred during login'})
        
        finally:
            if cursor:
                cursor.close()
            if connection:
                close_connection(connection)
    
    except Exception as e:
        print(f"Login error: {e}")
        return jsonify({'success': False, 'error': f'An error occurred: {str(e)}'})

# Register route
@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'GET':
        return render_template('register.html')
    
    # POST request - handle registration
    try:
        # Try to get JSON data first
        if request.is_json:
            data = request.get_json()
        else:
            data = request.form.to_dict()
        
        name = data.get('name', '').strip()
        email = data.get('email', '').strip()
        phone = data.get('phone', '').strip()
        password = data.get('password', '')
        confirm_password = data.get('confirm_password', '')
        
        # Validation
        if not all([name, email, password, confirm_password]):
            return jsonify({'success': False, 'error': 'All fields are required'})
        
        if password != confirm_password:
            return jsonify({'success': False, 'error': 'Passwords do not match'})
        
        if len(password) < 6:
            return jsonify({'success': False, 'error': 'Password must be at least 6 characters'})
        
        # Connect to MySQL
        connection = get_mysql_connection()
        if not connection:
            return jsonify({'success': False, 'error': 'Database connection failed'})
        
        try:
            cursor = connection.cursor(dictionary=True)
            
            # Check if email exists
            cursor.execute('SELECT id FROM users WHERE email = %s', (email,))
            existing = cursor.fetchone()
            
            if existing:
                return jsonify({'success': False, 'error': 'Email already registered'})
            
            # Hash password
            hashed_password = generate_password_hash(password)
            
            # Insert new user
            cursor.execute('''
                INSERT INTO users (name, email, phone, password, is_verified, is_active, role)
                VALUES (%s, %s, %s, %s, 0, 1, 'user')
            ''', (name, email, phone, hashed_password))
            connection.commit()
            
            return jsonify({
                'success': True,
                'message': 'Registration successful! Please login.',
                'redirect': '/auth/login'
            })
            
        except Exception as e:
            connection.rollback()
            print(f"Registration database error: {e}")
            return jsonify({'success': False, 'error': 'Registration failed. Please try again.'})
        
        finally:
            if cursor:
                cursor.close()
            if connection:
                close_connection(connection)
    
    except Exception as e:
        print(f"Registration error: {e}")
        return jsonify({'success': False, 'error': f'An error occurred: {str(e)}'})

# Logout route
@auth_bp.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))

# Profile route
@auth_bp.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    if request.method == 'GET':
        connection = get_mysql_connection()
        if not connection:
            return "Database connection failed", 500
        
        try:
            cursor = connection.cursor(dictionary=True)
            cursor.execute('SELECT * FROM users WHERE id = %s', (session['user_id'],))
            user = cursor.fetchone()
            
            return render_template('profile.html', user=user)
            
        finally:
            if cursor:
                cursor.close()
            if connection:
                close_connection(connection)
    
    # POST request - update profile
    try:
        if request.is_json:
            data = request.get_json()
        else:
            data = request.form.to_dict()
        
        name = data.get('name', '').strip()
        email = data.get('email', '').strip()
        phone = data.get('phone', '').strip()
        
        if not all([name, email]):
            return jsonify({'success': False, 'error': 'Name and email are required'})
        
        connection = get_mysql_connection()
        if not connection:
            return jsonify({'success': False, 'error': 'Database connection failed'})
        
        try:
            cursor = connection.cursor(dictionary=True)
            
            # Check if email is taken by another user
            cursor.execute('SELECT id FROM users WHERE email = %s AND id != %s', (email, session['user_id']))
            existing = cursor.fetchone()
            
            if existing:
                return jsonify({'success': False, 'error': 'Email already taken by another user'})
            
            # Update user
            cursor.execute('''
                UPDATE users 
                SET name = %s, email = %s, phone = %s
                WHERE id = %s
            ''', (name, email, phone, session['user_id']))
            connection.commit()
            
            # Update session
            session['user_name'] = name
            session['user_email'] = email
            
            return jsonify({
                'success': True,
                'message': 'Profile updated successfully!'
            })
            
        except Exception as e:
            connection.rollback()
            print(f"Update database error: {e}")
            return jsonify({'success': False, 'error': 'Update failed. Please try again.'})
        
        finally:
            if cursor:
                cursor.close()
            if connection:
                close_connection(connection)
    
    except Exception as e:
        print(f"Update error: {e}")
        return jsonify({'success': False, 'error': f'An error occurred: {str(e)}'})

# Change password route
@auth_bp.route('/change-password', methods=['POST'])
@login_required
def change_password():
    try:
        if request.is_json:
            data = request.get_json()
        else:
            data = request.form.to_dict()
        
        current_password = data.get('current_password', '')
        new_password = data.get('new_password', '')
        confirm_password = data.get('confirm_password', '')
        
        if not all([current_password, new_password, confirm_password]):
            return jsonify({'success': False, 'error': 'All fields are required'})
        
        if new_password != confirm_password:
            return jsonify({'success': False, 'error': 'New passwords do not match'})
        
        if len(new_password) < 6:
            return jsonify({'success': False, 'error': 'Password must be at least 6 characters'})
        
        connection = get_mysql_connection()
        if not connection:
            return jsonify({'success': False, 'error': 'Database connection failed'})
        
        try:
            cursor = connection.cursor(dictionary=True)
            
            # Get current user
            cursor.execute('SELECT password FROM users WHERE id = %s', (session['user_id'],))
            user = cursor.fetchone()
            
            # Verify current password
            if not check_password_hash(user['password'], current_password):
                return jsonify({'success': False, 'error': 'Current password is incorrect'})
            
            # Hash new password
            hashed_password = generate_password_hash(new_password)
            
            # Update password
            cursor.execute('''
                UPDATE users 
                SET password = %s
                WHERE id = %s
            ''', (hashed_password, session['user_id']))
            connection.commit()
            
            return jsonify({
                'success': True,
                'message': 'Password changed successfully!'
            })
            
        except Exception as e:
            connection.rollback()
            print(f"Password change database error: {e}")
            return jsonify({'success': False, 'error': 'Failed to change password. Please try again.'})
        
        finally:
            if cursor:
                cursor.close()
            if connection:
                close_connection(connection)
    
    except Exception as e:
        print(f"Password change error: {e}")
        return jsonify({'success': False, 'error': f'An error occurred: {str(e)}'})

# Forgot password route
@auth_bp.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'GET':
        return render_template('forgot_password.html')
    
    # POST request - send reset link
    try:
        if request.is_json:
            data = request.get_json()
        else:
            data = request.form.to_dict()
        
        email = data.get('email', '').strip()
        
        if not email:
            return jsonify({'success': False, 'error': 'Email is required'})
        
        connection = get_mysql_connection()
        if not connection:
            return jsonify({'success': False, 'error': 'Database connection failed'})
        
        try:
            cursor = connection.cursor(dictionary=True)
            cursor.execute('SELECT id FROM users WHERE email = %s', (email,))
            user = cursor.fetchone()
            
            if not user:
                # Don't reveal if email exists or not for security
                return jsonify({
                    'success': True,
                    'message': 'If the email exists, a reset link will be sent.'
                })
            
            # Here you would generate a reset token and send email
            # For now, just return success
            return jsonify({
                'success': True,
                'message': 'Password reset link sent to your email (feature not fully implemented)'
            })
            
        except Exception as e:
            print(f"Forgot password database error: {e}")
            return jsonify({'success': False, 'error': 'An error occurred'})
        
        finally:
            if cursor:
                cursor.close()
            if connection:
                close_connection(connection)
    
    except Exception as e:
        print(f"Forgot password error: {e}")
        return jsonify({'success': False, 'error': f'An error occurred: {str(e)}'})