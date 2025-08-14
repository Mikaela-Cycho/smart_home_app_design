from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
import json

app = Flask(__name__)
app.secret_key = 'some_secret_key'  # for session and flash (session is for record user name)

#defualt info for new user when login
default_rooms = {
    "LivingRoom": {
        "Light": {
            "serial_number": "001",
            "switch": "off",
            "color": "white"
        }
    }
}
default_scene = {
    "default": {
        "switch":"off",
        "furniture": {
            "Light": {
                "serial_number": "001",
                "switch": "off",
                "color": "white"
            }
        }
    }
}
default_auto = {
    "auto1": {
        "switch": "off",
        "precondition": "None",
        "furniture": {
            "Light": {
                "serial_number": "001",
                "switch": "off",
                "color": "white"
            }
        }
    }
}

@app.route('/')#basic login page
def home():
    return render_template('login.html')

@app.route('/login', methods=['POST'])#login when type in username and password
def login():
    username = request.form['username']#record user name
    password = request.form['password']#record user password

    with open("data.json", "r") as file:#try to open json file
        users = json.load(file)
        if username in users['users']:#previous user
            if users['users'][username]['password'] == password:#previous user with right password
                session['username'] = username
                rooms = users['users'][username]['rooms']
                return render_template('home.html', rooms=rooms)
            else:#previous user with wrong password
                flash('wrong password')
                return redirect(url_for('home'))#back to log in page (log in again)
        else:
            # new user with no user name record ->create a new user in json file
            users['users'][username] = {
                "password": password,
                "rooms": default_rooms,
                "scene": default_scene,
                "auto": default_auto
            }

            with open("data.json", "w") as file:
                json.dump(users, file)
            flash('new user has been added')
            session['username'] = username
            return render_template('home.html', rooms=default_rooms)

@app.route('/add_room', methods=['POST'])#add a new room by type in user name, new room will be allocate with defualt value
def add_room():
    if 'username' not in session:
        return jsonify(success=False, message="no record user")

    data = request.get_json()
    room_name = data['room_name']

    default_furniture = {#defualt furniture in the new defualt room
        "Light": {
            "serial_number": "001",
            "switch": "off",
            "color": "white"
        }
    }
    #save new room info in to json file
    with open("data.json", "r") as file:
        users = json.load(file)

    username = session['username']
    users['users'][username]['rooms'][room_name] = default_furniture

    with open("data.json", "w") as file:
        json.dump(users, file)

    return jsonify(success=True)

@app.route('/toggle_furniture', methods=['POST'])#change wsitch statuses and button color by click the button
def toggle_furniture():
    data = request.get_json()
    room_name = data['room_name']
    furniture_name = data['furniture_name']
    
    username = session.get('username')
    if not username:
        return jsonify(success=False, message="User not logged in")


    with open("data.json", "r") as file:
        users = json.load(file)
        user_data = users['users'][username]

        # change switch statuses
        if user_data['rooms'][room_name][furniture_name]['switch'] == 'off':
            user_data['rooms'][room_name][furniture_name]['switch'] = 'on'
            new_status = 'on'
        else:
            user_data['rooms'][room_name][furniture_name]['switch'] = 'off'
            new_status = 'off'

        # change json file
        with open("data.json", "w") as file:
            json.dump(users, file)

    return jsonify(success=True, switch_status=new_status)

    from flask import Flask, render_template


@app.route('/scene')#generate scene page by read data in json file
def scene():

    with open('data.json', 'r') as file:
        data = json.load(file)

    username = session['username']


    if username not in data["users"]:
        return "User not found", 404

    allScenes = data["users"][username]["scene"]

    return render_template('Scene.html', allScenes=allScenes)

@app.route('/home')#generate home page by read data in json file
def dataHome():

    with open('data.json', 'r') as file:
        data = json.load(file)

    username = session['username']


    user_data = data["users"][username]
    rooms = user_data['rooms']

    return render_template('Home.html', rooms=rooms)

@app.route('/add_scene', methods=['POST'])#a window for add a new scene and change the record in json file
def add_scene():
    if 'username' not in session:
        return jsonify(success=False, message="no record user")
    data = request.get_json()
    scene_name = data['scene_name']
    default_scene_settings = {#all new scene will be allocated by a defualt statuses
        "switch" : "off",
       "furniture": {
            "d1": {
                "serial_number": "001",
                "switch": "defult",
                "color": "defult"
            }
        }
    }
    with open("data.json", "r") as file:
        users = json.load(file)

    username = session['username']
    if scene_name in users['users'][username]['scene']:#same name check
        return jsonify(success=False, message="exist scene")

    users['users'][username]['scene'][scene_name] = default_scene_settings

    with open("data.json", "w") as file:#change json file
        json.dump(users, file)

    return jsonify(success=True)

