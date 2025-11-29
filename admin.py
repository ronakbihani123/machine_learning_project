from flask import Blueprint, render_template, request, jsonify, session
from functools import wraps
from db_config import get_mysql_connection, close_connection

admin_bp = Blueprint('admin', __name__)

# Create local decorators to avoid circular imports
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            from flask import redirect, url_for
            return redirect(url_for('auth.login'))
        if session.get('role') not in ['admin', 'superuser']:
            return jsonify({'error': 'Admin access required'}), 403
        return f(*args, **kwargs)
    return decorated_function

def superuser_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            from flask import redirect, url_for
            return redirect(url_for('auth.login'))
        if session.get('role') != 'superuser':
            return jsonify({'error': 'Superuser access required'}), 403
        return f(*args, **kwargs)
    return decorated_function

@admin_bp.route('/dashboard')
@admin_required
def dashboard():
    connection = get_mysql_connection()
    if not connection:
        return "Database connection failed", 500
    
    cursor = None
    try:
        cursor = connection.cursor(dictionary=True)
        
        # Get statistics
        cursor.execute('SELECT COUNT(*) as count FROM users')
        total_users = cursor.fetchone()['count']
        
        cursor.execute('SELECT COUNT(*) as count FROM prediction_logs')
        total_predictions = cursor.fetchone()['count']
        
        cursor.execute('SELECT COUNT(*) as count FROM prediction_logs WHERE result = "High Risk"')
        high_risk_predictions = cursor.fetchone()['count']
        
        # Get recent predictions with user info
        cursor.execute('''
            SELECT p.*, u.name, u.email 
            FROM prediction_logs p
            JOIN users u ON p.user_id = u.id
            ORDER BY p.created_at DESC
            LIMIT 10
        ''')
        recent_predictions = cursor.fetchall()
        
        # Get recent users
        cursor.execute('''
            SELECT * FROM users
            ORDER BY created_at DESC
            LIMIT 10
        ''')
        recent_users = cursor.fetchall()
        
        return render_template('admin_dashboard.html',
                             total_users=total_users,
                             total_predictions=total_predictions,
                             high_risk_predictions=high_risk_predictions,
                             recent_predictions=recent_predictions,
                             recent_users=recent_users)
    
    except Exception as e:
        print(f"Admin dashboard error: {e}")
        import traceback
        traceback.print_exc()
        return f"Error loading dashboard: {str(e)}", 500
    
    finally:
        if cursor:
            cursor.close()
        if connection:
            close_connection(connection)

@admin_bp.route('/users')
@admin_required
def manage_users():
    connection = get_mysql_connection()
    if not connection:
        return "Database connection failed", 500
    
    cursor = None
    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute('''
            SELECT u.*, COUNT(p.id) as prediction_count
            FROM users u
            LEFT JOIN prediction_logs p ON u.id = p.user_id
            GROUP BY u.id
            ORDER BY u.created_at DESC
        ''')
        users = cursor.fetchall()
        
        return render_template('admin_users.html', users=users)
        
    except Exception as e:
        print(f"Error fetching users: {e}")
        return f"Error fetching users: {str(e)}", 500
    
    finally:
        if cursor:
            cursor.close()
        if connection:
            close_connection(connection)

@admin_bp.route('/user/<int:user_id>')
@admin_required
def user_detail(user_id):
    connection = get_mysql_connection()
    if not connection:
        return "Database connection failed", 500
    
    cursor = None
    try:
        cursor = connection.cursor(dictionary=True)
        
        # Get user details
        cursor.execute('SELECT * FROM users WHERE id = %s', (user_id,))
        user = cursor.fetchone()
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # Get user predictions
        cursor.execute('''
            SELECT * FROM prediction_logs 
            WHERE user_id = %s
            ORDER BY created_at DESC
        ''', (user_id,))
        predictions = cursor.fetchall()
        
        # Get statistics
        cursor.execute('''
            SELECT 
                COUNT(*) as total_predictions,
                SUM(CASE WHEN result = 'High Risk' THEN 1 ELSE 0 END) as high_risk_count,
                SUM(CASE WHEN result = 'Low Risk' THEN 1 ELSE 0 END) as low_risk_count,
                AVG(risk_percentage) as avg_risk
            FROM prediction_logs
            WHERE user_id = %s
        ''', (user_id,))
        stats = cursor.fetchone()
        
        return render_template('admin_user_detail.html', 
                             user=user, 
                             predictions=predictions,
                             stats=stats)
    
    except Exception as e:
        print(f"User detail error: {e}")
        return f"Error loading user details: {str(e)}", 500
    
    finally:
        if cursor:
            cursor.close()
        if connection:
            close_connection(connection)

@admin_bp.route('/user/<int:user_id>/toggle-status', methods=['POST'])
@admin_required
def toggle_user_status(user_id):
    # Prevent admin from deactivating themselves
    if user_id == session['user_id']:
        return jsonify({'success': False, 'error': 'You cannot deactivate your own account'})
    
    connection = get_mysql_connection()
    if not connection:
        return jsonify({'success': False, 'error': 'Database connection failed'})
    
    cursor = None
    try:
        cursor = connection.cursor(dictionary=True)
        
        # Get current status
        cursor.execute('SELECT is_active, role FROM users WHERE id = %s', (user_id,))
        user = cursor.fetchone()
        
        if not user:
            return jsonify({'success': False, 'error': 'User not found'})
        
        # Prevent non-superusers from modifying admin/superuser accounts
        if session.get('role') != 'superuser' and user['role'] in ['admin', 'superuser']:
            return jsonify({'success': False, 'error': 'Only superuser can modify admin accounts'})
        
        # Toggle status
        new_status = 0 if user['is_active'] else 1
        cursor.execute('UPDATE users SET is_active = %s WHERE id = %s', (new_status, user_id))
        connection.commit()
        
        status_text = 'activated' if new_status else 'deactivated'
        return jsonify({'success': True, 'message': f'User {status_text} successfully'})
        
    except Exception as e:
        if connection:
            connection.rollback()
        print(f"Error toggling user status: {e}")
        return jsonify({'success': False, 'error': 'An error occurred'})
    
    finally:
        if cursor:
            cursor.close()
        if connection:
            close_connection(connection)

