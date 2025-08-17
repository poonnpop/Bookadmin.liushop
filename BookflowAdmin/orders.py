from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, send_file
# Authentication temporarily disabled for development
from datetime import datetime, timedelta
from models import Order, Customer, Product, OrderItem, AuditLog
from app import db
from utils import log_audit
import csv
import io
import pandas as pd

orders_bp = Blueprint('orders', __name__)

@orders_bp.route('/')
def list_orders():
    page = request.args.get('page', 1, type=int)
    status_filter = request.args.get('status', '')
    payment_filter = request.args.get('payment', '')
    search = request.args.get('search', '')
    date_from = request.args.get('date_from', '')
    date_to = request.args.get('date_to', '')
    
    query = Order.query
    
    # Apply filters
    if status_filter:
        query = query.filter(Order.status == status_filter)
    if payment_filter:
        query = query.filter(Order.payment_status == payment_filter)
    if search:
        query = query.join(Customer).filter(
            db.or_(
                Order.order_number.contains(search),
                Customer.name.contains(search),
                Order.tracking_number.contains(search)
            )
        )
    if date_from:
        query = query.filter(Order.order_date >= datetime.strptime(date_from, '%Y-%m-%d'))
    if date_to:
        query = query.filter(Order.order_date <= datetime.strptime(date_to, '%Y-%m-%d'))
    
    orders = query.order_by(Order.created_at.desc()).paginate(
        page=page, per_page=20, error_out=False
    )
    
    return render_template('orders/list.html', orders=orders,
                         status_filter=status_filter, payment_filter=payment_filter,
                         search=search, date_from=date_from, date_to=date_to)

@orders_bp.route('/<int:order_id>')

def order_detail(order_id):
    order = Order.query.get_or_404(order_id)
    return render_template('orders/detail.html', order=order)

@orders_bp.route('/<int:order_id>/confirm-payment', methods=['POST'])

def confirm_payment(order_id):
    order = Order.query.get_or_404(order_id)
    
    if order.payment_status != 'pending':
        flash('Payment already confirmed', 'warning')
        return redirect(url_for('orders.order_detail', order_id=order_id))
    
    # Confirm payment and set delivery date
    old_status = order.payment_status
    order.payment_status = 'confirmed'
    order.delivery_date = (datetime.utcnow() + timedelta(days=1)).date()
    
    # Reserve stock for order items
    for item in order.order_items:
        if item.product.available_qty < item.quantity:
            flash(f'Insufficient stock for {item.product.name}', 'error')
            return redirect(url_for('orders.order_detail', order_id=order_id))
        item.product.reserved_qty += item.quantity
    
    # Capture shipping address from customer
    if not order.shipping_address:
        order.shipping_address = order.customer.address
    
    db.session.commit()
    
    # Log audit
    log_audit('payment_confirmed', 'order', order.id, order.id, 1,
              f'Payment status: {old_status}', f'Payment status: confirmed')
    
    flash('Payment confirmed successfully', 'success')
    return redirect(url_for('orders.order_detail', order_id=order_id))

@orders_bp.route('/bulk-confirm-payment', methods=['POST'])

def bulk_confirm_payment():
    order_ids = request.form.getlist('order_ids')
    confirmed_count = 0
    
    for order_id in order_ids:
        order = Order.query.get(order_id)
        if order and order.payment_status == 'pending':
            order.payment_status = 'confirmed'
            order.delivery_date = (datetime.utcnow() + timedelta(days=1)).date()
            
            # Reserve stock
            stock_available = True
            for item in order.order_items:
                if item.product.available_qty < item.quantity:
                    stock_available = False
                    break
            
            if stock_available:
                for item in order.order_items:
                    item.product.reserved_qty += item.quantity
                confirmed_count += 1
                
                log_audit('payment_confirmed', 'order', order.id, order.id, 1,
                         'Payment status: pending', 'Payment status: confirmed')
    
    db.session.commit()
    flash(f'Confirmed payment for {confirmed_count} orders', 'success')
    return redirect(url_for('orders.list_orders'))

@orders_bp.route('/export-addresses')

