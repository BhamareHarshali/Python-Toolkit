from app import app, db, User, FamilyMember, RationAllocation, RationCategory, RationItem, CollectionCenter, RationStock, RationCollectionHistory, StockTransaction, Notification, ADMIN_USERNAME, ADMIN_PASSWORD
from flask import render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
from sqlalchemy import func

def sync_family_allocations(user_id, category_id=None, center_id=None):
    """Keep active allocations aligned with verified family members."""
    verified_members = FamilyMember.query.filter_by(user_id=user_id, is_verified=True).all()
    if not verified_members:
        return 0

    category_id = category_id or verified_members[0].category_id
    category = RationCategory.query.get(category_id) if category_id else RationCategory.query.first()
    if not category:
        return 0

    items = RationItem.query.filter_by(category_id=category.id).order_by(RationItem.name.asc()).all()
    if not items:
        items = RationItem.query.order_by(RationItem.name.asc()).all()
    unique_items = {}
    for item in items:
        unique_items.setdefault(item.name.strip().lower(), item)
    items = list(unique_items.values())
    if not items:
        return 0

    total_family_ration = len(verified_members) * category.monthly_limit
    per_item_quantity = round(total_family_ration / len(items), 2)

    for item in items:
        allocation = RationAllocation.query.filter(
            RationAllocation.user_id == user_id,
            RationAllocation.item_id == item.id,
            RationAllocation.status.in_(['pending', 'approved'])
        ).first()
        if allocation:
            allocation.quantity = per_item_quantity
            allocation.status = 'approved'
            allocation.updated_at = datetime.utcnow()
            if center_id:
                allocation.collection_center_id = center_id
        else:
            db.session.add(RationAllocation(
                user_id=user_id,
                item_id=item.id,
                quantity=per_item_quantity,
                status='approved',
                collection_center_id=center_id if center_id else None
            ))

    return total_family_ration

# ─── PUBLIC ROUTES ──────────────────────────────────────────────────────────

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password')
        phone_number = request.form.get('phone_number', '').strip()
        address = request.form.get('address', '').strip()

        # Prevent registration with admin username
        if username.lower() == ADMIN_USERNAME.lower():
            flash('This username is reserved. Please choose a different username.', 'danger')
            return redirect(url_for('register'))

        if User.query.filter_by(username=username).first():
            flash('Username already exists. Please choose another.', 'danger')
            return redirect(url_for('register'))

        if User.query.filter_by(email=email).first():
            flash('Email already registered. Please login.', 'danger')
            return redirect(url_for('register'))

        user = User(
            username=username,
            email=email,
            password_hash=generate_password_hash(password),
            is_admin=False,
            phone_number=phone_number,
            address=address
        )
        db.session.add(user)
        db.session.commit()
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('login'))

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password')

        # Check hardcoded admin first
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            admin_user = User.query.filter_by(username=ADMIN_USERNAME).first()
            if admin_user:
                login_user(admin_user)
                flash('Welcome back, Admin!', 'success')
                return redirect(url_for('admin_dashboard'))

        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password_hash, password):
            if not user.is_active:
                flash('Your account has been blocked. Contact admin.', 'danger')
                return redirect(url_for('login'))
            login_user(user)
            if user.is_admin:
                return redirect(url_for('admin_dashboard'))
            return redirect(url_for('dashboard'))

        flash('Invalid username or password.', 'danger')
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))

# ─── USER ROUTES ────────────────────────────────────────────────────────────

@app.route('/dashboard')
@login_required
def dashboard():
    if current_user.is_admin:
        return redirect(url_for('admin_dashboard'))
    family_members = FamilyMember.query.filter_by(user_id=current_user.id).all()
    allocations = RationAllocation.query.filter_by(user_id=current_user.id).order_by(RationAllocation.created_at.desc()).all()
    collection_history = RationCollectionHistory.query.filter_by(user_id=current_user.id).order_by(RationCollectionHistory.collected_at.desc()).limit(10).all()
    verified_count = sum(1 for m in family_members if m.is_verified)
    total_ration = sum(a.quantity for a in allocations if a.status in ['approved', 'collected'])
    return render_template('dashboard.html',
                           family_members=family_members,
                           allocations=allocations,
                           collection_history=collection_history,
                           verified_count=verified_count,
                           total_ration=total_ration)

