from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
import os
import secrets
from datetime import datetime
import sqlite3

app = Flask(__name__)
# Get secret key from environment variable or generate a random one
app.config['SECRET_KEY'] = os.environ.get('FLASK_SECRET_KEY') or secrets.token_hex(32)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///ration_card.db'
db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

ADMIN_USERNAME = 'admin'
ADMIN_PASSWORD = 'admin123'

# Database Models
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(120), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    is_active = db.Column(db.Boolean, default=True)
    phone_number = db.Column(db.String(15), nullable=True)
    address = db.Column(db.String(200), nullable=True)
    email_notifications = db.Column(db.Boolean, default=True)
    sms_notifications = db.Column(db.Boolean, default=True)
    language = db.Column(db.String(5), default='en')
    family_members = db.relationship('FamilyMember', backref='user', lazy=True)
    notifications = db.relationship('Notification', backref='user', lazy=True)
    allocations = db.relationship('RationAllocation', backref='user', lazy=True)

class FamilyMember(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), nullable=False)
    aadhar_number = db.Column(db.String(12), unique=True, nullable=False)
    is_verified = db.Column(db.Boolean, default=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    date_of_birth = db.Column(db.Date)
    gender = db.Column(db.String(10))
    relationship = db.Column(db.String(50))
    category_id = db.Column(db.Integer, db.ForeignKey('ration_category.id'))
    income = db.Column(db.Float)  # Annual income
    verification_date = db.Column(db.DateTime)
    rejection_reason = db.Column(db.String(200))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class RationAllocation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    item_id = db.Column(db.Integer, db.ForeignKey('ration_item.id'), nullable=False)
    quantity = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), default='pending')  # pending, approved, collected, rejected
    collection_center_id = db.Column(db.Integer, db.ForeignKey('collection_center.id'))
    collection_date = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Define relationships without backrefs
    item = db.relationship('RationItem', backref=db.backref('allocations', lazy=True))
    collection_center = db.relationship('CollectionCenter', lazy=True)

    @property
    def total_price(self):
        """Calculate total price for this allocation"""
        return self.quantity * self.item.price_per_unit

    def approve(self):
        """Approve the allocation"""
        if self.status == 'pending':
            self.status = 'approved'
            db.session.commit()
            return True
        return False

    def reject(self, reason=None):
        """Reject the allocation"""
        if self.status == 'pending':
            self.status = 'rejected'
            # Create notification for user
            notification = Notification(
                user_id=self.user_id,
                title='Ration Allocation Rejected',
                message=f'Your ration allocation for {self.item.name} has been rejected. {reason if reason else ""}',
                notification_type='allocation'
            )
            db.session.add(notification)
            db.session.commit()
            return True
        return False

    def mark_as_collected(self, collection_center_id):
        """Mark the allocation as collected"""
        if self.status == 'approved':
            if self.item.stock_quantity < self.quantity:
                return False

            self.status = 'collected'
            self.collection_date = datetime.utcnow()
            self.collection_center_id = collection_center_id
            
            # Update stock quantity
            self.item.stock_quantity -= self.quantity
            self.item.last_stock_update = datetime.utcnow()

            history = RationCollectionHistory(
                user_id=self.user_id,
                allocation_id=self.id,
                item_id=self.item_id,
                center_id=collection_center_id,
                quantity=self.quantity,
                total_price=self.total_price
            )
            db.session.add(history)
            
            # Create notification for user
            notification = Notification(
                user_id=self.user_id,
                title='Ration Collected',
                message=f'You have successfully collected {self.quantity}{self.item.unit} of {self.item.name}.',
                notification_type='collection'
            )
            db.session.add(notification)
            db.session.commit()
            return True
        return False

    @classmethod
    def get_pending_allocations(cls):
        """Get all pending allocations"""
        return cls.query.filter_by(status='pending').all()

    @classmethod
    def get_user_allocations(cls, user_id, status=None):
        """Get all allocations for a specific user, optionally filtered by status"""
        query = cls.query.filter_by(user_id=user_id)
        if status:
            query = query.filter_by(status=status)
        return query.order_by(cls.created_at.desc()).all()

    @classmethod
    def get_center_allocations(cls, center_id, status=None):
        """Get all allocations for a specific collection center, optionally filtered by status"""
        query = cls.query.filter_by(collection_center_id=center_id)
        if status:
            query = query.filter_by(status=status)
        return query.order_by(cls.created_at.desc()).all()


