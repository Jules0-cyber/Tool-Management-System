import pandas as pd
from datetime import datetime

from models import Category, ToolType, ToolUnit, User


def export_inventory(db_session, file_path=None):    
    if file_path is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        file_path = f"inventario_simple_{timestamp}.xlsx"
    
    with pd.ExcelWriter(file_path, engine='openpyxl') as writer:
        categories = db_session.query(
            Category.id,
            Category.name, 
            Category.description
        ).all()
        
        cat_data = [{
            'ID': cat.id,
            'Nombre': cat.name,
            'Descripción': cat.description or ''
        } for cat in categories]
        
        df_cat = pd.DataFrame(cat_data) if cat_data else pd.DataFrame(columns=['ID', 'Nombre', 'Descripción'])
        df_cat.to_excel(writer, sheet_name='CATEGORÍAS', index=False)
        
        tool_types = db_session.query(
            ToolType.id,
            ToolType.code,
            ToolType.name,
            Category.name.label('categoria'),
            ToolType.stock_max,
            ToolType.description
        ).join(Category, ToolType.category_id == Category.id).all()
        
        type_data = [{
            'ID': tt.id,
            'Código': tt.code,
            'Nombre': tt.name,
            'Categoría': tt.categoria,
            'Stock Máximo': tt.stock_max or 'Sin límite',
            'Descripción': tt.description or ''
        } for tt in tool_types]
        
        df_types = pd.DataFrame(type_data) if type_data else pd.DataFrame(columns=['ID', 'Código', 'Nombre', 'Categoría', 'Stock Máximo', 'Descripción'])
        df_types.to_excel(writer, sheet_name='TIPOS_HERRAMIENTA', index=False)
        
        try:
            units = db_session.query(
                ToolUnit.id,
                ToolType.code,
                ToolType.name.label('tipo_herramienta'),
                Category.name.label('categoria'),
                ToolUnit.state,
                ToolUnit.purchase_date,
                User.name.label('asignado_a')
            ).select_from(ToolUnit)\
             .join(ToolType, ToolUnit.tool_type_id == ToolType.id)\
             .join(Category, ToolType.category_id == Category.id)\
             .outerjoin(User, ToolUnit.assigned_to_id == User.id)\
             .all()
            
            unit_data = [{
                'ID Unidad': unit.id,
                'Código Tipo': unit.code,
                'Tipo Herramienta': unit.tipo_herramienta,
                'Categoría': unit.categoria,
                'Estado': unit.state,
                'Fecha de Compra': unit.purchase_date.strftime('%Y-%m-%d') if unit.purchase_date else 'No especificada',
                'Asignado a': unit.asignado_a or 'No asignado'
            } for unit in units]
            
        except Exception as e:
            print(f"Error en consulta de unidades: {e}")
            unit_data = []
        
        df_units = pd.DataFrame(unit_data) if unit_data else pd.DataFrame(columns=['ID Unidad', 'Código Tipo', 'Tipo Herramienta', 'Categoría', 'Estado', 'Fecha de Compra', 'Asignado a'])
        df_units.to_excel(writer, sheet_name='UNIDADES', index=False)
        
        available_count = len([u for u in unit_data if u.get('Estado') == 'disponible'])
        assigned_count = len([u for u in unit_data if u.get('Estado') == 'asignado'])
        
        summary_data = {
            'Métrica': [
                'Total Categorías',
                'Total Tipos de Herramienta', 
                'Total Unidades',
                'Unidades Disponibles',
                'Unidades Asignadas'
            ],
            'Valor': [
                len(cat_data),
                len(type_data),
                len(unit_data),
                available_count,
                assigned_count
            ]
        }
        
        pd.DataFrame(summary_data).to_excel(writer, sheet_name='RESUMEN', index=False)
    
    return file_path
