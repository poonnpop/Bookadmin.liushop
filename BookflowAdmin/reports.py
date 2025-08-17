from flask import Blueprint, render_template, request
from flask_login import login_required
from models import Order, Product, OrderItem, Customer
from app import db
from datetime import datetime, timedelta
from sqlalchemy import func, desc

reports_bp = Blueprint('reports', __name__)

@reports_bp.route('/dashboard')
def dashboard():
    today = datetime.utcnow().date()
    
    # Today's statistics
    today_orders = Order.query.filter(func.date(Order.order_date) == today).count()
    pending_orders = Order.query.filter_by(payment_status='pending').count()
    confirmed_orders = Order.query.filter_by(payment_status='confirmed', status='pending').count()
    shipped_orders = Order.query.filter_by(status='shipped').count()
    
    # Low stock products
    low_stock_products = Product.query.filter(Product.stock_qty <= Product.low_stock_threshold).all()
    
    # Recent orders
    recent_orders = Order.query.order_by(desc(Order.created_at)).limit(10).all()
    
    # Monthly revenue
    this_month_start = today.replace(day=1)
    monthly_revenue = db.session.query(func.sum(Order.total_amount)).filter(
        Order.order_date >= this_month_start,
        Order.payment_status == 'confirmed'
    ).scalar() or 0
    
    # Top products this month
    top_products = db.session.query(
        Product.name,
        func.sum(OrderItem.quantity).label('total_sold')
    ).join(OrderItem).join(Order).filter(
        Order.order_date >= this_month_start,
        Order.payment_status == 'confirmed'
    ).group_by(Product.id, Product.name).order_by(desc('total_sold')).limit(5).all()
    
    # Daily orders chart data (last 7 days)
    chart_data = []
    for i in range(6, -1, -1):
        date = today - timedelta(days=i)
        count = Order.query.filter(func.date(Order.order_date) == date).count()
        chart_data.append({
            'date': date.strftime('%m/%d'),
            'orders': count
        })
    
    return render_template('reports/dashboard.html',
                         today_orders=today_orders,
                         pending_orders=pending_orders,
                         confirmed_orders=confirmed_orders,
                         shipped_orders=shipped_orders,
                         low_stock_products=low_stock_products,
                         recent_orders=recent_orders,
                         monthly_revenue=monthly_revenue,
                         top_products=top_products,
                         chart_data=chart_data)

@reports_bp.route('/sales')
def sales_report():
    date_from = request.args.get('date_from', '')
    date_to = request.args.get('date_to', '')
    
    if not date_from:
        date_from = (datetime.utcnow() - timedelta(days=30)).strftime('%Y-%m-%d')
    if not date_to:
        date_to = datetime.utcnow().strftime('%Y-%m-%d')
    
    # Sales summary
    query = Order.query.filter(Order.payment_status == 'confirmed')
    if date_from:
        query = query.filter(Order.order_date >= datetime.strptime(date_from, '%Y-%m-%d'))
    if date_to:
        query = query.filter(Order.order_date <= datetime.strptime(date_to, '%Y-%m-%d'))
    
    total_orders = query.count()
    total_revenue = query.with_entities(func.sum(Order.total_amount)).scalar() or 0
    avg_order_value = total_revenue / total_orders if total_orders > 0 else 0
    
    # Daily breakdown
    daily_sales = db.session.query(
        func.date(Order.order_date).label('date'),
        func.count(Order.id).label('orders'),
        func.sum(Order.total_amount).label('revenue')
    ).filter(
        Order.payment_status == 'confirmed',
        Order.order_date >= datetime.strptime(date_from, '%Y-%m-%d'),
        Order.order_date <= datetime.strptime(date_to, '%Y-%m-%d')
    ).group_by(func.date(Order.order_date)).order_by('date').all()
    
    return render_template('reports/sales.html',
                         date_from=date_from,
                         date_to=date_to,
                         total_orders=total_orders,
                         total_revenue=total_revenue,
                         avg_order_value=avg_order_value,
                         daily_sales=daily_sales)

@reports_bp.route('/inventory')
def inventory_report():
    # Stock levels
    products = Product.query.order_by(Product.name).all()
    
    # Calculate total inventory value
    total_value = sum(p.stock_qty * p.price for p in products)
    
    # Low stock count
    low_stock_count = len([p for p in products if p.is_low_stock])
    
    # Out of stock count
    out_of_stock_count = len([p for p in products if p.stock_qty == 0])
    
    return render_template('reports/inventory.html',
                         products=products,
                         total_value=total_value,
                         low_stock_count=low_stock_count,
                         out_of_stock_count=out_of_stock_count)
