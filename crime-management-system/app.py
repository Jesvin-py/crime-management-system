from flask import Flask, render_template, request, redirect, url_for, flash
import mysql.connector
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import io
import base64

app = Flask(__name__)
app.secret_key = 'your_secret_key'


def create_connection():
    connection = None
    try:
        connection = mysql.connector.connect(
            host='localhost',
            user='root',
            password='All5good',
            database='Crime_management'
        )
        print("Connection to MySQL DB successful")
    except Exception as e:
        print(f"The error '{e}' occurred")
    return connection

def officer_login(connection, username, password):
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM officers WHERE username=%s AND password=%s", (username, password))
    return cursor.fetchone() is not None

def user_login(connection, username, password):
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM users WHERE username=%s AND password=%s", (username, password))
    return cursor.fetchone() is not None


@app.route('/')
def home():
    return render_template('login.html')

@app.route('/login', methods=['POST'])
def login():
    connection = create_connection()
    user_type = request.form['user_type']
    username = request.form['username']

    if user_type == 'officer':
        password = request.form['password']
        if officer_login(connection, username, password):
            return redirect(url_for('officer_dashboard'))
        else:
            flash("Invalid officer credentials!")
    
    elif user_type == 'user':
        password = request.form['password']
        if user_login(connection, username, password):
            return redirect(url_for('user_dashboard'))
        else:
            flash("Invalid user credentials!")
    
    return redirect(url_for('home'))
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        # Check if the username already exists
        connection = create_connection()
        cursor = connection.cursor()
        cursor.execute("SELECT * FROM users WHERE username=%s", (username,))
        existing_user = cursor.fetchone()

        if existing_user:
            flash("Username already exists! Please choose a different one.")
            return redirect(url_for('register'))

        # Insert new user into the database
        cursor.execute("INSERT INTO users (username, password) VALUES (%s, %s)", (username, password))
        connection.commit()
        cursor.close()

        flash("Account created successfully! You can now log in.")
        return redirect(url_for('home'))

    return render_template('register.html')


@app.route('/officer_dashboard')
def officer_dashboard():
    return render_template('officer_dashboard.html')

@app.route('/user_dashboard', methods=['GET', 'POST'])
def user_dashboard():
    crimes = None  # This will hold the crime data
    locality = None  # This will hold the locality entered by the user

    if request.method == 'POST':
        locality = request.form['locality']
        connection = create_connection()
        cursor = connection.cursor()

        # Query to fetch all columns of crimes in the entered locality
        cursor.execute("SELECT * FROM crime WHERE Location LIKE %s", ('%' + locality + '%',))
        crimes = cursor.fetchall()  # Fetch all matching crimes

        # Close the cursor and connection
        cursor.close()

    return render_template('user_dashboard.html', crimes=crimes, locality=locality)

# STATION MANAGEMENT
@app.route('/manage_stations', methods=['GET', 'POST'])
def manage_stations():
    connection = create_connection()
    cursor = connection.cursor()

    if request.method == 'POST':
        if 'add_station' in request.form:
            station_id = request.form['station_id']
            name = request.form['name']
            location = request.form['location']
            query = "INSERT INTO Station (Station_ID, Name, Location) VALUES (%s, %s, %s)"
            cursor.execute(query, (station_id, name, location))
            connection.commit()
            flash("Station added successfully!")

        elif 'edit_station' in request.form:
            station_id = request.form['station_id']
            cursor.execute("SELECT * FROM Station WHERE Station_ID = %s", (station_id,))
            station = cursor.fetchone()
            if station:
                new_name = request.form.get('new_name', station[1])
                new_location = request.form.get('new_location', station[2])
                update_query = "UPDATE Station SET Name = %s, Location = %s WHERE Station_ID = %s"
                cursor.execute(update_query, (new_name, new_location, station_id))
                connection.commit()
                flash("Station updated successfully!")
            else:
                flash("Station not found.")

        elif 'delete_station' in request.form:
            station_id = request.form['station_id']
            cursor.execute("DELETE FROM Station WHERE Station_ID = %s", (station_id,))
            connection.commit()
            flash("Station deleted successfully.")

    cursor.execute("SELECT * FROM Station")
    stations = cursor.fetchall()
    connection.close()
    return render_template('manage_stations.html', stations=stations)

