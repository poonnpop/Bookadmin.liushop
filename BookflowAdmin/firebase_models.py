from datetime import datetime
from firebase_config import get_db
from werkzeug.security import generate_password_hash, check_password_hash
import uuid

class FirebaseModel:
    """Base class for Firebase models"""
    
    def __init__(self):
        self.db = get_db()
        self.id = None
    
    def to_dict(self):
        """Convert model to dictionary for Firestore"""
        return {}
    
    @classmethod
    def from_dict(cls, data, doc_id=None):
        """Create model instance from Firestore document"""
        instance = cls()
        if doc_id:
            instance.id = doc_id
        return instance

class User(FirebaseModel):
    def __init__(self, username=None, email=None, password=None, role='staff'):
        super().__init__()
        self.id = None
        self.username = username
        self.email = email
        self.password_hash = generate_password_hash(password) if password else None
        self.role = role
        self.created_at = datetime.now()
        self.is_active = True
    
    def to_dict(self):
        return {
            'username': self.username,
            'email': self.email,
            'password_hash': self.password_hash,
            'role': self.role,
            'created_at': self.created_at,
            'is_active': self.is_active
        }
    
    @classmethod
    def from_dict(cls, data, doc_id=None):
        user = cls()
        user.id = doc_id
        user.username = data.get('username')
        user.email = data.get('email')
        user.password_hash = data.get('password_hash')
        user.role = data.get('role', 'staff')
        user.created_at = data.get('created_at')
        user.is_active = data.get('is_active', True)
        return user
    
    def save(self):
        """Save user to Firestore"""
        if self.id:
            self.db.collection('users').document(self.id).set(self.to_dict())
        else:
            doc_ref = self.db.collection('users').add(self.to_dict())
            self.id = doc_ref[1].id
        return self
    
    @classmethod
    def get_by_username(cls, username):
        """Get user by username"""
        db = get_db()
        users = db.collection('users').where('username', '==', username).limit(1).get()
        if users:
            doc = users[0]
            return cls.from_dict(doc.to_dict(), doc.id)
        return None
    
    @classmethod
    def get_by_id(cls, user_id):
        """Get user by ID"""
        db = get_db()
        doc = db.collection('users').document(user_id).get()
        if doc.exists:
            return cls.from_dict(doc.to_dict(), doc.id)
        return None
    
    def check_password(self, password):
        """Check if password matches"""
        if self.password_hash:
            return check_password_hash(self.password_hash, password)
        return False
    
    # Flask-Login required methods
    def is_authenticated(self):
        return True
    
    def is_anonymous(self):
        return False
    
    def get_id(self):
        return str(self.id)

class Product(FirebaseModel):
    def __init__(self, sku=None, title=None, price=0.0, stock_quantity=0, low_stock_threshold=10):
        super().__init__()
        self.id = None
        self.sku = sku
        self.title = title
        self.price = float(price)
        self.stock_quantity = int(stock_quantity)
        self.low_stock_threshold = int(low_stock_threshold)
        self.created_at = datetime.now()
        self.updated_at = datetime.now()
    
    def to_dict(self):
        return {
            'sku': self.sku,
            'title': self.title,
            'price': self.price,
            'stock_quantity': self.stock_quantity,
            'low_stock_threshold': self.low_stock_threshold,
            'created_at': self.created_at,
            'updated_at': self.updated_at
        }
    
    @classmethod
    def from_dict(cls, data, doc_id=None):
        product = cls()
        product.id = doc_id
        product.sku = data.get('sku')
        product.title = data.get('title')
        product.price = data.get('price', 0.0)
        product.stock_quantity = data.get('stock_quantity', 0)
        product.low_stock_threshold = data.get('low_stock_threshold', 10)
        product.created_at = data.get('created_at')
        product.updated_at = data.get('updated_at')
        return product
    
    def save(self):
        """Save product to Firestore"""
        self.updated_at = datetime.now()
        if self.id:
            self.db.collection('products').document(self.id).set(self.to_dict())
        else:
            doc_ref = self.db.collection('products').add(self.to_dict())
            self.id = doc_ref[1].id
        return self
    
    @classmethod
    def get_all(cls):
        """Get all products"""
        db = get_db()
        docs = db.collection('products').get()
        return [cls.from_dict(doc.to_dict(), doc.id) for doc in docs]
    
    @classmethod
    def get_by_id(cls, product_id):
        """Get product by ID"""
        db = get_db()
        doc = db.collection('products').document(product_id).get()
        if doc.exists:
            return cls.from_dict(doc.to_dict(), doc.id)
        return None

