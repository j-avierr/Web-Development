"""
Sample Data Loader - Populate RFQ Database with Wireframe Data
Run this script to add 3 complete job cards with RFQs from your wireframe designs
"""

import sqlite3
from datetime import datetime

def populate_sample_data():
    """Populate database with sample RFQs from wireframe screenshots"""
    
    conn = sqlite3.connect('rfq_system.db')
    c = conn.cursor()
    
    # Clear existing data (optional - remove if you want to keep existing data)
    print("Clearing existing data...")
    c.execute('DELETE FROM merged_rfq')
    c.execute('DELETE FROM spare_parts_rfq')
    c.execute('DELETE FROM mechanic_nonstockable')
    c.execute('DELETE FROM mechanic_labor')
    c.execute('DELETE FROM job_cards')
    
    print("Adding sample job cards...")
    
    # =====================================================
    # JOB CARD 1: #2025-0111 - Marcus Tan (Ready To Merge)
    # =====================================================
    c.execute('''INSERT INTO job_cards 
                 (job_card_number, customer_name, vehicle_model, issue_description, date_created, status)
                 VALUES (?, ?, ?, ?, ?, ?)''',
              ('#2025-0111', 'Marcus Tan', 'Honda CBR150R', 
               'Oil Change + Brake Replacement', '15 Dec 2025', 'Pending'))
    job_card_1_id = c.lastrowid
    
    # Mechanic RFQ - Labor Services
    labor_services_1 = [
        ('Engine Oil Change', 1, 50.00),
        ('Brake Pads Inspection', 1, 30.00),
        ('Brake Pads Replacement', 1, 80.00)
    ]
    
    for service_name, qty, price in labor_services_1:
        c.execute('''INSERT INTO mechanic_labor 
                     (job_card_id, service_name, quantity, price)
                     VALUES (?, ?, ?, ?)''',
                  (job_card_1_id, service_name, qty, price))
    
    # Mechanic RFQ - Non-Stockable Parts
    c.execute('''INSERT INTO mechanic_nonstockable 
                 (job_card_id, part_name, quantity, price)
                 VALUES (?, ?, ?, ?)''',
              (job_card_1_id, 'Red Rear Brake Pad', 1, 85.00))
    
    # Spare Parts RFQ
    spare_parts_1 = [
        ('Engine Oil (4L)', '4L', 65.00, 65.00, False),
        ('Front Brake Pads', '1', 75.00, 75.00, False),
        ('Rear Brake Pads (Non Stockable)', '1', 85.00, 85.00, True)
    ]
    
    for part_name, qty, unit_price, total_price, is_nonstockable in spare_parts_1:
        c.execute('''INSERT INTO spare_parts_rfq 
                     (job_card_id, part_name, quantity, unit_price, total_price, is_nonstockable)
                     VALUES (?, ?, ?, ?, ?, ?)''',
                  (job_card_1_id, part_name, qty, unit_price, total_price, is_nonstockable))
    
    print(f"✅ Added Job Card #2025-0111 (Marcus Tan - Honda CBR150R)")
    
    # =====================================================
    # JOB CARD 2: #2025-0211 - Adrian Lim (Pending)
    # =====================================================
    c.execute('''INSERT INTO job_cards 
                 (job_card_number, customer_name, vehicle_model, issue_description, date_created, status)
                 VALUES (?, ?, ?, ?, ?, ?)''',
              ('#2025-0211', 'Adrian Lim', 'BMW S1000RR', 
               'Chain Replacement + Oil Change', '15 Dec 2025', 'Pending'))
    job_card_2_id = c.lastrowid
    
    # Mechanic RFQ - Labor Services
    labor_services_2 = [
        ('Chain Inspection', 1, 40.00),
        ('Chain Replacement Service', 1, 120.00),
        ('Engine Oil Change', 1, 50.00)
    ]
    
    for service_name, qty, price in labor_services_2:
        c.execute('''INSERT INTO mechanic_labor 
                     (job_card_id, service_name, quantity, price)
                     VALUES (?, ?, ?, ?)''',
                  (job_card_2_id, service_name, qty, price))
    
    # Spare Parts RFQ
    spare_parts_2 = [
        ('Chain Kit', '1', 200.00, 200.00, False),
        ('Engine Oil (4L)', '4L', 65.00, 65.00, False),
        ('Oil Filter', '1', 25.00, 25.00, False)
    ]
    
    for part_name, qty, unit_price, total_price, is_nonstockable in spare_parts_2:
        c.execute('''INSERT INTO spare_parts_rfq 
                     (job_card_id, part_name, quantity, unit_price, total_price, is_nonstockable)
                     VALUES (?, ?, ?, ?, ?, ?)''',
                  (job_card_2_id, part_name, qty, unit_price, total_price, is_nonstockable))
    
    print(f"✅ Added Job Card #2025-0211 (Adrian Lim - BMW S1000RR)")
    
    # =====================================================
    # JOB CARD 3: #2025-3011 - Sarah Ong (Pending)
    # =====================================================
    c.execute('''INSERT INTO job_cards 
                 (job_card_number, customer_name, vehicle_model, issue_description, date_created, status)
                 VALUES (?, ?, ?, ?, ?, ?)''',
              ('#2025-3011', 'Sarah Ong', 'Suzuki GSX-R150', 
               'Tire Replacement + Suspension Check', '17 Dec 2025', 'Pending'))
    job_card_3_id = c.lastrowid
    
    # Mechanic RFQ - Labor Services
    labor_services_3 = [
        ('Front Tire Replacement', 1, 40.00),
        ('Rear Tire Replacement', 1, 40.00),
        ('Suspension Check', 1, 60.00),
        ('Wheel Balancing', 1, 30.00)
    ]
    
    for service_name, qty, price in labor_services_3:
        c.execute('''INSERT INTO mechanic_labor 
                     (job_card_id, service_name, quantity, price)
                     VALUES (?, ?, ?, ?)''',
                  (job_card_3_id, service_name, qty, price))
    
    # Spare Parts RFQ
    spare_parts_3 = [
        ('Front Tire (110/70-17)', '1', 150.00, 150.00, False),
        ('Rear Tire (140/70-17)', '1', 160.00, 160.00, False),
        ('Tire Valve', '2', 5.00, 10.00, False),
        ('Wheel Weights', '1', 15.00, 15.00, False)
    ]
    
    for part_name, qty, unit_price, total_price, is_nonstockable in spare_parts_3:
        c.execute('''INSERT INTO spare_parts_rfq 
                     (job_card_id, part_name, quantity, unit_price, total_price, is_nonstockable)
                     VALUES (?, ?, ?, ?, ?, ?)''',
                  (job_card_3_id, part_name, qty, unit_price, total_price, is_nonstockable))
    
    print(f"✅ Added Job Card #2025-3011 (Sarah Ong - Suzuki GSX-R150)")
    
    # Commit all changes
    conn.commit()
    conn.close()
    
    print("\n" + "="*60)
    print("✅ SUCCESS! Sample data loaded successfully!")
    print("="*60)
    print("\nYou now have 3 job cards ready for merging:")
    print("1. #2025-0111 - Marcus Tan (Honda CBR150R)")
    print("   - 3 Labor Services + 1 Non-Stockable + 3 Spare Parts")
    print("   - Total: $385.00")
    print("\n2. #2025-0211 - Adrian Lim (BMW S1000RR)")
    print("   - 3 Labor Services + 3 Spare Parts")
    print("   - Total: $500.00")
    print("\n3. #2025-3011 - Sarah Ong (Suzuki GSX-R150)")
    print("   - 4 Labor Services + 4 Spare Parts")
    print("   - Total: $505.00")
    print("\n" + "="*60)
    print("Now run: python app.py")
    print("Then open: http://127.0.0.1:5000")
    print("="*60)

if __name__ == '__main__':
    try:
        populate_sample_data()
    except Exception as e:
        print(f"❌ Error: {e}")
        print("\nMake sure rfq_system.db exists. Run app.py first to create it.")