# OFFICER MANAGEMENT
@app.route('/manage_officers', methods=['GET', 'POST'])
def manage_officers():
    connection = create_connection()
    cursor = connection.cursor()

    if request.method == 'POST':
        if 'add_officer' in request.form:
            officer_id = request.form['officer_id']
            f_name = request.form['f_name']
            l_name = request.form['l_name']
            rank = request.form['rank']
            station_id = request.form['station_id']
            # Use backticks for `Rank` and `Station_ID`
            query = "INSERT INTO Officer (Officer_ID, F_name, L_name, `Rank`, Station_ID) VALUES (%s, %s, %s, %s, %s)"
            cursor.execute(query, (officer_id, f_name, l_name, rank, station_id))
            connection.commit()
            flash("Officer added successfully!")

        elif 'edit_officer' in request.form:
            officer_id = request.form['officer_id']
            cursor.execute("SELECT * FROM Officer WHERE Officer_ID = %s", (officer_id,))
            officer = cursor.fetchone()
            if officer:
                new_f_name = request.form.get('new_f_name', officer[1])
                new_l_name = request.form.get('new_l_name', officer[2])
                new_rank = request.form.get('new_rank', officer[3])
                new_station_id = request.form.get('new_station_id', officer[4])
                # Use backticks for `Rank`
                update_query = "UPDATE Officer SET F_name = %s, L_name = %s, `Rank` = %s, Station_ID = %s WHERE Officer_ID = %s"
                cursor.execute(update_query, (new_f_name, new_l_name, new_rank, new_station_id, officer_id))
                connection.commit()
                flash("Officer updated successfully!")
            else:
                flash("Officer not found.")

        elif 'delete_officer' in request.form:
            officer_id = request.form['officer_id']
            cursor.execute("DELETE FROM Officer WHERE Officer_ID = %s", (officer_id,))
            connection.commit()
            flash("Officer deleted successfully.")

    cursor.execute("SELECT * FROM Officer")
    officers = cursor.fetchall()
    connection.close()
    return render_template('manage_officers.html', officers=officers)


# CRIME MANAGEMENT
@app.route('/manage_crimes', methods=['GET', 'POST'])
def manage_crimes():
    connection = create_connection()
    cursor = connection.cursor()

    if request.method == 'POST':
        if 'add_crime' in request.form:
            crime_id = request.form['crime_id']
            date = request.form['date']
            location = request.form['location']
            description = request.form['description']
            status = request.form['status']
            crime_type_id = request.form['crime_type_id']
            locality_id = request.form['locality_id']
            officer_id = request.form['officer_id']
            query = "INSERT INTO Crime (Crime_ID, Date, Location, Description, Status, CrimeType_ID, Locality_ID, Officer_ID) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)"
            cursor.execute(query, (crime_id, date, location, description, status, crime_type_id, locality_id, officer_id))
            connection.commit()
            flash("Crime added successfully!")

        elif 'edit_crime' in request.form:
            crime_id = request.form['crime_id']
            cursor.execute("SELECT * FROM Crime WHERE Crime_ID = %s", (crime_id,))
            crime = cursor.fetchone()
            if crime:
                new_date = request.form.get('new_date', crime[1])
                new_location = request.form.get('new_location', crime[2])
                new_description = request.form.get('new_description', crime[3])
                new_status = request.form.get('new_status', crime[4])
                new_officer_id = request.form.get('new_officer_id', crime[6])
                update_query = "UPDATE Crime SET Date = %s, Location = %s, Description = %s, Status = %s, Officer_ID = %s WHERE Crime_ID = %s"
                cursor.execute(update_query, (new_date, new_location, new_description, new_status, new_officer_id, crime_id))
                connection.commit()
                flash("Crime updated successfully!")
            else:
                flash("Crime not found.")

        elif 'delete_crime' in request.form:
            crime_id = request.form['crime_id']
            cursor.execute("DELETE FROM Crime WHERE Crime_ID = %s", (crime_id,))
            connection.commit()
            flash("Crime deleted successfully.")

    cursor.execute("SELECT * FROM Crime")
    crimes = cursor.fetchall()
    connection.close()
    return render_template('manage_crimes.html', crimes=crimes)



