from datetime import datetime
import os
import tempfile
from flask import Blueprint, redirect, render_template, flash, send_file, url_for
from flask_login import login_required, current_user

from utils import password_required, export_inventory
from models import User, Category, ToolType, ToolUnit, ToolRequest
from database import db

home_bp = Blueprint('home', __name__, template_folder='templates')


@home_bp.route('/export_inventory')
@login_required
@password_required
def export_inventory_route():
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix='.xlsx', prefix='inventario_') as tmp_file:
            file_path = tmp_file.name
        
        export_inventory(db.session, file_path)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        download_name = f"inventario_herramientas_{timestamp}.xlsx"
        
        response = send_file(
            file_path,
            as_attachment=True,
            download_name=download_name,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        
        try:
            os.unlink(file_path)
        except:
            pass 
        
        return response
        
    except Exception as e:
        flash(f"Error al exportar el inventario: {str(e)}", "error")
        return redirect(url_for('home.index'))


@home_bp.route('/')
@login_required
@password_required
def index():
    role = current_user.role
    first_name = current_user.name.split()[0]

    data = {}

    if role == 'admin':
        data['user_count'] = User.query.count()
        data['tool_count'] = ToolType.query.count()
        data['category_count'] = Category.query.count()
        data['total_requests'] = ToolRequest.query.count()

    elif role == 'almacenista':
        data['tool_count'] = ToolType.query.count()
        data['in_use'] = ToolUnit.query.filter_by(state='en uso').count()
        data['category_count'] = Category.query.count()
        data['pending_requests'] = ToolRequest.query.filter_by(status='pendiente').count()

    elif role == 'empleado':
        data['available'] = ToolType.query.count()
        data['my_tools'] = ToolUnit.query.filter_by(assigned_to_id=current_user.id).count()
        data['active_requests'] = ToolRequest.query.filter_by(employee_id=current_user.id, status='pendiente').count()
        data['total_requests'] = ToolRequest.query.filter_by(employee_id=current_user.id).count()

    return render_template('home/index.html', role=role, first_name=first_name, **data)
