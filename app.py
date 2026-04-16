from flask import Flask, render_template, request, redirect
import mysql.connector

app = Flask(__name__)

# Database connection helper
def get_db():
    return mysql.connector.connect(
        host="127.0.0.1",
        user="root",
        password="12345",   # Password from previous app.py
        database="campus",
        auth_plugin='mysql_native_password'
    )

@app.route('/')
def index():
    """
    Main route to display forms, dashboard analytics, and the bookings table.
    """
    conn = get_db()
    # Using dictionary=True allows us to access columns by name (e.g., row['name']) in Jinja templates
    c = conn.cursor(dictionary=True)

    # 1. READ users
    c.execute("SELECT * FROM users")
    users = c.fetchall()

    # 2. READ resources
    c.execute("SELECT * FROM resources")
    resources = c.fetchall()

    # 3. READ bookings with JOIN to get names instead of IDs
    c.execute("""
        SELECT bookings.id, users.name AS user_name, resources.name AS resource_name, bookings.date 
        FROM bookings
        JOIN users ON bookings.user_id = users.id
        JOIN resources ON bookings.resource_id = resources.id
        ORDER BY bookings.date ASC
    """)
    bookings = c.fetchall()

    # 4. ANALYTICS: Total number of bookings
    c.execute("SELECT COUNT(*) AS total FROM bookings")
    total_bookings_row = c.fetchone()
    total_bookings = total_bookings_row['total'] if total_bookings_row else 0

    # 5. ANALYTICS: Highlight most used resource
    c.execute("""
        SELECT resources.name, COUNT(*) AS count
        FROM bookings
        JOIN resources ON bookings.resource_id = resources.id
        GROUP BY resources.id
        ORDER BY count DESC
        LIMIT 1
    """)
    most_used = c.fetchone()
    most_used_resource = most_used['name'] if most_used else "No bookings yet"

    conn.close()

    return render_template(
        "index.html",
        users=users,
        resources=resources,
        bookings=bookings,
        total_bookings=total_bookings,
        most_used_resource=most_used_resource
    )

@app.route('/add_user', methods=['POST'])
def add_user():
    """ CREATE: Add a new user to the database """
    name = request.form['name']
    
    # Parameterized query to avoid SQL Injection
    if name:
        conn = get_db()
        c = conn.cursor()
        c.execute("INSERT INTO users(name) VALUES(%s)", (name,))
        conn.commit()
        conn.close()

    return redirect('/')

@app.route('/add_resource', methods=['POST'])
def add_resource():
    """ CREATE: Add a new resource to the database """
    name = request.form['name']
    
    if name:
        conn = get_db()
        c = conn.cursor()
        c.execute("INSERT INTO resources(name) VALUES(%s)", (name,))
        conn.commit()
        conn.close()

    return redirect('/')

@app.route('/book', methods=['POST'])
def book():
    """ CREATE: Add a new booking associating a user and a resource with a date """
    user_id = request.form['user_id']
    resource_id = request.form['resource_id']
    date = request.form['date']
    
    if user_id and resource_id and date:
        conn = get_db()
        c = conn.cursor()
        # Parameterized query to preserve referential integrity
        c.execute(
            "INSERT INTO bookings(user_id, resource_id, date) VALUES(%s, %s, %s)",
            (user_id, resource_id, date)
        )
        conn.commit()
        conn.close()

    return redirect('/')

@app.route('/update_booking/<int:id>', methods=['POST'])
def update_booking(id):
    """ UPDATE: Modify the date of an existing booking """
    new_date = request.form['new_date']
    
    if new_date:
        conn = get_db()
        c = conn.cursor()
        c.execute("UPDATE bookings SET date = %s WHERE id = %s", (new_date, id))
        conn.commit()
        conn.close()
        
    return redirect('/')

@app.route('/delete_booking/<int:id>', methods=['POST'])
def delete_booking(id):
    """ DELETE: Remove an existing booking """
    conn = get_db()
    c = conn.cursor()
    c.execute("DELETE FROM bookings WHERE id = %s", (id,))
    conn.commit()
    conn.close()
    
    return redirect('/')

if __name__ == '__main__':
    app.run(debug=True)