# CRIME TYPE MANAGEMENT
@app.route('/manage_crime_types', methods=['GET', 'POST'])
def manage_crime_types():
    connection = create_connection()
    cursor = connection.cursor()

    if request.method == 'POST':
        if 'add_crime_type' in request.form:
            crime_type_id = request.form['crime_type_id']
            crime_type_name = request.form['crime_type_name']
            query = "INSERT INTO Crime_Type (CrimeType_ID, Name) VALUES (%s, %s)"
            cursor.execute(query, (crime_type_id, crime_type_name))
            connection.commit()
            flash("Crime Type added successfully!")

        elif 'edit_crime_type' in request.form:
            crime_type_id = request.form['crime_type_id']
            cursor.execute("SELECT * FROM Crime_Type WHERE CrimeType_ID = %s", (crime_type_id,))
            crime_type = cursor.fetchone()
            if crime_type:
                new_name = request.form.get('new_name', crime_type[1])
                update_query = "UPDATE Crime_Type SET Name = %s WHERE CrimeType_ID = %s"
                cursor.execute(update_query, (new_name, crime_type_id))
                connection.commit()
                flash("Crime Type updated successfully!")
            else:
                flash("Crime Type not found.")

        elif 'delete_crime_type' in request.form:
            crime_type_id = request.form['crime_type_id']
            cursor.execute("DELETE FROM Crime_Type WHERE CrimeType_ID = %s", (crime_type_id,))
            connection.commit()
            flash("Crime Type deleted successfully.")

    cursor.execute("SELECT * FROM Crime_Type")
    crime_types = cursor.fetchall()
    connection.close()
    return render_template('manage_crime_types.html', crime_types=crime_types)


# LOCALITY MANAGEMENT
@app.route('/manage_localities', methods=['GET', 'POST'])
def manage_localities():
    connection = create_connection()
    cursor = connection.cursor()

    if request.method == 'POST':
        if 'add_locality' in request.form:
            locality_id = request.form['locality_id']
            name = request.form['name']
            city = request.form['city']
            state = request.form['state']
            pincode = request.form['pincode']
            if validate_pincode(pincode):
                query = "INSERT INTO Locality (Locality_ID, Name, City, State, Pincode) VALUES (%s, %s, %s, %s, %s)"
                cursor.execute(query, (locality_id, name, city, state, pincode))
                connection.commit()
                flash("Locality added successfully!")
            else:
                flash("Invalid pincode format. It should be 5 or 6 digits.")

        elif 'edit_locality' in request.form:
            locality_id = request.form['locality_id']
            cursor.execute("SELECT * FROM Locality WHERE Locality_ID = %s", (locality_id,))
            locality = cursor.fetchone()
            if locality:
                new_name = request.form.get('new_name', locality[1])
                new_city = request.form.get('new_city', locality[2])
                new_state = request.form.get('new_state', locality[3])
                new_pincode = request.form.get('new_pincode', locality[4])

                if validate_pincode(new_pincode):
                    update_query = "UPDATE Locality SET Name = %s, City = %s, State = %s, Pincode = %s WHERE Locality_ID = %s"
                    cursor.execute(update_query, (new_name, new_city, new_state, new_pincode, locality_id))
                    connection.commit()
                    flash("Locality updated successfully!")
                else:
                    flash("Invalid pincode format. It should be 5 or 6 digits.")
            else:
                flash("Locality not found.")

        elif 'delete_locality' in request.form:
            locality_id = request.form['locality_id']
            cursor.execute("DELETE FROM Locality WHERE Locality_ID = %s", (locality_id,))
            connection.commit()
            flash("Locality deleted successfully.")

    cursor.execute("SELECT * FROM Locality")
    localities = cursor.fetchall()
    connection.close()
    return render_template('manage_localities.html', localities=localities)

def validate_pincode(pincode):
    return len(pincode) in [5, 6] and pincode.isdigit()



# CRIMINAL MANAGEMENT
@app.route('/manage_criminals', methods=['GET', 'POST'])
def manage_criminals():
    connection = create_connection()
    cursor = connection.cursor()

    if request.method == 'POST':
        if 'add_criminal' in request.form:
            criminal_id = request.form['criminal_id']
            f_name = request.form['f_name']
            l_name = request.form['l_name']
            dob = request.form['dob']
            address = request.form['address']
            query = "INSERT INTO Criminal (Criminal_ID, F_name, L_name, DOB, Address) VALUES (%s, %s, %s, %s, %s)"
            cursor.execute(query, (criminal_id, f_name, l_name, dob, address))
            connection.commit()
            flash("Criminal added successfully!")

        elif 'edit_criminal' in request.form:
            criminal_id = request.form['criminal_id']
            cursor.execute("SELECT * FROM Criminal WHERE Criminal_ID = %s", (criminal_id,))
            criminal = cursor.fetchone()
            if criminal:
                new_f_name = request.form.get('new_f_name', criminal[1])
                new_l_name = request.form.get('new_l_name', criminal[2])
                new_dob = request.form.get('new_dob', criminal[3])
                new_address = request.form.get('new_address', criminal[4])

                update_query = "UPDATE Criminal SET F_name = %s, L_name = %s, DOB = %s, Address = %s WHERE Criminal_ID = %s"
                cursor.execute(update_query, (new_f_name, new_l_name, new_dob, new_address, criminal_id))
                connection.commit()
                flash("Criminal updated successfully!")
            else:
                flash("Criminal not found.")

        elif 'delete_criminal' in request.form:
            criminal_id = request.form['criminal_id']
            cursor.execute("DELETE FROM Criminal WHERE Criminal_ID = %s", (criminal_id,))
            connection.commit()
            flash("Criminal deleted successfully.")

        elif 'update_crime_count' in request.form:
            criminal_id = request.form['criminal_id']
            change = int(request.form['change'])
            cursor.execute("SELECT No_of_Crimes FROM Criminal WHERE Criminal_ID = %s", (criminal_id,))
            result = cursor.fetchone()
            if result:
                new_count = result[0] + change
                if new_count < 0:
                    flash("Crime count cannot be negative.")
                else:
                    update_query = "UPDATE Criminal SET No_of_Crimes = %s WHERE Criminal_ID = %s"
                    cursor.execute(update_query, (new_count, criminal_id))
                    connection.commit()
                    flash(f"Updated crime count for Criminal ID {criminal_id} to {new_count}.")
            else:
                flash("Criminal not found.")

    cursor.execute("SELECT * FROM Criminal")
    criminals = cursor.fetchall()
    connection.close()
    return render_template('manage_criminals.html', criminals=criminals)



