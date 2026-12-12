from utils.database import get_db_connection

class Candidate:
    @staticmethod
    def create_table():
        """Create candidates table if it doesn't exist"""
        conn = get_db_connection()
        if not conn:
            return False

        cursor = conn.cursor()
        try:
            cursor.execute("""CREATE TABLE IF NOT EXISTS candidates (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(255),
                place VARCHAR(255),
                experience VARCHAR(255),
                communication TEXT,
                technical TEXT,
                education TEXT,
                skills TEXT,
                projects TEXT,
                strengths TEXT,
                weaknesses TEXT,
                overall_assessment TEXT,
                recommendation TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )""")

            # Ensure all columns exist
            columns_to_add = [
                "ALTER TABLE candidates ADD COLUMN communication TEXT",
                "ALTER TABLE candidates ADD COLUMN technical TEXT",
                "ALTER TABLE candidates ADD COLUMN education TEXT",
                "ALTER TABLE candidates ADD COLUMN skills TEXT",
                "ALTER TABLE candidates ADD COLUMN projects TEXT",
                "ALTER TABLE candidates ADD COLUMN strengths TEXT",
                "ALTER TABLE candidates ADD COLUMN weaknesses TEXT",
                "ALTER TABLE candidates ADD COLUMN overall_assessment TEXT",
                "ALTER TABLE candidates ADD COLUMN recommendation TEXT"
            ]

            for alter_sql in columns_to_add:
                try:
                    cursor.execute(alter_sql)
                except:
                    pass  # Column might already exist

            conn.commit()
            return True
        except Exception as e:
            print(f"Error creating candidates table: {e}")
            conn.rollback()
            return False
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def reset_table():
        """Truncate candidates table to reset auto-increment to 1"""
        conn = get_db_connection()
        if not conn:
            return False

        cursor = conn.cursor()
        try:
            # TRUNCATE resets AUTO_INCREMENT in MySQL
            cursor.execute("TRUNCATE TABLE candidates")
            conn.commit()
            return True
        except Exception as e:
            print(f"Error truncating candidates table: {e}")
            conn.rollback()
            return False
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def get_all():
        """Get all candidates"""
        conn = get_db_connection()
        if not conn:
            return []

        cursor = conn.cursor()
        try:
            cursor.execute("SELECT id, name, place, experience, communication, technical, education, skills, projects, strengths, weaknesses, overall_assessment, recommendation FROM candidates ORDER BY created_at DESC")
            return cursor.fetchall()
        except Exception as e:
            print(f"Error fetching candidates: {e}")
            return []
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def get_max_id():
        """Return the current maximum id in candidates or 0 if none"""
        conn = get_db_connection()
        if not conn:
            return 0

        cursor = conn.cursor()
        try:
            cursor.execute("SELECT MAX(id) FROM candidates")
            result = cursor.fetchone()
            max_id = result[0] if result and result[0] is not None else 0
            return max_id
        except Exception as e:
            print(f"Error getting max id: {e}")
            return 0
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def set_auto_increment(value):
        """Set the AUTO_INCREMENT value for candidates table (MySQL)"""
        conn = get_db_connection()
        if not conn:
            return False

        cursor = conn.cursor()
        try:
            cursor.execute(f"ALTER TABLE candidates AUTO_INCREMENT = {int(value)}")
            conn.commit()
            return True
        except Exception as e:
            print(f"Error setting AUTO_INCREMENT: {e}")
            conn.rollback()
            return False
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def get_by_id(candidate_id):
        """Get candidate by ID"""
        conn = get_db_connection()
        if not conn:
            return None

        cursor = conn.cursor()
        try:
            cursor.execute("SELECT * FROM candidates WHERE id = %s", (candidate_id,))
            return cursor.fetchone()
        except Exception as e:
            print(f"Error fetching candidate {candidate_id}: {e}")
            return None
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def create(name, place, experience, communication, technical, education, skills, projects, strengths, weaknesses, overall_assessment, recommendation):
        """Create new candidate"""
        conn = get_db_connection()
        if not conn:
            return None

        cursor = conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO candidates (name, place, experience, communication, technical, education, skills, projects, strengths, weaknesses, overall_assessment, recommendation)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (name, place, experience, communication, technical, education, skills, projects, strengths, weaknesses, overall_assessment, recommendation))

            conn.commit()
            return cursor.lastrowid
        except Exception as e:
            print(f"Error creating candidate: {e}")
            conn.rollback()
            return None
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def update(candidate_id, **kwargs):
        """Update candidate information"""
        conn = get_db_connection()
        if not conn:
            return False

        cursor = conn.cursor()
        try:
            set_clause = ", ".join([f"{key} = %s" for key in kwargs.keys()])
            values = list(kwargs.values()) + [candidate_id]

            cursor.execute(f"UPDATE candidates SET {set_clause} WHERE id = %s", values)
            conn.commit()
            return True
        except Exception as e:
            print(f"Error updating candidate {candidate_id}: {e}")
            conn.rollback()
            return False
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def delete(candidate_id):
        """Delete candidate"""
        conn = get_db_connection()
        if not conn:
            return False

        cursor = conn.cursor()
        try:
            cursor.execute("DELETE FROM candidates WHERE id = %s", (candidate_id,))
            conn.commit()
            
            # Re-order IDs after deletion
            Candidate.reorder_ids()
            
            return True
        except Exception as e:
            print(f"Error deleting candidate {candidate_id}: {e}")
            conn.rollback()
            return False
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def reorder_ids():
        """Reorder candidate IDs to be sequential after deletion"""
        conn = get_db_connection()
        if not conn:
            return False

        cursor = conn.cursor()
        try:
            # Get all candidates ordered by created_at or current id
            cursor.execute("SELECT * FROM candidates ORDER BY created_at ASC")
            candidates = cursor.fetchall()

            if not candidates:
                # Table is empty, reset AUTO_INCREMENT to 1
                cursor.execute("ALTER TABLE candidates AUTO_INCREMENT = 1")
                conn.commit()
                return True

            # Create temporary table with new sequential IDs
            cursor.execute("""
                CREATE TEMPORARY TABLE temp_candidates AS
                SELECT 
                    ROW_NUMBER() OVER (ORDER BY created_at ASC) as new_id,
                    name, place, experience, communication, technical, education, 
                    skills, projects, strengths, weaknesses, overall_assessment, 
                    recommendation, created_at
                FROM candidates
            """)
            
            # Delete original data
            cursor.execute("DELETE FROM candidates")
            
            # Re-insert with new sequential IDs
            cursor.execute("""
                INSERT INTO candidates (id, name, place, experience, communication, technical, education, 
                                       skills, projects, strengths, weaknesses, overall_assessment, 
                                       recommendation, created_at)
                SELECT new_id, name, place, experience, communication, technical, education, 
                       skills, projects, strengths, weaknesses, overall_assessment, 
                       recommendation, created_at
                FROM temp_candidates
                ORDER BY new_id
            """)
            
            # Drop temporary table
            cursor.execute("DROP TEMPORARY TABLE temp_candidates")
            
            # Set AUTO_INCREMENT to next value
            max_id = len(candidates)
            cursor.execute(f"ALTER TABLE candidates AUTO_INCREMENT = {max_id + 1}")
            
            conn.commit()
            return True
        except Exception as e:
            print(f"Error reordering candidate IDs: {e}")
            conn.rollback()
            return False
        finally:
            cursor.close()
            conn.close()