@app.route('/add_family_member', methods=['GET', 'POST'])
@login_required
def add_family_member():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        aadhar_number = request.form.get('aadhar_number', '').strip()

        if not aadhar_number.isdigit() or len(aadhar_number) != 12:
            flash('Aadhar number must be exactly 12 digits.', 'danger')
            return redirect(url_for('add_family_member'))

        if FamilyMember.query.filter_by(aadhar_number=aadhar_number).first():
            flash('This Aadhar number is already registered. No duplicate records allowed.', 'danger')
            return redirect(url_for('add_family_member'))

        member = FamilyMember(
            name=name,
            aadhar_number=aadhar_number,
            user_id=current_user.id
        )
        db.session.add(member)
        db.session.commit()
        flash('Family member added successfully! Awaiting admin verification.', 'success')
        return redirect(url_for('dashboard'))

    return render_template('add_family_member.html')

@app.route('/check_ration')
@login_required
def check_ration():
    allocations = RationAllocation.query.filter_by(user_id=current_user.id).order_by(RationAllocation.created_at.desc()).all()
    collection_history = RationCollectionHistory.query.filter_by(user_id=current_user.id).order_by(RationCollectionHistory.collected_at.desc()).all()
    return render_template('check_ration.html', allocations=allocations, collection_history=collection_history)

@app.route('/mark_collected/<int:allocation_id>', methods=['POST'])
@login_required
def mark_collected(allocation_id):
    allocation = RationAllocation.query.get_or_404(allocation_id)
    if allocation.user_id != current_user.id:
        flash('Unauthorized action.', 'danger')
        return redirect(url_for('dashboard'))
    if allocation.status != 'approved':
        flash('This allocation cannot be marked as collected.', 'warning')
        return redirect(url_for('check_ration'))
    if allocation.mark_as_collected(allocation.collection_center_id):
        flash('Ration marked as collected! Added to your history.', 'success')
    else:
        flash('Insufficient stock for this ration item. Please contact the ration center.', 'danger')
    return redirect(url_for('check_ration'))

@app.route('/ration_collection_centers')
@login_required
def ration_collection_centers():
    allocations = RationAllocation.query.filter_by(user_id=current_user.id, status='approved').all()
    centers = CollectionCenter.query.all()
    return render_template('ration_centers.html', centers=centers, allocations=allocations)

@app.route('/notifications')
@login_required
def notifications():
    notifs = Notification.query.filter_by(user_id=current_user.id).order_by(Notification.timestamp.desc()).all()
    # Mark all as read
    for n in notifs:
        n.is_read = True
    db.session.commit()
    return render_template('notifications.html', notifications=notifs)

@app.route('/update_profile', methods=['GET', 'POST'])
@login_required
def update_profile():
    if request.method == 'POST':
        current_user.email = request.form.get('email')
        current_user.phone_number = request.form.get('phone_number')
        current_user.address = request.form.get('address')
        if request.form.get('new_password'):
            current_user.password_hash = generate_password_hash(request.form.get('new_password'))
        db.session.commit()
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('dashboard'))
    return render_template('update_profile.html')

@app.route('/check_center_stock/<int:center_id>')
@login_required
def check_center_stock(center_id):
    center = CollectionCenter.query.get_or_404(center_id)
    stocks = RationStock.query.filter_by(center_id=center_id).all()
    return render_template('check_center_stock.html', center=center, stocks=stocks)

# ─── ADMIN ROUTES ───────────────────────────────────────────────────────────