@app.route('/auto')#generate auto page by read data in json file
def auto():
    with open('data.json', 'r') as file:
        data = json.load(file)
    username = session['username']
    if username not in data["users"]:
        return "User not found", 404
    allAuto = data["users"][username]["auto"]
    return render_template('Auto.html', allAuto=allAuto)

@app.route('/toggle_auto', methods=['POST'])#change auto switch statuses and button color by click the button 
def toggle_auto():
    data = request.get_json()
    auto_name = data['autoName']
    username = session.get('username')
    if not username:
        return jsonify(success=False, message="User not logged in")
    #change json file statuses
    with open("data.json", "r") as file:
        users = json.load(file)
        user_data = users['users'][username]
        if user_data['auto'][auto_name]['switch'] == 'off':
            user_data['auto'][auto_name]['switch'] = 'on'
            new_status = 'on'
        else:
            user_data['auto'][auto_name]['switch'] = 'off'
            new_status = 'off'
        with open("data.json", "w") as file:
            json.dump(users, file)
    return jsonify(success=True, switch_status=new_status)

@app.route('/add_auto', methods=['POST'])#a window for add a new scene and change the record of auto in json file
def add_auto():
    if 'username' not in session:
        return jsonify(success=False, message="no record user")
    data = request.get_json()
    auto_name = data['auto_name']
    default_auto_settings = {#default info for new auto
        "switch": "off",
        "precondition": "None",
        "furniture": {
            "Light": {
                "serial_number": "001",
                "switch": "off",
                "color": "white"
            }
        }
    }

    with open("data.json", "r") as file:
        users = json.load(file)

    username = session['username']
    if auto_name in users['users'][username]['auto']:
        return jsonify(success=False, message="exist already")#same name check

    users['users'][username]['auto'][auto_name] = default_auto_settings

    with open("data.json", "w") as file:
        json.dump(users, file)

    return jsonify(success=True)

@app.route('/toggle_scene', methods=['POST'])#change scence switch statuses and button color by click the button
def toggle_scene():
    
    data = request.get_json()
    print("Received data:", data)
    if not data or 'scene_name' not in data:
        return jsonify(success=False, message="Scene name is missing or empty")
    scene_name = data['scene_name']
    if not scene_name:  
        return jsonify(success=False, message="Scene name is missing or empty")
    username = session.get('username')
    if not username:
        return jsonify(success=False, message="User not logged in")

    with open("data.json", "r") as file:
        users = json.load(file)
        user_data = users['users'][username]
    if user_data['scene'][scene_name]['switch'] == 'off':
        user_data['scene'][scene_name]['switch'] = 'on'
        new_status = 'on'
    else:
        user_data['scene'][scene_name]['switch'] = 'off'
        new_status = 'off'
    with open("data.json", "w") as file:
        json.dump(users, file)

    return jsonify(success=True, switch_status=new_status)


@app.route('/add_scene_page')#add scence interface
def add_scene_page():
    return render_template('addScene.html', user_input="Sample Text")

@app.route('/add_device_page')#add new device page interface
def add_device_page():
    username = session.get('username')
    with open("data.json", "r") as f:
        data = json.load(f)
    rooms = list(data["users"][username]["rooms"].keys())
    return render_template('addDevice.html', rooms=rooms)


@app.route('/add_device', methods=['POST'])#funtion of add new device page interface
def add_device():#add a default device to a selected exist room
    room = request.form['room_select']
    device_name = request.form['device_name']

    username = session.get('username')
    if not username:
        return "Username not found in session", 400
    with open("data.json", "r") as f:
        data = json.load(f)
    if username not in data["users"]:
        return "Username not found in JSON data", 404
    new_device = {
        "serial_number": "def",
        "switch": "off",
        "color": "default"
    }
    data["users"][username]["rooms"][room][device_name] = new_device
    with open("data.json", "w") as f:
        json.dump(data, f, indent=4)

    return redirect('/add_device_page')


@app.route('/device_detail')#Long press on the furniture button in the home screen will show the detail screen of this furniture
def device_detail():
    username = session.get('username')
    with open("data.json", "r") as f:
        data = json.load(f)
    room = request.args.get('room')
    furniture = request.args.get('furniture')
    if username and room and furniture:
        furniture_details = data["users"][username]["rooms"][room][furniture]
        if furniture_details:
            furniture_details["name"] = furniture
            return render_template('devicedetail.html', details=furniture_details)
    return "Invalid user, room, or furniture", 404
if __name__ == '__main__':
    app.run(debug=True)
