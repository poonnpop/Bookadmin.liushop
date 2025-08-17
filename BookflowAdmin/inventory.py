from flask import Blueprint, render_template, request, redirect, url_for, flash, Response, make_response
# Authentication temporarily disabled for development
from models import Product, StockLog
from app import db
from utils import log_audit
import csv
import io
import pandas as pd

inventory_bp = Blueprint('inventory', __name__)

@inventory_bp.route('/')
def list_products():
    search = request.args.get('search', '')
    low_stock_only = request.args.get('low_stock', False)
    
    query = Product.query
    
    if search:
        query = query.filter(
            db.or_(
                Product.sku.contains(search),
                Product.name.contains(search)
            )
        )
    
    if low_stock_only:
        query = query.filter(Product.stock_qty <= Product.low_stock_threshold)
    
    products = query.order_by(Product.name).all()
    
    return render_template('inventory/list.html', products=products, 
                         search=search, low_stock_only=low_stock_only)

@inventory_bp.route('/adjust/<int:product_id>', methods=['GET', 'POST'])
def adjust_stock(product_id):
    product = Product.query.get_or_404(product_id)
    
    if request.method == 'POST':
        adjustment_type = request.form['adjustment_type']
        quantity = int(request.form['quantity'])
        reason = request.form['reason']
        
        old_stock = product.stock_qty
        
        if adjustment_type == 'add':
            product.stock_qty += quantity
            change_qty = quantity
        else:  # subtract
            if product.available_qty < quantity:
                flash('Cannot subtract more than available quantity', 'error')
                return redirect(url_for('inventory.adjust_stock', product_id=product_id))
            product.stock_qty -= quantity
            change_qty = -quantity
        
        # Log the stock change
        stock_log = StockLog(
            product_id=product.id,
            change_qty=change_qty,
            reason=reason,
            user_id=1
        )
        
        db.session.add(stock_log)
        db.session.commit()
        
        log_audit('stock_adjusted', 'product', product.id, None, 1,
                  f'Stock: {old_stock}', f'Stock: {product.stock_qty}')
        
        flash(f'Stock adjusted successfully for {product.name}', 'success')
        return redirect(url_for('inventory.list_products'))
    
    return render_template('inventory/adjust.html', product=product)

@inventory_bp.route('/add-product', methods=['GET', 'POST'])

def add_product():
    
    if request.method == 'POST':
        sku = request.form['sku']
        name = request.form['name']
        price = float(request.form['price'])
        initial_stock = int(request.form.get('initial_stock', 0))
        low_stock_threshold = int(request.form.get('low_stock_threshold', 10))
        
        # Check if SKU already exists
        if Product.query.filter_by(sku=sku).first():
            flash('Product with this SKU already exists', 'error')
            return render_template('inventory/add_product.html')
        
        product = Product(
            sku=sku,
            name=name,
            price=price,
            stock_qty=initial_stock,
            low_stock_threshold=low_stock_threshold
        )
        
        db.session.add(product)
        db.session.commit()
        
        # Log initial stock if any
        if initial_stock > 0:
            stock_log = StockLog(
                product_id=product.id,
                change_qty=initial_stock,
                reason='Initial stock',
                user_id=1
            )
            db.session.add(stock_log)
            db.session.commit()
        
        log_audit('product_created', 'product', product.id, None, 1,
                  '', f'Product created: {product.name}')
        
        flash(f'Product {product.name} created successfully', 'success')
        return redirect(url_for('inventory.list_products'))
    
    return render_template('inventory/add_product.html')

@inventory_bp.route('/stock-history/<int:product_id>')
def stock_history(product_id):
    product = Product.query.get_or_404(product_id)
    stock_logs = StockLog.query.filter_by(product_id=product_id).order_by(StockLog.created_at.desc()).all()
    
    return render_template('inventory/stock_history.html', product=product, stock_logs=stock_logs)

@inventory_bp.route('/export-csv')
def export_csv():
    """Export all products to CSV"""
    products = Product.query.order_by(Product.name).all()
    
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Write header
    writer.writerow(['SKU', 'Name', 'Price', 'Stock Quantity', 'Low Stock Threshold'])
    
    # Write data
    for product in products:
        writer.writerow([
            product.sku,
            product.name,
            product.price,
            product.stock_qty,
            product.low_stock_threshold
        ])
    
    # Create response
    output.seek(0)
    response = make_response(output.getvalue())
    response.headers['Content-Type'] = 'text/csv'
    response.headers['Content-Disposition'] = 'attachment; filename=inventory_export.csv'
    
    log_audit('inventory_exported', 'product', None, None, 1,
              '', 'Inventory exported to CSV')
    
    return response

@inventory_bp.route('/import-csv', methods=['GET', 'POST'])
def import_csv():
    """Import products from CSV"""
    if request.method == 'POST':
        if 'file' not in request.files:
            flash('No file selected', 'error')
            return redirect(request.url)
        
        file = request.files['file']
        if file.filename == '':
            flash('No file selected', 'error')
            return redirect(request.url)
        
        if not file.filename.lower().endswith('.csv'):
            flash('File must be a CSV file', 'error')
            return redirect(request.url)
        
        try:
            # Read CSV file
            stream = io.StringIO(file.stream.read().decode("UTF8"), newline=None)
            csv_input = csv.reader(stream)
            
            # Skip header row
            next(csv_input, None)
            
            imported_count = 0
            updated_count = 0
            error_count = 0
            
            for row in csv_input:
                if len(row) < 5:
                    error_count += 1
                    continue
                
                sku, name, price, stock_qty, low_stock_threshold = row[:5]
                
                try:
                    # Check if product exists
                    existing_product = Product.query.filter_by(sku=sku).first()
                    
                    if existing_product:
                        # Update existing product
                        old_values = f'Name: {existing_product.name}, Price: {existing_product.price}, Stock: {existing_product.stock_qty}'
                        
                        existing_product.name = name
                        existing_product.price = float(price)
                        existing_product.stock_qty = int(stock_qty)
                        existing_product.low_stock_threshold = int(low_stock_threshold)
                        
                        new_values = f'Name: {existing_product.name}, Price: {existing_product.price}, Stock: {existing_product.stock_qty}'
                        
                        log_audit('product_updated', 'product', existing_product.id, None, 1,
                                  old_values, new_values)
                        
                        updated_count += 1
                    else:
                        # Create new product
                        product = Product(
                            sku=sku,
                            name=name,
                            price=float(price),
                            stock_qty=int(stock_qty),
                            low_stock_threshold=int(low_stock_threshold)
                        )
                        
                        db.session.add(product)
                        db.session.flush()  # Get the ID
                        
                        log_audit('product_created', 'product', product.id, None, 1,
                                  '', f'Product created via CSV import: {product.name}')
                        
                        imported_count += 1
                        
                except ValueError as e:
                    error_count += 1
                    continue
            
            db.session.commit()
            
            # Show results
            messages = []
            if imported_count > 0:
                messages.append(f'{imported_count} products imported')
            if updated_count > 0:
                messages.append(f'{updated_count} products updated')
            if error_count > 0:
                messages.append(f'{error_count} rows had errors')
            
            flash(', '.join(messages), 'success' if error_count == 0 else 'warning')
            
        except Exception as e:
            flash(f'Error processing CSV file: {str(e)}', 'error')
            
        return redirect(url_for('inventory.list_products'))
    
    return render_template('inventory/import_csv.html')
