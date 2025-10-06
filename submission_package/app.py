from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
from datetime import datetime
import uuid
import os
from models import init_db, get_db_connection

app = Flask(__name__)
# Read secret key from environment for safety. Set FLASK_SECRET locally when running.
app.secret_key = os.environ.get('FLASK_SECRET', 'please_set_a_secure_key')

# Initialize database
init_db()

# Home page
@app.route('/')
def index():
    return render_template('base.html')

# Product management
@app.route('/products', methods=['GET', 'POST'])
def products():
    conn = get_db_connection()
    
    if request.method == 'POST':
        product_id = request.form['product_id']
        name = request.form['name']
        
        try:
            conn.execute('INSERT INTO Product (product_id, name) VALUES (?, ?)',
                        (product_id, name))
            conn.commit()
            flash('Product added successfully!', 'success')
        except sqlite3.IntegrityError:
            flash('Product ID already exists!', 'error')
        
        return redirect(url_for('products'))
    
    products = conn.execute('SELECT * FROM Product ORDER BY product_id').fetchall()
    conn.close()
    return render_template('products.html', products=products)

@app.route('/products/delete/<product_id>')
def delete_product(product_id):
    conn = get_db_connection()
    conn.execute('DELETE FROM Product WHERE product_id = ?', (product_id,))
    conn.commit()
    conn.close()
    flash('Product deleted successfully!', 'success')
    return redirect(url_for('products'))

# Location management
@app.route('/locations', methods=['GET', 'POST'])
def locations():
    conn = get_db_connection()
    
    if request.method == 'POST':
        location_id = request.form['location_id']
        name = request.form['name']
        
        try:
            conn.execute('INSERT INTO Location (location_id, name) VALUES (?, ?)',
                        (location_id, name))
            conn.commit()
            flash('Location added successfully!', 'success')
        except sqlite3.IntegrityError:
            flash('Location ID already exists!', 'error')
        
        return redirect(url_for('locations'))
    
    locations = conn.execute('SELECT * FROM Location ORDER BY location_id').fetchall()
    conn.close()
    return render_template('locations.html', locations=locations)

@app.route('/locations/delete/<location_id>')
def delete_location(location_id):
    conn = get_db_connection()
    conn.execute('DELETE FROM Location WHERE location_id = ?', (location_id,))
    conn.commit()
    conn.close()
    flash('Location deleted successfully!', 'success')
    return redirect(url_for('locations'))

# Product Movement management
@app.route('/movements', methods=['GET', 'POST'])
def movements():
    conn = get_db_connection()
    
    if request.method == 'POST':
        movement_id = str(uuid.uuid4())[:8]
        timestamp = datetime.now().isoformat()
        from_location = request.form['from_location'] or None
        to_location = request.form['to_location'] or None
        product_id = request.form['product_id']
        qty = int(request.form['qty'])
        
        # Validate that both from and to locations are not the same
        if from_location and to_location and from_location == to_location:
            flash('From and To locations cannot be the same!', 'error')
            return redirect(url_for('movements'))
        
        # Validate that at least one location is provided
        if not from_location and not to_location:
            flash('Either From Location or To Location must be provided!', 'error')
            return redirect(url_for('movements'))
        
        try:
            conn.execute('''
                INSERT INTO ProductMovement 
                (movement_id, timestamp, from_location, to_location, product_id, qty) 
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (movement_id, timestamp, from_location, to_location, product_id, qty))
            conn.commit()
            flash('Movement recorded successfully!', 'success')
        except Exception as e:
            flash(f'Error recording movement: {str(e)}', 'error')
        
        return redirect(url_for('movements'))
    
    movements = conn.execute('''
        SELECT m.*, p.name as product_name, 
               fl.name as from_location_name, 
               tl.name as to_location_name
        FROM ProductMovement m
        LEFT JOIN Product p ON m.product_id = p.product_id
        LEFT JOIN Location fl ON m.from_location = fl.location_id
        LEFT JOIN Location tl ON m.to_location = tl.location_id
        ORDER BY m.timestamp DESC
    ''').fetchall()
    
    products = conn.execute('SELECT * FROM Product ORDER BY name').fetchall()
    locations = conn.execute('SELECT * FROM Location ORDER BY name').fetchall()
    conn.close()
    
    return render_template('movements.html', movements=movements, 
                         products=products, locations=locations)

@app.route('/movements/delete/<movement_id>')
def delete_movement(movement_id):
    conn = get_db_connection()
    conn.execute('DELETE FROM ProductMovement WHERE movement_id = ?', (movement_id,))
    conn.commit()
    conn.close()
    flash('Movement deleted successfully!', 'success')
    return redirect(url_for('movements'))

# Balance report
@app.route('/balance')
def balance():
    conn = get_db_connection()
    
    # Calculate balance using SQL query
    balance_data = conn.execute('''
        WITH movements AS (
            SELECT 
                product_id,
                to_location as location,
                qty as positive
            FROM ProductMovement
            WHERE to_location IS NOT NULL
            
            UNION ALL
            
            SELECT 
                product_id,
                from_location as location,
                -qty as positive
            FROM ProductMovement
            WHERE from_location IS NOT NULL
        )
        SELECT 
            p.product_id,
            p.name as product_name,
            l.location_id,
            l.name as location_name,
            COALESCE(SUM(m.positive), 0) as balance
        FROM Product p
        CROSS JOIN Location l
        LEFT JOIN movements m ON p.product_id = m.product_id AND l.location_id = m.location
        GROUP BY p.product_id, l.location_id
        HAVING balance > 0
        ORDER BY p.name, l.name
    ''').fetchall()
    
    conn.close()
    return render_template('balance.html', balance_data=balance_data)

if __name__ == '__main__':
    app.run(debug=True)
