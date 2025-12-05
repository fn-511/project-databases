import sqlite3

conn = sqlite3.connect('school.db')
cursor = conn.cursor()

# Students table
cursor.execute("""
CREATE TABLE IF NOT EXISTS students(
    student_id INTEGER PRIMARY KEY,
    first_name TEXT,
    last_name TEXT,
    age INTEGER,
    grade TEXT,
    registration_date TEXT
)
""")

# Lessons table
cursor.execute("""
CREATE TABLE IF NOT EXISTS lessons(
    lesson_id INTEGER PRIMARY KEY,
    lesson_name TEXT
)
""")

# Linking table (Many-to-Many)
cursor.execute("""
CREATE TABLE IF NOT EXISTS student_lessons(
    student_id INTEGER,
    lesson_id INTEGER,
    FOREIGN KEY(student_id) REFERENCES students(student_id),
    FOREIGN KEY(lesson_id) REFERENCES lessons(lesson_id),
    PRIMARY KEY(student_id, lesson_id)
)
""")

print("""Please choose an operation:
* To add a student press a
* To delete a student press d
* To update a student press u
* To show a student press s
""")

# Function to check if student ID already exists
def check_student_id_exists(student_id):
    try:
        cursor.execute("SELECT student_id FROM students WHERE student_id = ?", (student_id,))
        return cursor.fetchone() is not None
    except:
        return False

# Function to get integer input with error handling
def get_integer_input(prompt):
    while True:
        try:
            value = int(input(prompt))
            return value
        except ValueError:
            print("Error: Please enter a valid number!")

# Function to update student lessons
def update_student_lessons(student_id):
    try:
        # Show current lessons
        cursor.execute("""
            SELECT lessons.lesson_name 
            FROM lessons
            INNER JOIN student_lessons ON lessons.lesson_id = student_lessons.lesson_id
            WHERE student_lessons.student_id = ?
        """, (student_id,))
        current_lessons = cursor.fetchall()
        
        if current_lessons:
            print("Current lessons:")
            for lesson in current_lessons:
                print(f"- {lesson[0]}")
        
        # Ask if user wants to update lessons
        update_choice = input("Do you want to update lessons? (yes/no): ").strip().lower()
        
        if update_choice in ['yes', 'y']:
            # Remove current lessons
            cursor.execute("DELETE FROM student_lessons WHERE student_id = ?", (student_id,))
            
            # Get new lessons from user
            lessons_input = input("Enter new lessons separated by commas: ")
            lessons_list = [lesson.strip() for lesson in lessons_input.split(",")]
            
            for lesson_name in lessons_list:
                cursor.execute("SELECT lesson_id FROM lessons WHERE lesson_name = ?", (lesson_name,))
                row = cursor.fetchone()
                if row is None:
                    cursor.execute("INSERT INTO lessons (lesson_name) VALUES (?)", (lesson_name,))
                    conn.commit()
                    lesson_id = cursor.lastrowid
                else:
                    lesson_id = row[0]
                
                cursor.execute("INSERT INTO student_lessons (student_id, lesson_id) VALUES (?, ?)", 
                             (student_id, lesson_id))
            
            print("Lessons updated successfully!")
    except Exception as e:
        print(f"Error updating lessons: {e}")

# Add student with lessons
def Add_student(a):
    if a == 'a':
        try:
            # Check student ID before asking for other info
            student_id = get_integer_input('Enter student id: ')
            
            # Check if ID already exists
            if check_student_id_exists(student_id):
                print("Error: Student ID already exists! Please use a different ID.")
                return
            
            first_name = input('Enter student first name: ')
            last_name = input('Enter student last name: ')
            
            # Validate age is integer
            student_age = get_integer_input('Enter student age: ')
            
            student_grade = input('Enter student grade: ')
            registration_date = input('Enter registration date: ')

            student_data = (student_id, first_name, last_name, student_age, student_grade, registration_date)
            cursor.execute("""
            INSERT INTO students (student_id, first_name, last_name, age, grade, registration_date)
            VALUES (?,?,?,?,?,?)
            """, student_data)

            # Get lessons from user
            lessons_input = input("Enter lessons separated by commas: ")
            lessons_list = [lesson.strip() for lesson in lessons_input.split(",")]

            for lesson_name in lessons_list:
                cursor.execute("SELECT lesson_id FROM lessons WHERE lesson_name = ?", (lesson_name,))
                row = cursor.fetchone()
                if row is None:
                    cursor.execute("INSERT INTO lessons (lesson_name) VALUES (?)", (lesson_name,))
                    conn.commit()
                    lesson_id = cursor.lastrowid
                else:
                    lesson_id = row[0]

                cursor.execute("INSERT INTO student_lessons (student_id, lesson_id) VALUES (?, ?)", 
                             (student_id, lesson_id))

            conn.commit()
            print("Student and lessons added successfully!")
            
        except sqlite3.Error as e:
            print(f"Database error: {e}")
        except Exception as e:
            print(f"Error: {e}")

