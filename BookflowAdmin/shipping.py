from flask import Blueprint, render_template, request, redirect, url_for, flash, send_file
# Authentication temporarily disabled for development
from models import Order, Customer
from app import db
from utils import generate_shipping_labels, log_audit
import csv
import io
import pandas as pd

shipping_bp = Blueprint('shipping', __name__)

@shipping_bp.route('/labels')
def labels():
    return render_template('shipping/labels.html')

@shipping_bp.route('/generate-labels', methods=['POST'])
def generate_labels():
    order_ids = request.form.getlist('order_ids')
    labels_per_page = int(request.form.get('labels_per_page', 8))
    include_barcode = 'include_barcode' in request.form
    
    if not order_ids:
        flash('Please select orders to generate labels', 'error')
        return redirect(url_for('shipping.labels'))
    
    orders = Order.query.filter(Order.id.in_(order_ids)).all()
    
    # Validate orders have required information
    invalid_orders = []
    for order in orders:
        if not order.shipping_address or not order.customer.name:
            invalid_orders.append(order.order_number)
    
    if invalid_orders:
        flash(f'Cannot generate labels for orders with missing address: {", ".join(invalid_orders)}', 'error')
        return redirect(url_for('shipping.labels'))
    
    try:
        pdf_buffer = generate_shipping_labels(orders, labels_per_page, include_barcode)
        
        # Log audit
        for order in orders:
            log_audit('label_generated', 'order', order.id, order.id, 1,
                      '', f'Shipping label generated')
        
        return send_file(
            pdf_buffer,
            mimetype='application/pdf',
            as_attachment=True,
            download_name=f'shipping_labels_{len(orders)}_orders.pdf'
        )
    except Exception as e:
        flash(f'Error generating labels: {str(e)}', 'error')
        return redirect(url_for('shipping.labels'))

@shipping_bp.route('/tracking')

def tracking():
    orders = Order.query.filter(Order.payment_status == 'confirmed').order_by(Order.created_at.desc()).all()
    return render_template('shipping/tracking.html', orders=orders)

@shipping_bp.route('/import-tracking', methods=['POST'])

def import_tracking():
    if 'tracking_file' not in request.files:
        flash('No file selected', 'error')
        return redirect(url_for('shipping.tracking'))
    
    file = request.files['tracking_file']
    if file.filename == '':
        flash('No file selected', 'error')
        return redirect(url_for('shipping.tracking'))
    
    try:
        # Read CSV file
        if file.filename.endswith('.csv'):
            df = pd.read_csv(file)
        else:
            df = pd.read_excel(file)
        
        updated_count = 0
        errors = []
        
        for index, row in df.iterrows():
            try:
                order_number = str(row['order_number']).strip()
                tracking_number = str(row['tracking_number']).strip()
                
                order = Order.query.filter_by(order_number=order_number).first()
                if order:
                    old_tracking = order.tracking_number
                    order.tracking_number = tracking_number
                    order.status = 'shipped'
                    updated_count += 1
                    
                    log_audit('tracking_imported', 'order', order.id, order.id, 1,
                              f'Tracking: {old_tracking}', f'Tracking: {tracking_number}')
                else:
                    errors.append(f'Order {order_number} not found')
            except Exception as e:
                errors.append(f'Row {index + 1}: {str(e)}')
        
        db.session.commit()
        
        flash(f'Updated tracking numbers for {updated_count} orders', 'success')
        if errors:
            flash(f'Errors: {"; ".join(errors[:5])}', 'warning')
        
    except Exception as e:
        flash(f'Error processing file: {str(e)}', 'error')
    
    return redirect(url_for('shipping.tracking'))

@shipping_bp.route('/bulk-update-tracking', methods=['POST'])

def bulk_update_tracking():
    order_ids = request.form.getlist('order_ids')
    tracking_numbers = request.form.getlist('tracking_numbers')
    
    if len(order_ids) != len(tracking_numbers):
        flash('Mismatch between order IDs and tracking numbers', 'error')
        return redirect(url_for('shipping.tracking'))
    
    updated_count = 0
    for order_id, tracking_number in zip(order_ids, tracking_numbers):
        if tracking_number.strip():
            order = Order.query.get(order_id)
            if order:
                old_tracking = order.tracking_number
                order.tracking_number = tracking_number.strip()
                order.status = 'shipped'
                updated_count += 1
                
                log_audit('tracking_updated', 'order', order.id, order.id, 1,
                          f'Tracking: {old_tracking}', f'Tracking: {tracking_number}')
    
    db.session.commit()
    flash(f'Updated tracking numbers for {updated_count} orders', 'success')
    return redirect(url_for('shipping.tracking'))
