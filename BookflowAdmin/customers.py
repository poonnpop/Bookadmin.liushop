from flask import Blueprint, render_template, request, redirect, url_for, flash
from models import Customer, Order
from app import db
from utils import log_audit

customers_bp = Blueprint('customers', __name__)

@customers_bp.route('/')
def list_customers():
    search = request.args.get('search', '')
    
    query = Customer.query
    
    if search:
        query = query.filter(
            db.or_(
                Customer.name.contains(search),
                Customer.email.contains(search),
                Customer.phone.contains(search)
            )
        )
    
    customers = query.order_by(Customer.name).all()
    
    return render_template('customers/list.html', customers=customers, search=search)

@customers_bp.route('/new', methods=['GET', 'POST'])
def new_customer():
    if request.method == 'POST':
        import re
        customer_info = request.form['customer_info'].strip()
        
        # Parse the customer information
        lines = [line.strip() for line in customer_info.split('\n') if line.strip()]
        
        # Extract name (first non-empty line)
        name = lines[0] if lines else 'Unknown Customer'
        
        # Extract email using regex
        email = None
        phone = None
        address_lines = []
        
        for line in lines[1:]:
            # Check if line contains email
            email_match = re.search(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', line)
            if email_match and not email:
                email = email_match.group()
                continue
            
            # Check if line contains phone number
            phone_match = re.search(r'[\+]?[1-9]?[\d\s\-\(\)]{7,15}', line)
            if phone_match and not phone and any(char.isdigit() for char in line):
                phone = line
                continue
            
            # Everything else is address
            address_lines.append(line)
        
        address = '\n'.join(address_lines) if address_lines else None
        
        # Check if email already exists
        if email and Customer.query.filter_by(email=email).first():
            flash('Customer with this email already exists', 'error')
            return render_template('customers/new.html')
        
        customer = Customer(
            name=name,
            email=email,
            phone=phone,
            address=address
        )
        
        db.session.add(customer)
        db.session.commit()
        
        log_audit('customer_created', 'customer', customer.id, None, 1,
                  '', f'Customer created: {customer.name}')
        
        flash(f'Customer {customer.name} created successfully', 'success')
        return redirect(url_for('customers.list_customers'))
    
    return render_template('customers/new.html')

@customers_bp.route('/<int:customer_id>')
def customer_detail(customer_id):
    customer = Customer.query.get_or_404(customer_id)
    orders = Order.query.filter_by(customer_id=customer_id).order_by(Order.created_at.desc()).all()
    
    return render_template('customers/detail.html', customer=customer, orders=orders)

@customers_bp.route('/<int:customer_id>/edit', methods=['GET', 'POST'])
def edit_customer(customer_id):
    customer = Customer.query.get_or_404(customer_id)
    
    if request.method == 'POST':
        import re
        old_values = f'Name: {customer.name}, Email: {customer.email}'
        
        customer_info = request.form['customer_info'].strip()
        
        # Parse the customer information
        lines = [line.strip() for line in customer_info.split('\n') if line.strip()]
        
        # Extract name (first non-empty line)
        name = lines[0] if lines else customer.name
        
        # Extract email using regex
        email = None
        phone = None
        address_lines = []
        
        for line in lines[1:]:
            # Check if line contains email
            email_match = re.search(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', line)
            if email_match and not email:
                email = email_match.group()
                continue
            
            # Check if line contains phone number
            phone_match = re.search(r'[\+]?[1-9]?[\d\s\-\(\)]{7,15}', line)
            if phone_match and not phone and any(char.isdigit() for char in line):
                phone = line
                continue
            
            # Everything else is address
            address_lines.append(line)
        
        address = '\n'.join(address_lines) if address_lines else None
        
        customer.name = name
        customer.email = email
        customer.phone = phone
        customer.address = address
        
        new_values = f'Name: {customer.name}, Email: {customer.email}'
        
        db.session.commit()
        
        log_audit('customer_updated', 'customer', customer.id, None, 1,
                  old_values, new_values)
        
        flash(f'Customer {customer.name} updated successfully', 'success')
        return redirect(url_for('customers.customer_detail', customer_id=customer_id))
    
    return render_template('customers/edit.html', customer=customer)