# Delete student with relations
def Delete_student(a):
    if a == 'd':
        try:
            student_id = get_integer_input('Enter student id to delete: ')
            
            # Check if student exists
            cursor.execute("SELECT * FROM students WHERE student_id = ?", (student_id,))
            student = cursor.fetchone()

            if student:
                confirm = input(f"Are you sure you want to delete student {student_id}? (yes/no): ")
                if confirm.lower() in ['yes', 'y']:
                    cursor.execute("DELETE FROM student_lessons WHERE student_id = ?", (student_id,))
                    cursor.execute("DELETE FROM students WHERE student_id = ?", (student_id,))
                    conn.commit()
                    print("Student deleted successfully!")
                else:
                    print("Deletion cancelled.")
            else:
                print("Error: Student not found in database.")
                
        except Exception as e:
            print(f"Error: {e}")

# Update student info
def Update_student(a):
    if a == 'u':
        try:
            student_id = get_integer_input('Enter student id to update: ')
            
            # Check if student exists
            cursor.execute("SELECT * FROM students WHERE student_id = ?", (student_id,))
            student = cursor.fetchone()

            if student:
                print("Student found. Enter new information:")
                first_name = input('Enter new first name: ')
                last_name = input('Enter new last name: ')
                
                # Validate age is integer
                student_age = get_integer_input('Enter new age: ')
                
                student_grade = input('Enter new grade: ')
                registration_date = input('Enter new registration date: ')

                cursor.execute("""
                    UPDATE students
                    SET first_name = ?, last_name = ?, age = ?, grade = ?, registration_date = ?
                    WHERE student_id = ?
                """, (first_name, last_name, student_age, student_grade, registration_date, student_id))

                # Update lessons
                update_student_lessons(student_id)
                
                conn.commit()
                print("Student updated successfully!")
            else:
                print("Error: Student not found in database.")
                
        except Exception as e:
            print(f"Error: {e}")

# Show student with lessons
def Show_student(a):
    if a == 's':
        try:
            student_id = get_integer_input('Enter student id to show: ')
            
            # Check if student exists
            cursor.execute("SELECT * FROM students WHERE student_id = ?", (student_id,))
            student = cursor.fetchone()

            if student:
                print("\n--- Student Information ---")
                print(f"ID: {student[0]}")
                print(f"First Name: {student[1]}")
                print(f"Last Name: {student[2]}")
                print(f"Age: {student[3]}")
                print(f"Grade: {student[4]}")
                print(f"Registration Date: {student[5]}")

                cursor.execute("""
                    SELECT lessons.lesson_name
                    FROM lessons
                    INNER JOIN student_lessons ON lessons.lesson_id = student_lessons.lesson_id
                    WHERE student_lessons.student_id = ?
                """, (student_id,))
                lessons = cursor.fetchall()

                if lessons:
                    print("Lessons:")
                    for lesson in lessons:
                        print(f"- {lesson[0]}")
                else:
                    print("No lessons found for this student.")
            else:
                print("Error: Student not found in database.")
                
        except Exception as e:
            print(f"Error: {e}")

# Main loop
while True:
    try:
        # User choice
        choice = input("\nEnter your choice (a/d/u/s) or 'q' to quit: ").strip().lower()
        
        if choice == 'q':
            print("Goodbye!")
            break
        elif choice in ['a', 'd', 'u', 's']:
            if choice == 'a':
                Add_student(choice)
            elif choice == 'd':
                Delete_student(choice)
            elif choice == 'u':
                Update_student(choice)
            elif choice == 's':
                Show_student(choice)
        else:
            print("Invalid choice! Please enter a, d, u, s, or q to quit.")
            
    except Exception as e:
        print(f"Unexpected error: {e}. Please try again.")

conn.close()