@app.route('/admin_dashboard')
@login_required
def admin_dashboard():
    if not current_user.is_admin:
        return redirect(url_for('dashboard'))

    allocations = RationAllocation.query.order_by(RationAllocation.updated_at.desc()).all()
    unverified_members = FamilyMember.query.filter_by(is_verified=False).all()
    collection_centers = CollectionCenter.query.all()

    # Summary stats
    total_users = User.query.filter_by(is_admin=False).count()
    total_members = FamilyMember.query.count()
    verified_members = FamilyMember.query.filter_by(is_verified=True).count()
    total_allocated = db.session.query(func.sum(RationAllocation.quantity)).scalar() or 0
    items = RationItem.query.all()
    low_stock_items = [i for i in items if i.stock_quantity < 50]
    family_summaries = []
    users_with_allocations = User.query.filter_by(is_admin=False).order_by(User.username.asc()).all()
    for user in users_with_allocations:
        user_allocations = RationAllocation.query.filter_by(user_id=user.id).order_by(RationAllocation.item_id.asc()).all()
        verified = FamilyMember.query.filter_by(user_id=user.id, is_verified=True).all()
        if user_allocations or verified:
            family_summaries.append({
                'user': user,
                'allocations': user_allocations,
                'verified_members': verified,
                'total_quantity': sum(a.quantity for a in user_allocations if a.status in ['approved', 'collected']),
                'status': 'collected' if user_allocations and all(a.status == 'collected' for a in user_allocations) else 'approved'
            })

    return render_template('admin/dashboard.html',
                           allocations=allocations,
                           family_summaries=family_summaries,
                           unverified_members=unverified_members,
                           collection_centers=collection_centers,
                           total_users=total_users,
                           total_members=total_members,
                           verified_members=verified_members,
                           total_allocated=total_allocated,
                           low_stock_items=low_stock_items)

@app.route('/admin/verify_member/<int:member_id>', methods=['GET', 'POST'])
@login_required
def verify_member_enhanced(member_id):
    if not current_user.is_admin:
        return redirect(url_for('dashboard'))

    member = FamilyMember.query.get_or_404(member_id)

    if request.method == 'POST':
        action = request.form.get('action')
        category_id = request.form.get('category_id')
        center_id = request.form.get('center_id')

        if action == 'verify':
            member.is_verified = True
            member.category_id = category_id
            member.verification_date = datetime.utcnow()

            user = User.query.get(member.user_id)
            total_family_ration = sync_family_allocations(user.id, category_id, center_id)

            # Notify user
            notif = Notification(
                user_id=user.id,
                title='Member Verified',
                message=f'{member.name} has been verified. Your total family ration is now {total_family_ration} kg/month.',
                notification_type='verification'
            )
            db.session.add(notif)
            db.session.commit()
            flash(f'Member verified! Family ration updated to {total_family_ration} kg/month across ration items.', 'success')
        else:
            member.rejection_reason = request.form.get('rejection_reason')
            notif = Notification(
                user_id=member.user_id,
                title='Member Verification Rejected',
                message=f'Verification of {member.name} was rejected. Reason: {member.rejection_reason}',
                notification_type='verification'
            )
            db.session.add(notif)
            db.session.commit()
            flash('Member verification rejected.', 'warning')

        return redirect(url_for('admin_dashboard'))

    categories = RationCategory.query.all()
    centers = CollectionCenter.query.all()
    return render_template('admin/verify_member.html', member=member, categories=categories, centers=centers)

