"""
RFQ Smart Merge System - STREAMLINED FOR MERGE FEATURE ONLY
Focus: RFQ Merging functionality (not creating job cards)
Your Role: Merge RFQs from Mechanic and Spare Parts departments
"""

from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
import re

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def parse_quantity(quantity: str):
    """
    Parse quantity string to handle integers and litres.
    Allows: '1', '2', '4L', '0.5L', '4.0L'
    Rejects: random text, negative/zero values
    Returns: (qty_num, unit) OR (None, None) if invalid
    """
    if not quantity:
        return None, None

    q = quantity.strip().upper().replace(" ", "")
    m = re.match(r"^(\d+(\.\d+)?)(L)?$", q)
    if not m:
        return None, None

    qty_num = float(m.group(1))
    unit = "L" if m.group(3) == "L" else None

    if qty_num <= 0:
        return None, None

    # If no unit, enforce whole number (parts count)
    if unit is None and not qty_num.is_integer():
        return None, None

    return qty_num, unit

def get_db():
    """Get database connection with Row factory"""
    conn = sqlite3.connect('rfq_system.db')
    conn.row_factory = sqlite3.Row
    return conn

app = Flask(__name__)
app.secret_key = 'your-secret-key-here-change-in-production'

# ============================================================================
# DATABASE INITIALIZATION
# ============================================================================

