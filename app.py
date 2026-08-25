from flask import Flask, render_template_string, request
import boto3

app = Flask(__name__)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Lab 5 - DynamoDB All Operations</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 30px; background-color: #f4f4f9; }
        .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; max-width: 1000px; margin: auto; }
        .card { background: white; padding: 20px; border-radius: 8px; box-shadow: 0 0 10px rgba(0,0,0,0.1); }
        h3 { margin-top: 0; color: #333; border-bottom: 2px solid #ddd; padding-bottom: 5px; }
        label { display: block; margin-top: 8px; font-weight: bold; font-size: 14px; }
        input[type="text"], input[type="number"] { width: 100%; padding: 6px; margin-top: 4px; box-sizing: border-box; }
        button { width: 100%; padding: 8px; margin-top: 12px; border: none; border-radius: 4px; font-weight: bold; cursor: pointer; color: white; }
        .btn-create { background-color: #28a745; }
        .btn-read { background-color: #007bff; }
        .btn-update { background-color: #ffc107; color: black; }
        .btn-delete { background-color: #dc3545; }
        .msg { margin-top: 10px; padding: 8px; background-color: #d4edda; color: #155724; border-radius: 4px; font-size: 14px; }
        .result-box { margin-top: 10px; padding: 10px; background: #e9ecef; border-radius: 4px; font-family: monospace; }
        table { width: 100%; border-collapse: collapse; margin-top: 8px; font-size: 13px; }
        th, td { border: 1px solid #ccc; padding: 6px; text-align: left; }
        th { background: #dfdfdf; }
    </style>
</head>
<body>
    <h2 style="text-align: center;">DynamoDB Student Management Portal</h2>
    <div class="grid">
        
        <!-- CREATE -->
        <div class="card">
            <h3>1. Create Student (CREATE)</h3>
            <form method="POST">
                <input type="hidden" name="action" value="create">
                <label>Student ID (S):</label>
                <input type="text" name="studentId" value="S001" required>
                <label>Name (S):</label>
                <input type="text" name="name" value="Alice" required>
                <label>Age (N):</label>
                <input type="number" name="age" value="21" required>
                <label>Active (BOOL):</label>
                <input type="checkbox" name="active" checked> True
                <label>Courses (L):</label>
                <input type="text" name="courses" value="Cloud, Networking" required>
                <label>City (M):</label>
                <input type="text" name="city" value="Mumbai" required>
                <button type="submit" class="btn-create">Create/Add Student</button>
            </form>
            {% if create_msg %}<div class="msg">{{ create_msg }}</div>{% endif %}
        </div>

        <!-- READ -->
        <div class="card">
            <h3>2. Search Student (READ)</h3>
            <form method="POST">
                <input type="hidden" name="action" value="read">
                <label>Student ID:</label>
                <input type="text" name="studentId" value="S001" required>
                <button type="submit" class="btn-read">View/Search Students</button>
            </form>
            {% if read_data %}
                <div class="result-box">
                    <table>
                        <tr><th>Attr</th><th>Value</th></tr>
                        <tr><td>studentId</td><td>{{ read_data.studentId }}</td></tr>
                        <tr><td>name</td><td>{{ read_data.name }}</td></tr>
                        <tr><td>age</td><td>{{ read_data.age }}</td></tr>
                        <tr><td>active</td><td>{{ read_data.active }}</td></tr>
                        <tr><td>courses</td><td>{{ read_data.courses }}</td></tr>
                        <tr><td>address</td><td>{{ read_data.address }}</td></tr>
                    </table>
                </div>
            {% elif read_err %}<div class="msg" style="background-color:#f8d7da; color:#721c24;">{{ read_err }}</div>{% endif %}
        </div>

        <!-- UPDATE -->
        <div class="card">
            <h3>3. Update Age (UPDATE)</h3>
            <form method="POST">
                <input type="hidden" name="action" value="update">
                <label>Student ID:</label>
                <input type="text" name="studentId" value="S001" required>
                <label>New Age:</label>
                <input type="number" name="age" value="22" required>
                <button type="submit" class="btn-update">Update</button>
            </form>
            {% if update_msg %}<div class="msg">{{ update_msg }}</div>{% endif %}
        </div>

        <!-- DELETE -->
        <div class="card">
            <h3>4. Delete Student (DELETE)</h3>
            <form method="POST">
                <input type="hidden" name="action" value="delete">
                <label>Student ID to Delete:</label>
                <input type="text" name="studentId" value="S001" required>
                <button type="submit" class="btn-delete">Delete</button>
            </form>
            {% if delete_msg %}<div class="msg" style="background-color:#f8d7da; color:#721c24;">{{ delete_msg }}</div>{% endif %}
        </div>

    </div>
</body>
</html>
"""

@app.route('/', methods=['GET', 'POST'])
def index():
    create_msg = read_data = read_err = update_msg = delete_msg = None

    if request.method == 'POST':
        action = request.form.get('action')
        dynamodb = boto3.resource('dynamodb', region_name='ap-south-1')
        table = dynamodb.Table('Lab5Students')

        if action == 'create':
            sid = request.form['studentId']
            name = request.form['name']
            age = int(request.form['age'])
            active = 'active' in request.form
            courses = [c.strip() for c in request.form['courses'].split(',')]
            city = request.form['city']
            table.put_item(Item={
                'studentId': sid, 'name': name, 'age': age,
                'active': active, 'courses': courses, 'address': {'city': city}
            })
            create_msg = f"Created Student '{name}' ({sid})"

        elif action == 'read':
            sid = request.form['studentId']
            res = table.get_item(Key={'studentId': sid})
            if 'Item' in res: read_data = res['Item']
            else: read_err = f"ID '{sid}' not found"

        elif action == 'update':
            sid = request.form['studentId']
            age = int(request.form['age'])
            table.update_item(
                Key={'studentId': sid},
                UpdateExpression="SET age = :v",
                ExpressionAttributeValues={':v': age}
            )
            update_msg = f"Updated Age to {age} for '{sid}'"

        elif action == 'delete':
            sid = request.form['studentId']
            table.delete_item(Key={'studentId': sid})
            delete_msg = f"Deleted Item '{sid}' from DynamoDB"

    return render_template_string(HTML_TEMPLATE, 
        create_msg=create_msg, read_data=read_data, read_err=read_err,
        update_msg=update_msg, delete_msg=delete_msg)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=80)