class Order(FirebaseModel):
    def __init__(self, customer_name=None, customer_email=None, customer_address=None, 
                 total_amount=0.0, status='pending'):
        super().__init__()
        self.id = None
        self.order_number = None
        self.customer_name = customer_name
        self.customer_email = customer_email
        self.customer_address = customer_address
        self.total_amount = float(total_amount)
        self.status = status  # pending, confirmed, shipped, delivered
        self.tracking_number = None
        self.created_at = datetime.now()
        self.updated_at = datetime.now()
        self.items = []  # List of order items
    
    def to_dict(self):
        return {
            'order_number': self.order_number,
            'customer_name': self.customer_name,
            'customer_email': self.customer_email,
            'customer_address': self.customer_address,
            'total_amount': self.total_amount,
            'status': self.status,
            'tracking_number': self.tracking_number,
            'created_at': self.created_at,
            'updated_at': self.updated_at,
            'items': self.items
        }
    
    @classmethod
    def from_dict(cls, data, doc_id=None):
        order = cls()
        order.id = doc_id
        order.order_number = data.get('order_number')
        order.customer_name = data.get('customer_name')
        order.customer_email = data.get('customer_email')
        order.customer_address = data.get('customer_address')
        order.total_amount = data.get('total_amount', 0.0)
        order.status = data.get('status', 'pending')
        order.tracking_number = data.get('tracking_number')
        order.created_at = data.get('created_at')
        order.updated_at = data.get('updated_at')
        order.items = data.get('items', [])
        return order
    
    def save(self):
        """Save order to Firestore"""
        self.updated_at = datetime.now()
        if not self.order_number:
            self.order_number = f"ORD-{datetime.now().strftime('%Y%m%d')}-{str(uuid.uuid4())[:8].upper()}"
        
        if self.id:
            self.db.collection('orders').document(self.id).set(self.to_dict())
        else:
            doc_ref = self.db.collection('orders').add(self.to_dict())
            self.id = doc_ref[1].id
        return self
    
    @classmethod
    def get_all(cls):
        """Get all orders"""
        db = get_db()
        docs = db.collection('orders').order_by('created_at', direction='DESCENDING').get()
        return [cls.from_dict(doc.to_dict(), doc.id) for doc in docs]
    
    @classmethod
    def get_by_status(cls, status):
        """Get orders by status"""
        db = get_db()
        docs = db.collection('orders').where('status', '==', status).get()
        return [cls.from_dict(doc.to_dict(), doc.id) for doc in docs]
    
    @classmethod
    def get_by_id(cls, order_id):
        """Get order by ID"""
        db = get_db()
        doc = db.collection('orders').document(order_id).get()
        if doc.exists:
            return cls.from_dict(doc.to_dict(), doc.id)
        return None

class AuditLog(FirebaseModel):
    def __init__(self, user_id=None, action=None, entity_type=None, entity_id=None, details=None):
        super().__init__()
        self.id = None
        self.user_id = user_id
        self.action = action
        self.entity_type = entity_type
        self.entity_id = entity_id
        self.details = details or {}
        self.timestamp = datetime.now()
    
    def to_dict(self):
        return {
            'user_id': self.user_id,
            'action': self.action,
            'entity_type': self.entity_type,
            'entity_id': self.entity_id,
            'details': self.details,
            'timestamp': self.timestamp
        }
    
    def save(self):
        """Save audit log to Firestore"""
        doc_ref = self.db.collection('audit_logs').add(self.to_dict())
        self.id = doc_ref[1].id
        return self