def init_db():
    """Initialize database with schema"""
    conn = sqlite3.connect('rfq_system.db')
    c = conn.cursor()
    
    # Job Cards table
    c.execute('''CREATE TABLE IF NOT EXISTS job_cards
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  job_card_number TEXT UNIQUE NOT NULL,
                  customer_name TEXT NOT NULL,
                  vehicle_model TEXT NOT NULL,
                  issue_description TEXT,
                  date_created TEXT NOT NULL,
                  status TEXT DEFAULT 'Pending',
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    
    # Mechanic RFQ - Labor Services table
    c.execute('''CREATE TABLE IF NOT EXISTS mechanic_labor
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  job_card_id INTEGER NOT NULL,
                  service_name TEXT NOT NULL,
                  quantity INTEGER DEFAULT 1,
                  price REAL NOT NULL,
                  FOREIGN KEY (job_card_id) REFERENCES job_cards(id))''')
    
    # Mechanic RFQ - Non-Stockable Parts table
    c.execute('''CREATE TABLE IF NOT EXISTS mechanic_nonstockable
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  job_card_id INTEGER NOT NULL,
                  part_name TEXT NOT NULL,
                  quantity INTEGER DEFAULT 1,
                  price REAL NOT NULL,
                  FOREIGN KEY (job_card_id) REFERENCES job_cards(id))''')
    
    # Spare Parts RFQ table
    c.execute('''CREATE TABLE IF NOT EXISTS spare_parts_rfq
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  job_card_id INTEGER NOT NULL,
                  part_name TEXT NOT NULL,
                  quantity TEXT NOT NULL,
                  unit_price REAL NOT NULL,
                  total_price REAL NOT NULL,
                  is_nonstockable BOOLEAN DEFAULT 0,
                  FOREIGN KEY (job_card_id) REFERENCES job_cards(id))''')
    
    # Merged RFQ table
    c.execute('''CREATE TABLE IF NOT EXISTS merged_rfq
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  job_card_id INTEGER NOT NULL,
                  item_type TEXT NOT NULL,
                  item_name TEXT NOT NULL,
                  quantity TEXT NOT NULL,
                  unit_price REAL NOT NULL,
                  total_price REAL NOT NULL,
                  is_nonstockable BOOLEAN DEFAULT 0,
                  merged_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                  FOREIGN KEY (job_card_id) REFERENCES job_cards(id))''')
    
    conn.commit()
    
    # Check if sample data needed
    sample_exists = c.execute("SELECT COUNT(*) FROM job_cards WHERE job_card_number = '#2025-0111'").fetchone()[0]
    
    if sample_exists == 0:
        print("Loading sample data from load_sample_data.py...")
        try:
            from load_sample_data import load_all_sample_data
            load_all_sample_data(conn)
        except ImportError:
            print("Warning: load_sample_data.py not found. Starting with empty database.")
    
    conn.close()

# ============================================================================
# ROUTES - YOUR MERGE FEATURE
# ============================================================================

@app.route('/')
def index():
    """
    Dashboard - Shows incoming RFQs from other departments
    Your role: Review and merge these RFQs
    Note: Job cards are created by other team members
    """
    conn = get_db()
    
    # Get all job cards (created by other departments)
    # Sort by job card ID number (chronological order) and then by date (oldest first)
    job_cards = conn.execute('''SELECT * FROM job_cards 
                                ORDER BY id ASC, date_created ASC''').fetchall()
    
    # Calculate statistics for dashboard
    pending_count = sum(1 for j in job_cards if j['status'] == 'Pending')
    ready_count = sum(1 for j in job_cards if j['status'] == 'Ready To Merge')
    finalized_count = sum(1 for j in job_cards if j['status'] == 'Finalized')
    
    conn.close()
    
    return render_template('index.html', 
                         job_cards=job_cards,
                         pending_count=pending_count,
                         ready_count=ready_count,
                         finalized_count=finalized_count)

# ============================================================================
# MERGE RFQ ROUTES - YOUR CORE FUNCTIONALITY
# ============================================================================

@app.route('/merge_rfq/<int:job_card_id>', methods=['GET', 'POST'])
def merge_rfq(job_card_id):
    """
    Compare and merge RFQs from Mechanic and Spare Parts departments
    This is YOUR main feature
    """
    conn = get_db()
    job_card = conn.execute('SELECT * FROM job_cards WHERE id = ?', (job_card_id,)).fetchone()
    
    if not job_card:
        flash('Job Card not found', 'danger')
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        action = request.form.get('action')
        
        if action == 'perform_merge':
            # Clear any existing merged data for this job card
            conn.execute('DELETE FROM merged_rfq WHERE job_card_id = ?', (job_card_id,))
            
            # Merge labor services from Mechanic Department
            labor_services = conn.execute('''SELECT * FROM mechanic_labor 
                                            WHERE job_card_id = ?''', (job_card_id,)).fetchall()
            for service in labor_services:
                total = service['quantity'] * service['price']
                conn.execute('''INSERT INTO merged_rfq 
                               (job_card_id, item_type, item_name, quantity, unit_price, total_price, is_nonstockable)
                               VALUES (?, ?, ?, ?, ?, ?, ?)''',
                            (job_card_id, 'Labor', service['service_name'], str(service['quantity']), 
                             service['price'], total, False))
            
            # Merge non-stockable parts from Mechanic Department
            mech_nonstockable = conn.execute('''SELECT * FROM mechanic_nonstockable 
                                               WHERE job_card_id = ?''', (job_card_id,)).fetchall()
            for part in mech_nonstockable:
                total = part['quantity'] * part['price']
                conn.execute('''INSERT INTO merged_rfq 
                               (job_card_id, item_type, item_name, quantity, unit_price, total_price, is_nonstockable)
                               VALUES (?, ?, ?, ?, ?, ?, ?)''',
                            (job_card_id, 'Part', part['part_name'], str(part['quantity']), 
                             part['price'], total, True))
            
            # Merge spare parts from Spare Parts Department
            spare_parts = conn.execute('''SELECT * FROM spare_parts_rfq 
                                         WHERE job_card_id = ?''', (job_card_id,)).fetchall()
            for part in spare_parts:
                conn.execute('''INSERT INTO merged_rfq 
                               (job_card_id, item_type, item_name, quantity, unit_price, total_price, is_nonstockable)
                               VALUES (?, ?, ?, ?, ?, ?, ?)''',
                            (job_card_id, 'Part', part['part_name'], part['quantity'], 
                             part['unit_price'], part['total_price'], part['is_nonstockable']))
            
            # Update job card status
            conn.execute('UPDATE job_cards SET status = ? WHERE id = ?', 
                        ('Ready To Merge', job_card_id))
            conn.commit()
            flash('RFQs merged successfully! You can now review and edit the merged RFQ.', 'success')
            return redirect(url_for('view_merged_rfq', job_card_id=job_card_id))
    
    # Fetch data for comparison view
    labor_services = conn.execute('''SELECT * FROM mechanic_labor 
                                     WHERE job_card_id = ?''', (job_card_id,)).fetchall()
    mech_nonstockable = conn.execute('''SELECT * FROM mechanic_nonstockable 
                                       WHERE job_card_id = ?''', (job_card_id,)).fetchall()
    spare_parts = conn.execute('''SELECT * FROM spare_parts_rfq 
                                  WHERE job_card_id = ?''', (job_card_id,)).fetchall()
    conn.close()
    
    return render_template('merge_rfq.html', 
                         job_card=job_card,
                         labor_services=labor_services,
                         mech_nonstockable=mech_nonstockable,
                         spare_parts=spare_parts)

@app.route('/view_merged_rfq/<int:job_card_id>', methods=['GET', 'POST'])
def view_merged_rfq(job_card_id):
    """
    View and edit merged RFQ
    Your responsibilities:
    - Review merged items
    - Edit quantities/prices if needed
    - Add/delete items
    - Finalize for quotation generation
    """
    conn = get_db()
    job_card = conn.execute('SELECT * FROM job_cards WHERE id = ?', (job_card_id,)).fetchone()
    
    if not job_card:
        flash('Job Card not found', 'danger')
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        action = request.form.get('action')
        
        if action == 'update_item':
            # Update existing item in merged RFQ
            item_id = request.form.get('item_id')
            quantity = request.form.get('quantity', '').strip()
            unit_price = request.form.get('unit_price', '').strip()
            
            # Validation
            errors = []
            if not quantity:
                errors.append('Quantity is required')
            
            qty_num, unit = parse_quantity(quantity)
            if qty_num is None:
                errors.append('Quantity must be a positive number or format like "4L"')
            
            try:
                unit_price_float = float(unit_price)
                if unit_price_float <= 0:
                    errors.append('Unit price must be a positive number')
            except (ValueError, TypeError):
                errors.append('Unit price must be a valid number')
            
            if errors:
                for error in errors:
                    flash(error, 'danger')
            else:
                # Calculate total price
                total_price = qty_num * unit_price_float
                
                conn.execute('''UPDATE merged_rfq 
                               SET quantity = ?, unit_price = ?, total_price = ?
                               WHERE id = ?''',
                            (quantity, unit_price_float, total_price, item_id))
                conn.commit()
                flash('Item updated successfully!', 'success')
        
        elif action == 'delete_item':
            # Delete item from merged RFQ
            item_id = request.form.get('item_id')
            conn.execute('DELETE FROM merged_rfq WHERE id = ?', (item_id,))
            conn.commit()
            flash('Item deleted successfully!', 'success')
        
        elif action == 'add_item':
            # Add new item to merged RFQ
            item_type = request.form.get('item_type', '').strip()
            item_name = request.form.get('item_name', '').strip()
            quantity = request.form.get('quantity', '').strip()
            unit_price = request.form.get('unit_price', '').strip()
            is_nonstockable = request.form.get('is_nonstockable') == 'on'
            
            # Validation
            errors = []
            if not item_type:
                errors.append('Item type is required')
            if not item_name:
                errors.append('Item name is required')
            if not quantity:
                errors.append('Quantity is required')
            
            qty_num, unit = parse_quantity(quantity)
            if qty_num is None:
                errors.append('Quantity must be a positive number or format like "4L"')
            
            try:
                unit_price_float = float(unit_price)
                if unit_price_float <= 0:
                    errors.append('Unit price must be a positive number')
            except (ValueError, TypeError):
                errors.append('Unit price must be a valid number')
            
            if errors:
                for error in errors:
                    flash(error, 'danger')
            else:
                # Calculate total price
                total_price = qty_num * unit_price_float
                
                conn.execute('''INSERT INTO merged_rfq 
                               (job_card_id, item_type, item_name, quantity, unit_price, total_price, is_nonstockable)
                               VALUES (?, ?, ?, ?, ?, ?, ?)''',
                            (job_card_id, item_type, item_name, quantity, unit_price_float, total_price, is_nonstockable))
                conn.commit()
                flash('Item added successfully!', 'success')
        
        elif action == 'finalize':
            # Finalize the merged RFQ
            conn.execute('UPDATE job_cards SET status = ? WHERE id = ?', 
                        ('Finalized', job_card_id))
            conn.commit()
            flash('Merged RFQ finalized and sent to admin for quotation generation!', 'success')
            return redirect(url_for('index'))
    
    # Fetch merged data
    merged_items = conn.execute('''SELECT * FROM merged_rfq 
                                   WHERE job_card_id = ?
                                   ORDER BY item_type, item_name''', (job_card_id,)).fetchall()
    
    # Calculate totals
    total_amount = sum(item['total_price'] for item in merged_items)
    
    conn.close()
    
    return render_template('view_merged_rfq.html', 
                         job_card=job_card,
                         merged_items=merged_items,
                         total_amount=total_amount)

# ============================================================================
# SUPPORTING ROUTES (View-only, created by other departments)
# ============================================================================

@app.route('/mechanic_rfq/<int:job_card_id>', methods=['GET'])
def mechanic_rfq(job_card_id):
    """
    VIEW ONLY - Mechanic RFQ (created by Mechanic Department)
    You can view but not edit - this is for comparison before merging
    """
    conn = get_db()
    job_card = conn.execute('SELECT * FROM job_cards WHERE id = ?', (job_card_id,)).fetchone()
    
    if not job_card:
        flash('Job Card not found', 'danger')
        return redirect(url_for('index'))
    
    # Fetch data (view only)
    labor_services = conn.execute('''SELECT * FROM mechanic_labor 
                                     WHERE job_card_id = ?''', (job_card_id,)).fetchall()
    nonstockable_parts = conn.execute('''SELECT * FROM mechanic_nonstockable 
                                         WHERE job_card_id = ?''', (job_card_id,)).fetchall()
    conn.close()
    
    return render_template('mechanic_rfq.html', 
                         job_card=job_card, 
                         labor_services=labor_services,
                         nonstockable_parts=nonstockable_parts,
                         view_only=True)  # Pass view_only flag

@app.route('/spare_parts_rfq/<int:job_card_id>', methods=['GET'])
def spare_parts_rfq(job_card_id):
    """
    VIEW ONLY - Spare Parts RFQ (created by Spare Parts Department)
    You can view but not edit - this is for comparison before merging
    """
    conn = get_db()
    job_card = conn.execute('SELECT * FROM job_cards WHERE id = ?', (job_card_id,)).fetchone()
    
    if not job_card:
        flash('Job Card not found', 'danger')
        return redirect(url_for('index'))
    
    # Fetch data (view only)
    spare_parts = conn.execute('''SELECT * FROM spare_parts_rfq 
                                  WHERE job_card_id = ?''', (job_card_id,)).fetchall()
    conn.close()
    
    return render_template('spare_parts_rfq.html', 
                         job_card=job_card,
                         spare_parts=spare_parts,
                         view_only=True)  # Pass view_only flag

@app.route('/search')
def search():
    """Search job cards by number, customer, or vehicle"""
    query = request.args.get('query', '').strip()
    
    if not query:
        return redirect(url_for('index'))
    
    conn = get_db()
    job_cards = conn.execute('''SELECT * FROM job_cards 
                                WHERE job_card_number LIKE ? 
                                OR customer_name LIKE ? 
                                OR vehicle_model LIKE ?
                                ORDER BY id ASC, date_created ASC''',
                            (f'%{query}%', f'%{query}%', f'%{query}%')).fetchall()
    conn.close()
    
    return render_template('search_results.html', job_cards=job_cards, query=query)

# ============================================================================
# MAIN
# ============================================================================

if __name__ == '__main__':
    init_db()
    app.run(debug=True)