class Interviewer:
    @staticmethod
    def create_table():
        """Create interviewers table if it doesn't exist"""
        conn = get_db_connection()
        if not conn:
            return False

        cursor = conn.cursor()
        try:
            cursor.execute("""CREATE TABLE IF NOT EXISTS interviewers (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                email VARCHAR(255) UNIQUE NOT NULL,
                password VARCHAR(255) NOT NULL,
                department VARCHAR(255),
                experience VARCHAR(255),
                specialization VARCHAR(255),
                status ENUM('active', 'inactive') DEFAULT 'active',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )""")
            # Ensure the password column exists for older databases
            try:
                cursor.execute("ALTER TABLE interviewers ADD COLUMN password VARCHAR(255) NOT NULL")
            except:
                pass
            conn.commit()
            return True
        except Exception as e:
            print(f"Error creating interviewers table: {e}")
            conn.rollback()
            return False
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def get_all():
        """Get all interviewers"""
        conn = get_db_connection()
        if not conn:
            return []

        cursor = conn.cursor()
        try:
            cursor.execute("SELECT id, name, email, department, experience, specialization, status, password FROM interviewers ORDER BY created_at DESC")
            return cursor.fetchall()
        except Exception as e:
            print(f"Error fetching interviewers: {e}")
            return []
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def create(name, email, department, experience, specialization):
        """Create new interviewer"""
        conn = get_db_connection()
        if not conn:
            return None

        cursor = conn.cursor()
        try:
            # Compute default password as name + '123'
            interviewer_password = f"{name}123"

            cursor.execute("""
                INSERT INTO interviewers (name, email, department, experience, specialization, password)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (name, email, department, experience, specialization, interviewer_password))

            conn.commit()
            return cursor.lastrowid
        except Exception as e:
            print(f"Error creating interviewer: {e}")
            conn.rollback()
            return None
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def update_status(interviewer_id, status):
        """Update interviewer status"""
        conn = get_db_connection()
        if not conn:
            return False

        cursor = conn.cursor()
        try:
            cursor.execute("UPDATE interviewers SET status = %s WHERE id = %s", (status, interviewer_id))
            conn.commit()
            return True
        except Exception as e:
            print(f"Error updating interviewer status: {e}")
            conn.rollback()
            return False
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def delete(interviewer_id):
        """Delete interviewer"""
        conn = get_db_connection()
        if not conn:
            return False

        cursor = conn.cursor()
        try:
            cursor.execute("DELETE FROM interviewers WHERE id = %s", (interviewer_id,))
            conn.commit()
            
            # Re-order IDs after deletion
            Interviewer.reorder_ids()
            
            return True
        except Exception as e:
            print(f"Error deleting interviewer {interviewer_id}: {e}")
            conn.rollback()
            return False
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def reorder_ids():
        """Reorder interviewer IDs to be sequential after deletion"""
        conn = get_db_connection()
        if not conn:
            return False

        cursor = conn.cursor()
        try:
            # Get all interviewers ordered by created_at
            cursor.execute("SELECT * FROM interviewers ORDER BY created_at ASC")
            interviewers = cursor.fetchall()

            if not interviewers:
                # Table is empty, reset AUTO_INCREMENT to 1
                cursor.execute("ALTER TABLE interviewers AUTO_INCREMENT = 1")
                conn.commit()
                return True

            # Create temporary table with new sequential IDs
            cursor.execute("""
                CREATE TEMPORARY TABLE temp_interviewers AS
                SELECT 
                    ROW_NUMBER() OVER (ORDER BY created_at ASC) as new_id,
                    name, email, password, department, experience, specialization, status, created_at
                FROM interviewers
            """)
            
            # Delete original data
            cursor.execute("DELETE FROM interviewers")
            
            # Re-insert with new sequential IDs
            cursor.execute("""
                INSERT INTO interviewers (id, name, email, password, department, experience, specialization, status, created_at)
                SELECT new_id, name, email, password, department, experience, specialization, status, created_at
                FROM temp_interviewers
                ORDER BY new_id
            """)
            
            # Drop temporary table
            cursor.execute("DROP TEMPORARY TABLE temp_interviewers")
            
            # Set AUTO_INCREMENT to next value
            max_id = len(interviewers)
            cursor.execute(f"ALTER TABLE interviewers AUTO_INCREMENT = {max_id + 1}")
            
            conn.commit()
            return True
        except Exception as e:
            print(f"Error reordering interviewer IDs: {e}")
            conn.rollback()
            return False
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def authenticate(username, password):
        """Authenticate interviewer by email or name and password"""
        conn = get_db_connection()
        if not conn:
            return None

        cursor = conn.cursor()
        try:
            cursor.execute(
                "SELECT id, name, email, department, experience, specialization, status, password FROM interviewers WHERE (email=%s OR name=%s) AND password=%s",
                (username, username, password)
            )
            return cursor.fetchone()
        except Exception as e:
            print(f"Error authenticating interviewer: {e}")
            return None
        finally:
            cursor.close()
            conn.close()

class Admin:
    @staticmethod
    def create_table():
        """Create admin table if it doesn't exist"""
        conn = get_db_connection()
        if not conn:
            return False

        cursor = conn.cursor()
        try:
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS admin (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    adminnme VARCHAR(255) NOT NULL,
                    adminmail VARCHAR(255) UNIQUE NOT NULL,
                    adminpass VARCHAR(255) NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.commit()
            return True
        except Exception as e:
            print(f"Error creating admin table: {e}")
            conn.rollback()
            return False
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def authenticate(username, password):
        """Authenticate admin user"""
        conn = get_db_connection()
        if not conn:
            return None

        cursor = conn.cursor()
        try:
            cursor.execute(
                "SELECT adminnme, adminpass FROM admin WHERE adminmail=%s AND adminpass=%s",
                (username, password)
            )
            return cursor.fetchone()
        except Exception as e:
            print(f"Error authenticating admin: {e}")
            return None
        finally:
            cursor.close()
            conn.close()