class FamilyAllocationMember(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    allocation_id = db.Column(
        db.Integer,
        db.ForeignKey('ration_allocation.id'),
        nullable=False
    )

    member_id = db.Column(
        db.Integer,
        db.ForeignKey('family_member.id'),
        nullable=False
    )

    quantity = db.Column(db.Float, nullable=False)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    allocation = db.relationship(
        'RationAllocation',
        backref=db.backref('member_allocations', lazy=True, cascade="all, delete-orphan")
    )

    member = db.relationship('FamilyMember', lazy=True)
    
class CollectionCenter(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    address = db.Column(db.String(200), nullable=False)
    contact_number = db.Column(db.String(15))
    in_charge = db.Column(db.String(100))
    working_hours = db.Column(db.String(100))
    allocations = db.relationship(
        'RationAllocation',
        backref=db.backref('center', lazy=True, overlaps='collection_center'),
        lazy=True,
        overlaps='collection_center'
    )

class Notification(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    title = db.Column(db.String(100), nullable=False)
    message = db.Column(db.Text, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    is_read = db.Column(db.Boolean, default=False)
    notification_type = db.Column(db.String(50))  # e.g., 'verification', 'allocation', 'collection'

class RationStock(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    item_name = db.Column(db.String(100), nullable=False)
    quantity = db.Column(db.Float, nullable=False)
    unit = db.Column(db.String(20), nullable=False)
    price_per_unit = db.Column(db.Float, nullable=False)
    last_updated = db.Column(db.DateTime, default=datetime.utcnow)
    center_id = db.Column(db.Integer, db.ForeignKey('collection_center.id'))

class RationCollectionHistory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    allocation_id = db.Column(db.Integer, db.ForeignKey('ration_allocation.id'), nullable=False)
    item_id = db.Column(db.Integer, db.ForeignKey('ration_item.id'), nullable=False)
    center_id = db.Column(db.Integer, db.ForeignKey('collection_center.id'))
    quantity = db.Column(db.Float, nullable=False)
    total_price = db.Column(db.Float, nullable=False, default=0)
    collected_at = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship('User', lazy=True)
    allocation = db.relationship('RationAllocation', lazy=True)
    item = db.relationship('RationItem', lazy=True)
    center = db.relationship('CollectionCenter', lazy=True)

class StockTransaction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    item_id = db.Column(db.Integer, db.ForeignKey('ration_item.id'), nullable=False)
    operation = db.Column(db.String(20), nullable=False)
    quantity = db.Column(db.Float, nullable=False)
    previous_quantity = db.Column(db.Float, nullable=False)
    new_quantity = db.Column(db.Float, nullable=False)
    reason = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    item = db.relationship('RationItem', lazy=True)

class RationCategory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)
    monthly_limit = db.Column(db.Float, nullable=False)  # in kg
    price_per_kg = db.Column(db.Float, nullable=False)
    description = db.Column(db.String(200))
    items = db.relationship('RationItem', backref='category', lazy=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class RationItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('ration_category.id'))
    stock_quantity = db.Column(db.Float, default=0.0)
    unit = db.Column(db.String(10), default='kg')
    price_per_unit = db.Column(db.Float, nullable=False)
    last_stock_update = db.Column(db.DateTime, default=datetime.utcnow)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Import routes after app initialization to avoid circular imports
from routes import *

# Create database tables and handle migrations
def init_db():
    with app.app_context():
        # Check if database exists
        if not os.path.exists('instance/ration_card.db'):
            db.create_all()
            
            # Create default ration categories
            bpl = RationCategory(
                name='BPL',
                monthly_limit=35.0,  # 35kg per person for BPL
                price_per_kg=3.0,
                description='Below Poverty Line category with maximum subsidy'
            )
            
            apl = RationCategory(
                name='APL',
                monthly_limit=25.0,  # 25kg per person for APL
                price_per_kg=7.0,
                description='Above Poverty Line category with partial subsidy'
            )
            
            antyodaya = RationCategory(
                name='Antyodaya',
                monthly_limit=45.0,  # 45kg per person for Antyodaya
                price_per_kg=2.0,
                description='Special category for poorest of poor'
            )
            
            db.session.add_all([bpl, apl, antyodaya])
            db.session.commit()
            
            # Create default ration items
            items = [
                RationItem(
                    name='Rice',
                    category_id=bpl.id,
                    stock_quantity=1000.0,
                    unit='kg',
                    price_per_unit=3.0
                ),
                RationItem(
                    name='Wheat',
                    category_id=bpl.id,
                    stock_quantity=1000.0,
                    unit='kg',
                    price_per_unit=2.0
                ),
                RationItem(
                    name='Sugar',
                    category_id=bpl.id,
                    stock_quantity=500.0,
                    unit='kg',
                    price_per_unit=15.0
                )
            ]
            db.session.add_all(items)
            db.session.commit()
        else:
            db.create_all()
            # Add new columns to existing tables if needed
            try:
                with sqlite3.connect('instance/ration_card.db') as conn:
                    cursor = conn.cursor()
                    
                    # Check if columns exist and add them if they don't
                    cursor.execute("PRAGMA table_info(ration_item)")
                    columns = [column[1] for column in cursor.fetchall()]
                    
                    if 'category_id' not in columns:
                        cursor.execute("ALTER TABLE ration_item ADD COLUMN category_id INTEGER REFERENCES ration_category(id)")

                    cursor.execute("PRAGMA table_info(ration_collection_history)")
                    history_columns = [column[1] for column in cursor.fetchall()]
                    if history_columns:
                        if 'allocation_id' not in history_columns:
                            cursor.execute("ALTER TABLE ration_collection_history ADD COLUMN allocation_id INTEGER")
                        if 'center_id' not in history_columns:
                            cursor.execute("ALTER TABLE ration_collection_history ADD COLUMN center_id INTEGER")
                            if 'collection_center_id' in history_columns:
                                cursor.execute("UPDATE ration_collection_history SET center_id = collection_center_id WHERE center_id IS NULL")
                        if 'total_price' not in history_columns:
                            cursor.execute("ALTER TABLE ration_collection_history ADD COLUMN total_price FLOAT DEFAULT 0")

                    cursor.execute("SELECT id, name, stock_quantity FROM ration_item ORDER BY id")
                    canonical_items = {}
                    duplicate_items = []
                    for item_id, name, stock_quantity in cursor.fetchall():
                        key = (name or '').strip().lower()
                        if key in canonical_items:
                            canonical_id = canonical_items[key]
                            cursor.execute(
                                "UPDATE ration_item SET stock_quantity = COALESCE(stock_quantity, 0) + ? WHERE id = ?",
                                (stock_quantity or 0, canonical_id)
                            )
                            cursor.execute("UPDATE ration_allocation SET item_id = ? WHERE item_id = ?", (canonical_id, item_id))
                            duplicate_items.append(item_id)
                        else:
                            canonical_items[key] = item_id

                    for item_id in duplicate_items:
                        cursor.execute("DELETE FROM ration_item WHERE id = ?", (item_id,))

                    cursor.execute("""
                        SELECT user_id, item_id, status, MIN(id) AS keep_id
                        FROM ration_allocation
                        WHERE status IN ('pending', 'approved')
                        GROUP BY user_id, item_id, status
                        HAVING COUNT(*) > 1
                    """)
                    for user_id, item_id, status, keep_id in cursor.fetchall():
                        cursor.execute(
                            "DELETE FROM ration_allocation WHERE user_id = ? AND item_id = ? AND status = ? AND id <> ?",
                            (user_id, item_id, status, keep_id)
                        )
                    
                    conn.commit()
            except sqlite3.Error as e:
                print(f"Database error: {e}")
                # If there's an error, recreate the database
                os.remove('instance/ration_card.db')
                db.create_all()

        admin_user = User.query.filter_by(username=ADMIN_USERNAME).first()
        admin_hash = generate_password_hash(ADMIN_PASSWORD)
        if admin_user:
            admin_user.password_hash = admin_hash
            admin_user.is_admin = True
            admin_user.is_active = True
        else:
            admin_user = User(
                username=ADMIN_USERNAME,
                email='admin@ration.local',
                password_hash=admin_hash,
                is_admin=True,
                is_active=True
            )
            db.session.add(admin_user)
        db.session.commit()

init_db()

if __name__ == '__main__':
    app.run(debug=True) 
