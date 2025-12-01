from flask import Flask, render_template, request, redirect, url_for
import mysql.connector

app = Flask(__name__)

# Database Configuration
db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': 'admin123', 
    'database': 'bug_tracker_db'
}

# Function to get database connection
def get_db_connection():
    return mysql.connector.connect(**db_config)

# 1. HOME PAGE - View all bugs
@app.route('/')
def index():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True) # dictionary=True lets us access data by column name
    cursor.execute("SELECT * FROM bugs ORDER BY reported_at DESC")
    bugs = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('index.html', bugs=bugs)

# 2. REPORT BUG - Form to add a new bug
@app.route('/report', methods=['GET', 'POST'])
def report_bug():
    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        priority = request.form['priority']
        
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO bugs (title, description, priority) VALUES (%s, %s, %s)", 
                       (title, description, priority))
        conn.commit()
        cursor.close()
        conn.close()
        return redirect(url_for('index'))
    
    return render_template('report.html')

# 3. UPDATE STATUS - Change bug status (e.g., Open -> Resolved)
@app.route('/update/<int:id>', methods=['POST'])
def update_status(id):
    new_status = request.form['status']
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE bugs SET status = %s WHERE id = %s", (new_status, id))
    conn.commit()
    cursor.close()
    conn.close()
    return redirect(url_for('index'))

# 4. DELETE BUG - Remove a bug
@app.route('/delete/<int:id>')
def delete_bug(id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM bugs WHERE id = %s", (id,))
    conn.commit()
    cursor.close()
    conn.close()
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)