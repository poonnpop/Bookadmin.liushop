from models import AuditLog
from app import db
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Table, TableStyle
from reportlab.lib import colors
import io
import barcode
from barcode.writer import ImageWriter
import tempfile
import os

def log_audit(action, table_name, record_id, order_id, user_id, old_values='', new_values=''):
    """Log an audit entry for tracking changes"""
    audit_log = AuditLog(
        action=action,
        table_name=table_name,
        record_id=record_id,
        order_id=order_id,
        user_id=user_id,
        old_values=old_values,
        new_values=new_values
    )
    db.session.add(audit_log)
    db.session.commit()

def generate_shipping_labels(orders, labels_per_page=8, include_barcode=True):
    """Generate PDF shipping labels for orders"""
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4
    
    # Calculate label dimensions for 8 labels per page (4x2 grid)
    label_width = width / 2
    label_height = height / 4
    
    margin = 10 * mm
    
    labels_on_page = 0
    
    for order in orders:
        if labels_on_page >= labels_per_page:
            c.showPage()
            labels_on_page = 0
        
        # Calculate position on page
        col = labels_on_page % 2
        row = (labels_on_page // 2) % 4
        
        x = col * label_width + margin
        y = height - (row + 1) * label_height + margin
        
        # Draw label border
        c.rect(x, y, label_width - 2*margin, label_height - 2*margin)
        
        # Draw label content
        text_x = x + 5 * mm
        text_y = y + label_height - 3*margin
        
        # Customer name (larger font)
        c.setFont("Helvetica-Bold", 12)
        c.drawString(text_x, text_y, order.customer.name[:30])
        text_y -= 15
        
        # Address
        c.setFont("Helvetica", 9)
        if order.shipping_address:
            address_lines = order.shipping_address.split('\n')[:3]
            for line in address_lines:
                c.drawString(text_x, text_y, line[:35])
                text_y -= 12
        
        text_y -= 5
        
        # Phone
        if order.customer.phone:
            c.drawString(text_x, text_y, f"Phone: {order.customer.phone}")
            text_y -= 12
        
        # Order ID
        c.setFont("Helvetica-Bold", 10)
        c.drawString(text_x, text_y, f"Order: {order.order_number}")
        text_y -= 12
        
        # Tracking number
        if order.tracking_number:
            c.drawString(text_x, text_y, f"Tracking: {order.tracking_number}")
            text_y -= 12
        
        # Barcode
        if include_barcode and order.tracking_number:
            try:
                # Generate barcode
                code128 = barcode.get_barcode_class('code128')
                barcode_obj = code128(order.tracking_number, writer=ImageWriter())
                
                # Save to temporary file
                with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as temp_file:
                    barcode_obj.save(temp_file.name.replace('.png', ''))
                    temp_file_path = temp_file.name.replace('.png', '') + '.png'
                
                # Draw barcode on PDF
                barcode_width = 40 * mm
                barcode_height = 15 * mm
                c.drawImage(temp_file_path, text_x, text_y - barcode_height, 
                           width=barcode_width, height=barcode_height)
                
                # Clean up temporary file
                os.unlink(temp_file_path)
            except Exception as e:
                # If barcode generation fails, just show text
                c.setFont("Helvetica", 8)
                c.drawString(text_x, text_y - 10, f"Barcode Error: {str(e)[:30]}")
        
        labels_on_page += 1
    
    c.save()
    buffer.seek(0)
    return buffer

def format_currency(amount):
    """Format currency for display"""
    return f"${amount:,.2f}"

def get_order_status_color(status):
    """Get Bootstrap color class for order status"""
    status_colors = {
        'pending': 'warning',
        'confirmed': 'info',
        'shipped': 'primary',
        'delivered': 'success',
        'cancelled': 'danger'
    }
    return status_colors.get(status, 'secondary')

def get_payment_status_color(status):
    """Get Bootstrap color class for payment status"""
    status_colors = {
        'pending': 'warning',
        'confirmed': 'success',
        'failed': 'danger'
    }
    return status_colors.get(status, 'secondary')