@admin_bp.route('/user/<int:user_id>/delete', methods=['POST'])
@superuser_required
def delete_user(user_id):
    # Prevent superuser from deleting themselves
    if user_id == session['user_id']:
        return jsonify({'success': False, 'error': 'You cannot delete your own account'})
    
    connection = get_mysql_connection()
    if not connection:
        return jsonify({'success': False, 'error': 'Database connection failed'})
    
    cursor = None
    try:
        cursor = connection.cursor(dictionary=True)
        
        # Check if user exists
        cursor.execute('SELECT * FROM users WHERE id = %s', (user_id,))
        user = cursor.fetchone()
        
        if not user:
            return jsonify({'success': False, 'error': 'User not found'})
        
        # Delete user predictions first (if no CASCADE)
        cursor.execute('DELETE FROM prediction_logs WHERE user_id = %s', (user_id,))
        
        # Delete user
        cursor.execute('DELETE FROM users WHERE id = %s', (user_id,))
        connection.commit()
        
        return jsonify({'success': True, 'message': 'User deleted successfully'})
        
    except Exception as e:
        if connection:
            connection.rollback()
        print(f"Error deleting user: {e}")
        return jsonify({'success': False, 'error': 'An error occurred'})
    
    finally:
        if cursor:
            cursor.close()
        if connection:
            close_connection(connection)

@admin_bp.route('/user/<int:user_id>/change-role', methods=['POST'])
@superuser_required
def change_user_role(user_id):
    data = request.get_json()
    new_role = data.get('role')
    
    if new_role not in ['user', 'admin', 'superuser']:
        return jsonify({'success': False, 'error': 'Invalid role'})
    
    # Prevent changing own role
    if user_id == session['user_id']:
        return jsonify({'success': False, 'error': 'You cannot change your own role'})
    
    connection = get_mysql_connection()
    if not connection:
        return jsonify({'success': False, 'error': 'Database connection failed'})
    
    cursor = None
    try:
        cursor = connection.cursor()
        cursor.execute('UPDATE users SET role = %s WHERE id = %s', (new_role, user_id))
        connection.commit()
        
        return jsonify({'success': True, 'message': f'User role changed to {new_role}'})
        
    except Exception as e:
        if connection:
            connection.rollback()
        print(f"Error changing user role: {e}")
        return jsonify({'success': False, 'error': 'An error occurred'})
    
    finally:
        if cursor:
            cursor.close()
        if connection:
            close_connection(connection)

@admin_bp.route('/predictions')
@admin_required
def predictions():
    connection = get_mysql_connection()
    if not connection:
        return "Database connection failed", 500
    
    cursor = None
    try:
        cursor = connection.cursor(dictionary=True)
        
        # Get all predictions with user info
        cursor.execute('''
            SELECT p.*, u.name, u.email 
            FROM prediction_logs p
            JOIN users u ON p.user_id = u.id
            ORDER BY p.created_at DESC
            LIMIT 100
        ''')
        predictions = cursor.fetchall()
        
        return render_template('admin_predictions.html', predictions=predictions)
    
    except Exception as e:
        print(f"Predictions error: {e}")
        return f"Error loading predictions: {str(e)}", 500
    
    finally:
        if cursor:
            cursor.close()
        if connection:
            close_connection(connection)

@admin_bp.route('/statistics')
@admin_required
def statistics():
    connection = get_mysql_connection()
    if not connection:
        return "Database connection failed", 500
    
    cursor = None
    try:
        cursor = connection.cursor(dictionary=True)
        
        # Disease-wise statistics
        cursor.execute('''
            SELECT 
                disease,
                COUNT(*) as total,
                SUM(CASE WHEN result = 'High Risk' THEN 1 ELSE 0 END) as high_risk,
                SUM(CASE WHEN result = 'Low Risk' THEN 1 ELSE 0 END) as low_risk,
                AVG(risk_percentage) as avg_risk
            FROM prediction_logs
            GROUP BY disease
        ''')
        disease_stats = cursor.fetchall()
        
        # Monthly prediction trends
        cursor.execute('''
            SELECT 
                DATE_FORMAT(created_at, '%Y-%m') as month,
                COUNT(*) as total,
                SUM(CASE WHEN result = 'High Risk' THEN 1 ELSE 0 END) as high_risk
            FROM prediction_logs
            GROUP BY month
            ORDER BY month DESC
            LIMIT 12
        ''')
        monthly_stats = cursor.fetchall()
        
        # Gender-wise statistics
        cursor.execute('''
            SELECT 
                gender,
                COUNT(*) as total,
                AVG(risk_percentage) as avg_risk
            FROM prediction_logs
            WHERE gender IS NOT NULL
            GROUP BY gender
        ''')
        gender_stats = cursor.fetchall()
        
        return render_template('admin_statistics.html',
                             disease_stats=disease_stats,
                             monthly_stats=monthly_stats,
                             gender_stats=gender_stats)
    
    except Exception as e:
        print(f"Statistics error: {e}")
        return f"Error loading statistics: {str(e)}", 500
    
    finally:
        if cursor:
            cursor.close()
        if connection:
            close_connection(connection)