def export_addresses():
    status_filter = request.args.get('status', 'confirmed')
    
    orders = Order.query.filter(Order.payment_status == status_filter).all()
    
    # Create CSV data
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Headers
    writer.writerow(['Order Number', 'Customer Name', 'Phone', 'Email', 'Address', 'Delivery Date'])
    
    # Data rows
    for order in orders:
        writer.writerow([
            order.order_number,
            order.customer.name,
            order.customer.phone or '',
            order.customer.email or '',
            order.shipping_address or order.customer.address or '',
            order.delivery_date.strftime('%Y-%m-%d') if order.delivery_date else ''
        ])
    
    # Create file-like object
    output.seek(0)
    file_data = io.BytesIO()
    file_data.write(output.getvalue().encode('utf-8'))
    file_data.seek(0)
    
    return send_file(
        file_data,
        mimetype='text/csv',
        as_attachment=True,
        download_name=f'addresses_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
    )

@orders_bp.route('/<int:order_id>/update-address', methods=['POST'])

def update_address(order_id):
    order = Order.query.get_or_404(order_id)
    new_address = request.form['shipping_address']
    
    old_address = order.shipping_address
    order.shipping_address = new_address
    db.session.commit()
    
    log_audit('address_updated', 'order', order.id, order.id, 1,
              f'Address: {old_address}', f'Address: {new_address}')
    
    flash('Shipping address updated successfully', 'success')
    return redirect(url_for('orders.order_detail', order_id=order_id))

@orders_bp.route('/<int:order_id>/update-tracking', methods=['POST'])

def update_tracking(order_id):
    order = Order.query.get_or_404(order_id)
    tracking_number = request.form['tracking_number']
    
    old_tracking = order.tracking_number
    order.tracking_number = tracking_number
    order.status = 'shipped'
    db.session.commit()
    
    log_audit('tracking_updated', 'order', order.id, order.id, 1,
              f'Tracking: {old_tracking}', f'Tracking: {tracking_number}')
    
    flash('Tracking number updated successfully', 'success')
    return redirect(url_for('orders.order_detail', order_id=order_id))

@orders_bp.route('/new', methods=['GET', 'POST'])
def new_order():
    products_query = Product.query.filter(Product.stock_qty > 0).all()
    
    # Convert products to dictionaries for JSON serialization
    products = [
        {
            'id': p.id,
            'name': p.name,
            'sku': p.sku,
            'price': float(p.price),
            'stock_qty': p.stock_qty
        }
        for p in products_query
    ]
    
    if request.method == 'POST':
        # Create or find customer
        customer_name = request.form['customer_name']
        customer_email = request.form.get('customer_email', '')
        customer_phone = request.form.get('customer_phone', '')
        customer_address = request.form['customer_address']
        
        customer = Customer.query.filter_by(email=customer_email).first() if customer_email else None
        if not customer:
            customer = Customer(
                name=customer_name,
                email=customer_email,
                phone=customer_phone,
                address=customer_address
            )
            db.session.add(customer)
            db.session.flush()  # Get the customer ID
        
        # Create order
        order_number = f"ORD-{datetime.utcnow().strftime('%Y%m%d')}-{Customer.query.count() + 1:04d}"
        order = Order(
            order_number=order_number,
            customer_id=customer.id,
            order_date=datetime.utcnow().date(),
            status='pending',
            payment_status='pending',
            shipping_address=customer_address
        )
        db.session.add(order)
        db.session.flush()  # Get the order ID
        
        # Add order items
        total_amount = 0
        item_count = int(request.form.get('item_count', 0))
        
        for i in range(1, item_count + 1):
            product_id = request.form.get(f'product_{i}')
            quantity = request.form.get(f'quantity_{i}')
            
            if product_id and quantity:
                product = Product.query.get(product_id)
                if product and int(quantity) > 0:
                    order_item = OrderItem(
                        order_id=order.id,
                        product_id=product.id,
                        quantity=int(quantity),
                        unit_price=product.price
                    )
                    db.session.add(order_item)
                    total_amount += product.price * int(quantity)
        
        order.total_amount = total_amount
        db.session.commit()
        
        flash(f'Order {order_number} created successfully', 'success')
        return redirect(url_for('orders.order_detail', order_id=order.id))
    
    return render_template('orders/new.html', products=products)