# PARTICIPANT MANAGEMENT
@app.route('/manage_participants', methods=['GET', 'POST'])
def manage_participants():
    connection = create_connection()
    cursor = connection.cursor()

    if request.method == 'POST':
        if 'view_participants' in request.form:
            crime_id = request.form['crime_id']
            cursor.execute("SELECT Person_ID, Role FROM Crime_Participants WHERE Crime_ID = %s", (crime_id,))
            participants = cursor.fetchall()
            return render_template('manage_participants.html', participants=participants, crime_id=crime_id)

        elif 'add_participant' in request.form:
            crime_id = request.form['crime_id']
            person_id = request.form['person_id']
            role = request.form['role']
            if role in ['Victim', 'Witness']:
                query = "INSERT INTO Crime_Participants (Crime_ID, Person_ID, Role) VALUES (%s, %s, %s)"
                cursor.execute(query, (crime_id, person_id, role))
                connection.commit()
                flash("Participant added successfully!")
            else:
                flash("Role must be either 'Victim' or 'Witness'.")

        elif 'edit_participant' in request.form:
            crime_id = request.form['crime_id']
            person_id = request.form['person_id']
            cursor.execute("SELECT Role FROM Crime_Participants WHERE Crime_ID = %s AND Person_ID = %s", (crime_id, person_id))
            participant = cursor.fetchone()
            if participant:
                current_role = participant[0]
                new_role = 'Victim' if current_role == 'Witness' else 'Witness'
                update_query = "UPDATE Crime_Participants SET Role = %s WHERE Crime_ID = %s AND Person_ID = %s"
                cursor.execute(update_query, (new_role, crime_id, person_id))
                connection.commit()
                flash(f"Participant role updated from {current_role} to {new_role}.")
            else:
                flash("Participant not found.")

        elif 'delete_participant' in request.form:
            crime_id = request.form['crime_id']
            person_id = request.form['person_id']
            cursor.execute("DELETE FROM Crime_Participants WHERE Crime_ID = %s AND Person_ID = %s", (crime_id, person_id))
            connection.commit()
            flash("Participant deleted successfully.")

    cursor.execute("SELECT * FROM Crime")  # Assuming you have a Crime table to select crime IDs from
    crimes = cursor.fetchall()
    connection.close()
    return render_template('manage_participants.html', crimes=crimes)


# CRIME-CRIMINAL ASSOCIATION
@app.route('/manage_crime_criminal', methods=['GET', 'POST'])
def manage_crime_criminal():
    connection = create_connection()
    cursor = connection.cursor()

    if request.method == 'POST':
        if 'link_criminal' in request.form:
            criminal_id = request.form['criminal_id']
            crime_id = request.form['crime_id']
            try:
                query = "INSERT INTO Crime_Criminal (Criminal_ID, Crime_ID) VALUES (%s, %s)"
                cursor.execute(query, (criminal_id, crime_id))
                connection.commit()
                flash(f"Criminal ID {criminal_id} linked to Crime ID {crime_id} successfully.")
            except Exception as e:
                flash(f"Error linking criminal to crime: {e}")

        elif 'unlink_criminal' in request.form:
            criminal_id = request.form['criminal_id']
            crime_id = request.form['crime_id']
            query = "DELETE FROM Crime_Criminal WHERE Criminal_ID = %s AND Crime_ID = %s"
            cursor.execute(query, (criminal_id, crime_id))
            connection.commit()
            flash(f"Criminal ID {criminal_id} unlinked from Crime ID {crime_id} successfully.")

        elif 'view_associated_crimes' in request.form:
            criminal_id = request.form['criminal_id']
            query = """
            SELECT Crime.Crime_ID, Crime.Description 
            FROM Crime_Criminal
            JOIN Crime ON Crime_Criminal.Crime_ID = Crime.Crime_ID 
            WHERE Crime_Criminal.Criminal_ID = %s
            """
            cursor.execute(query, (criminal_id,))
            crimes = cursor.fetchall()
            return render_template('manage_crime_criminal.html', crimes=crimes, criminal_id=criminal_id)

    cursor.execute("SELECT * FROM Criminal")  # Assuming you have a Criminal table to select criminal IDs from
    criminals = cursor.fetchall()
    cursor.execute("SELECT * FROM Crime")  # Assuming you have a Crimes table to select crime IDs from
    crimes_list = cursor.fetchall()
    connection.close()
    return render_template('manage_crime_criminal.html', criminals=criminals, crimes=crimes_list)