@app.route('/admin/assign_center/<int:allocation_id>', methods=['POST'])
@login_required
def assign_center(allocation_id):
    if not current_user.is_admin:
        return redirect(url_for('dashboard'))
    allocation = RationAllocation.query.get_or_404(allocation_id)
    center_id = request.form.get('center_id')
    allocation.collection_center_id = center_id
    RationAllocation.query.filter_by(user_id=allocation.user_id).filter(
        RationAllocation.status.in_(['pending', 'approved'])
    ).update({'collection_center_id': center_id}, synchronize_session=False)
    db.session.commit()
    flash('Collection center assigned to the family allocation successfully!', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/block_user/<int:user_id>', methods=['POST'])
@login_required
def block_user(user_id):
    if not current_user.is_admin:
        return redirect(url_for('dashboard'))
    user = User.query.get_or_404(user_id)
    user.is_active = not user.is_active
    db.session.commit()
    action = 'unblocked' if user.is_active else 'blocked'
    flash(f'User {action} successfully!', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/statistics')
@login_required
def admin_statistics():
    if not current_user.is_admin:
        return redirect(url_for('dashboard'))
    total_users = User.query.filter_by(is_admin=False).count()
    total_family_members = FamilyMember.query.count()
    total_verified_members = FamilyMember.query.filter_by(is_verified=True).count()
    total_ration_allocated = db.session.query(func.sum(RationAllocation.quantity)).scalar() or 0
    month_start = datetime.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    monthly_allocations = RationAllocation.query.filter(RationAllocation.created_at >= month_start).all()
    monthly_ration = sum(alloc.quantity for alloc in monthly_allocations)
    return render_template('admin/statistics.html',
                           total_users=total_users,
                           total_family_members=total_family_members,
                           total_verified_members=total_verified_members,
                           total_ration_allocated=total_ration_allocated,
                           monthly_ration=monthly_ration)

@app.route('/admin/reports')
@login_required
def admin_reports():
    if not current_user.is_admin:
        return redirect(url_for('dashboard'))

    category_stats = db.session.query(
        RationCategory.name.label('name'),
        func.count(func.distinct(FamilyMember.id)).label('member_count'),
        func.coalesce(func.sum(RationAllocation.quantity), 0).label('total_allocated'),
        RationCategory.price_per_kg.label('price_per_kg')
    ).outerjoin(FamilyMember, FamilyMember.category_id == RationCategory.id) \
     .outerjoin(RationItem, RationItem.category_id == RationCategory.id) \
     .outerjoin(RationAllocation, RationAllocation.item_id == RationItem.id) \
     .group_by(RationCategory.id).all()

    month_start = datetime.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    monthly_trends = db.session.query(
        RationCategory.name.label('name'),
        func.coalesce(func.sum(RationAllocation.quantity), 0).label('monthly_quantity'),
        func.coalesce(func.sum(RationAllocation.quantity * RationItem.price_per_unit), 0).label('monthly_value')
    ).join(RationItem, RationItem.category_id == RationCategory.id) \
     .join(RationAllocation, RationAllocation.item_id == RationItem.id) \
     .filter(RationAllocation.created_at >= month_start) \
     .group_by(RationCategory.id).all()

    # All-time collection stats
    total_collected = RationAllocation.query.filter_by(status='collected').count()
    total_pending = RationAllocation.query.filter_by(status='pending').count()
    total_approved = RationAllocation.query.filter_by(status='approved').count()
    total_users = User.query.filter_by(is_admin=False).count()
    total_verified_members = FamilyMember.query.filter_by(is_verified=True).count()
    stock_value = db.session.query(func.sum(RationItem.stock_quantity * RationItem.price_per_unit)).scalar() or 0

    return render_template('admin/reports.html',
                           category_stats=category_stats,
                           monthly_trends=monthly_trends,
                           total_collected=total_collected,
                           total_pending=total_pending,
                           total_approved=total_approved,
                           total_users=total_users,
                           total_verified_members=total_verified_members,
                           stock_value=stock_value)

@app.route('/admin/generate_report', methods=['POST'])
@login_required
def generate_report():
    if not current_user.is_admin:
        return redirect(url_for('dashboard'))
    flash('Report generated successfully!', 'success')
    return redirect(url_for('admin_reports'))

@app.route('/admin/items', methods=['GET', 'POST'])
@login_required
def manage_items():
    if not current_user.is_admin:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        category_id = request.form.get('category_id')
        stock_quantity = float(request.form.get('stock_quantity', 0))
        price_per_unit = float(request.form.get('price_per_unit', 0))
        unit = request.form.get('unit', 'kg')

        # Prevent duplicate items
        existing = RationItem.query.filter(func.lower(RationItem.name) == name.lower()).first()
        if existing:
            flash(f'Item "{name}" already exists. Use Stock Management to update quantity.', 'warning')
        else:
            item = RationItem(
                name=name,
                category_id=category_id,
                stock_quantity=stock_quantity,
                unit=unit,
                price_per_unit=price_per_unit,
                last_stock_update=datetime.utcnow()
            )
            db.session.add(item)
            db.session.commit()
            flash(f'Ration item "{name}" added successfully!', 'success')

    items = RationItem.query.order_by(RationItem.name.asc()).all()
    categories = RationCategory.query.all()
    return render_template('admin/items.html', items=items, categories=categories)

@app.route('/admin/delete_item/<int:item_id>', methods=['POST'])
@login_required
def delete_item(item_id):
    if not current_user.is_admin:
        return redirect(url_for('dashboard'))
    item = RationItem.query.get_or_404(item_id)
    db.session.delete(item)
    db.session.commit()
    flash('Item deleted successfully!', 'success')
    return redirect(url_for('manage_items'))

@app.route('/admin/update_item/<int:item_id>', methods=['POST'])
@login_required
def update_item(item_id):
    if not current_user.is_admin:
        return redirect(url_for('dashboard'))
    item = RationItem.query.get_or_404(item_id)
    item.price_per_unit = float(request.form.get('price_per_unit', item.price_per_unit))
    item.category_id = request.form.get('category_id', item.category_id)
    item.updated_at = datetime.utcnow()
    db.session.commit()
    flash(f'Item "{item.name}" updated successfully!', 'success')
    return redirect(url_for('manage_items'))

@app.route('/admin/stock_management', methods=['GET', 'POST'])
@login_required
def stock_management():
    if not current_user.is_admin:
        return redirect(url_for('dashboard'))
    items = RationItem.query.order_by(RationItem.name.asc()).all()
    transactions = StockTransaction.query.order_by(StockTransaction.created_at.desc()).limit(12).all()
    return render_template('admin/stock_management.html', items=items, transactions=transactions)

@app.route('/admin/add_stock', methods=['POST'])
@login_required
def add_stock():
    if not current_user.is_admin:
        return redirect(url_for('dashboard'))

    item_id = request.form.get('item_id')
    operation = request.form.get('operation')
    quantity = float(request.form.get('quantity', 0))
    reason = request.form.get('reason', '').strip()

    if not all([item_id, operation, quantity, reason]):
        flash('All fields are required.', 'danger')
        return redirect(url_for('stock_management'))

    item = RationItem.query.get_or_404(item_id)

    try:
        previous_quantity = item.stock_quantity
        if operation == 'add':
            item.stock_quantity += quantity
        elif operation == 'subtract':
            if item.stock_quantity < quantity:
                flash('Cannot remove more stock than available.', 'danger')
                return redirect(url_for('stock_management'))
            item.stock_quantity -= quantity
        elif operation == 'set':
            item.stock_quantity = quantity

        item.last_stock_update = datetime.utcnow()
        transaction = StockTransaction(
            item_id=item.id,
            operation=operation,
            quantity=quantity,
            previous_quantity=previous_quantity,
            new_quantity=item.stock_quantity,
            reason=reason
        )
        db.session.add(transaction)
        db.session.commit()
        flash(f'Stock updated! {item.name} now has {item.stock_quantity} {item.unit}.', 'success')
    except Exception as e:
        db.session.rollback()
        flash('Error updating stock. Please try again.', 'danger')

    return redirect(url_for('stock_management'))

@app.route('/admin/categories', methods=['GET', 'POST'])
@login_required
def manage_categories():
    if not current_user.is_admin:
        return redirect(url_for('dashboard'))

    category_id = request.args.get('edit')
    category = RationCategory.query.get(category_id) if category_id else None

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        monthly_limit = request.form.get('monthly_limit')
        price_per_kg = request.form.get('price_per_kg')
        description = request.form.get('description', '')

        if not name or not monthly_limit or not price_per_kg:
            flash('All fields are required.', 'danger')
            return redirect(url_for('manage_categories'))

        if category:
            category.name = name
            category.monthly_limit = float(monthly_limit)
            category.price_per_kg = float(price_per_kg)
            category.description = description
            flash('Category updated successfully!', 'success')
        else:
            new_category = RationCategory(
                name=name,
                monthly_limit=float(monthly_limit),
                price_per_kg=float(price_per_kg),
                description=description
            )
            db.session.add(new_category)
            flash('New category added successfully!', 'success')

        db.session.commit()
        return redirect(url_for('manage_categories'))

    categories = RationCategory.query.all()
    return render_template('admin/categories.html', categories=categories, category=category)

@app.route('/admin/delete_category/<int:category_id>', methods=['POST'])
@login_required
def delete_category(category_id):
    if not current_user.is_admin:
        return redirect(url_for('dashboard'))
    category = RationCategory.query.get_or_404(category_id)
    db.session.delete(category)
    db.session.commit()
    flash('Category deleted successfully!', 'success')
    return redirect(url_for('manage_categories'))

@app.route('/admin/collection_centers', methods=['GET', 'POST'])
@login_required
def manage_collection_centers():
    if not current_user.is_admin:
        return redirect(url_for('dashboard'))

    center_id = request.args.get('edit')
    center = CollectionCenter.query.get(center_id) if center_id else None

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        address = request.form.get('address', '').strip()
        contact_number = request.form.get('contact_number', '').strip()
        in_charge = request.form.get('in_charge', '').strip()
        working_hours = request.form.get('working_hours', '').strip()

        if not all([name, address, contact_number, in_charge, working_hours]):
            flash('All fields are required.', 'danger')
            return redirect(url_for('manage_collection_centers'))

        if center:
            center.name = name
            center.address = address
            center.contact_number = contact_number
            center.in_charge = in_charge
            center.working_hours = working_hours
            flash('Collection center updated successfully!', 'success')
        else:
            new_center = CollectionCenter(
                name=name, address=address, contact_number=contact_number,
                in_charge=in_charge, working_hours=working_hours
            )
            db.session.add(new_center)
            flash('Collection center added successfully!', 'success')

        db.session.commit()
        return redirect(url_for('manage_collection_centers'))

    centers = CollectionCenter.query.all()
    return render_template('admin/collection_centers.html', centers=centers, center=center)

@app.route('/admin/delete_center/<int:center_id>', methods=['POST'])
@login_required
def delete_center(center_id):
    if not current_user.is_admin:
        return redirect(url_for('dashboard'))
    center = CollectionCenter.query.get_or_404(center_id)
    db.session.delete(center)
    db.session.commit()
    flash('Collection center deleted successfully!', 'success')
    return redirect(url_for('manage_collection_centers'))

@app.route('/admin/search_user', methods=['GET', 'POST'])
@login_required
def search_user():
    if not current_user.is_admin:
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        search_term = request.form.get('search_term', '')
        users = User.query.filter(
            (User.username.like(f'%{search_term}%')) |
            (User.email.like(f'%{search_term}%'))
        ).filter_by(is_admin=False).all()
        return render_template('admin/search_results.html', users=users, search_term=search_term)
    return render_template('admin/search_user.html')

@app.route('/admin/user_details/<int:user_id>')
@login_required
def user_details(user_id):
    if not current_user.is_admin:
        return redirect(url_for('dashboard'))
    user = User.query.get_or_404(user_id)
    return render_template('admin/user_details.html', user=user)

@app.route('/admin/manage_ration')
@login_required
def manage_ration():
    if not current_user.is_admin:
        return redirect(url_for('dashboard'))
    return render_template('admin/manage_ration.html')

@app.route('/admin/update_ration_status/<int:allocation_id>', methods=['POST'])
@login_required
def update_ration_status(allocation_id):
    allocation = RationAllocation.query.get_or_404(allocation_id)
    action = request.form.get('action')
    if action == 'approve':
        allocation.approve()
        flash('Ration allocation approved!', 'success')
    elif action == 'reject':
        allocation.reject()
        flash('Ration allocation rejected!', 'warning')
    elif action == 'collected':
        if allocation.mark_as_collected(allocation.collection_center_id):
            flash('Ration marked as collected!', 'success')
        else:
            flash('Unable to mark collected. Check allocation status and stock.', 'danger')
    db.session.commit()
    return redirect(url_for('admin_dashboard'))

@app.route('/update_notification_settings', methods=['POST'])
@login_required
def update_notification_settings():
    current_user.email_notifications = request.form.get('email_notifications') == 'on'
    current_user.sms_notifications = request.form.get('sms_notifications') == 'on'
    current_user.language = request.form.get('language', 'en')
    db.session.commit()
    flash('Notification settings updated!', 'success')
    return redirect(url_for('notifications'))

@app.route('/update_settings', methods=['POST'])
@login_required
def update_settings():
    current_user.email_notifications = request.form.get('email_notifications') == 'on'
    current_user.sms_notifications = request.form.get('sms_notifications') == 'on'
    current_user.language = request.form.get('language', 'en')
    db.session.commit()
    flash('Settings updated!', 'success')
    return redirect(url_for('update_profile'))

@app.route('/schedule_collection', methods=['POST'])
@login_required
def schedule_collection():
    allocation_id = request.form.get('allocation_id')
    center_id = request.form.get('center_id')
    collection_date = datetime.strptime(request.form.get('collection_date'), '%Y-%m-%d')
    allocation = RationAllocation.query.get_or_404(allocation_id)
    if allocation.user_id != current_user.id:
        flash('Invalid allocation.', 'danger')
        return redirect(url_for('ration_collection_centers'))
    allocation.collection_center_id = center_id
    notification = Notification(
        user_id=current_user.id,
        title='Collection Scheduled',
        message=f'Your ration collection has been scheduled for {collection_date.strftime("%d %b %Y")}.',
        notification_type='collection'
    )
    db.session.add(notification)
    db.session.commit()
    flash('Collection scheduled successfully!', 'success')
    return redirect(url_for('check_center_stock', center_id=center_id))