def generate_crime_statistics(connection):
    try:
        query = """
        SELECT ct.Name AS Crime_Type, COUNT(c.Crime_ID) AS Crime_Count 
        FROM Crime c
        JOIN Crime_Type ct ON c.CrimeType_ID = ct.CrimeType_ID
        GROUP BY ct.Name
        """
        df = pd.read_sql(query, connection)

        # Debugging: Check if data is fetched
        print(f"Fetched data for Crime Type count: {df.head()}")

        plt.figure(figsize=(10, 6))
        sns.barplot(x='Crime_Type', y='Crime_Count', data=df)
        plt.title('Crime Count by Type')
        plt.xlabel('Crime Type')
        plt.ylabel('Count')
        plt.xticks(rotation=45)
        plt.tight_layout()

        img = io.BytesIO()
        plt.savefig(img, format='png')
        img.seek(0)
        plot_url = base64.b64encode(img.getvalue()).decode()
        plt.close()

        return plot_url

    except Exception as e:
        print(f"Error in generating crime statistics plot: {e}")
        raise  # Re-raise the error to be caught by the main route

def generate_crime_count_by_locality(connection):
    query = """
    SELECT l.Name AS Locality, COUNT(c.Crime_ID) AS Crime_Count 
    FROM Crime c
    JOIN Locality l ON c.Locality_ID = l.Locality_ID
    GROUP BY l.Name
    """
    df = pd.read_sql(query, connection)

    plt.figure(figsize=(10, 6))
    sns.barplot(x='Locality', y='Crime_Count', data=df)
    plt.title('Crime Count by Locality')
    plt.xlabel('Locality')
    plt.ylabel('Count')
    plt.xticks(rotation=45)
    plt.tight_layout()

    img = io.BytesIO()
    plt.savefig(img, format='png')
    img.seek(0)
    plot_url = base64.b64encode(img.getvalue()).decode()
    plt.close()
    
    return plot_url

def visualize_crime_trends(connection):
    query = """
    SELECT DATE(c.Date) AS Crime_Date, COUNT(c.Crime_ID) AS Crime_Count 
    FROM Crime c
    GROUP BY Crime_Date
    ORDER BY Crime_Date
    """
    df = pd.read_sql(query, connection)

    plt.figure(figsize=(12, 6))
    sns.lineplot(x='Crime_Date', y='Crime_Count', data=df)
    plt.title('Crime Trends Over Time')
    plt.xlabel('Date')
    plt.ylabel('Crime Count')
    plt.xticks(rotation=45)
    plt.tight_layout()

    img = io.BytesIO()
    plt.savefig(img, format='png')
    img.seek(0)
    plot_url = base64.b64encode(img.getvalue()).decode()
    plt.close()
    
    return plot_url

@app.route('/reports_and_analytics', methods=['GET', 'POST'])
def reports_and_analytics():
    connection = create_connection()
    plot_url = None

    if request.method == 'POST':
        option = request.form.get('option')

        # Debugging: Check what option is selected
        print(f"Selected option: {option}")

        try:
            if option == '1':
                plot_url = generate_crime_statistics(connection)
            elif option == '2':
                plot_url = generate_crime_count_by_locality(connection)
            elif option == '3':
                plot_url = visualize_crime_trends(connection)
            else:
                flash("Invalid option selected.")
                print("Invalid option selected.")
        except Exception as e:
            print(f"Error generating plot: {e}")
            flash("An error occurred while generating the report. Please try again.")

    return render_template('reports_and_analytics.html', plot_url=plot_url)





if __name__ == '__main__':
    app.run(debug=True, port=5002)
