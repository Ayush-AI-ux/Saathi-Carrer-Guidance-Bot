import sqlite3

def migrate_database():
    """Migrate existing database to new schema"""
    conn = sqlite3.connect('career_guidance.db')
    cursor = conn.cursor()
    
    print("Starting database migration...")
    
    # Check if last_login column exists
    cursor.execute("PRAGMA table_info(users)")
    columns = [column[1] for column in cursor.fetchall()]
    
    if 'last_login' not in columns:
        print("Adding last_login column to users table...")
        cursor.execute("ALTER TABLE users ADD COLUMN last_login TIMESTAMP")
        print("✓ Added last_login column")
    
    if 'avatar_path' not in columns:
        print("Adding avatar_path column to users table...")
        cursor.execute("ALTER TABLE users ADD COLUMN avatar_path TEXT")
        print("✓ Added avatar_path column")
    
    # Check profiles table
    cursor.execute("PRAGMA table_info(profiles)")
    profile_columns = [column[1] for column in cursor.fetchall()]
    
    new_profile_columns = ['career_goals', 'work_preferences', 'location_preference', 'salary_expectation']
    for col in new_profile_columns:
        if col not in profile_columns:
            print(f"Adding {col} column to profiles table...")
            cursor.execute(f"ALTER TABLE profiles ADD COLUMN {col} TEXT")
            print(f"✓ Added {col} column")
    
    # Check conversations table for sentiment
    cursor.execute("PRAGMA table_info(conversations)")
    conv_columns = [column[1] for column in cursor.fetchall()]
    
    if 'sentiment' not in conv_columns:
        print("Adding sentiment column to conversations table...")
        cursor.execute("ALTER TABLE conversations ADD COLUMN sentiment TEXT")
        print("✓ Added sentiment column")
    
    conn.commit()
    conn.close()
    
    print("\n✅ Database migration completed successfully!")
    print("You can now run your application.")

if __name__ == "__main__":
    try:
        migrate_database()
    except Exception as e:
        print(f"❌ Migration error: {e}")
        print("\nAlternative: Delete career_guidance.db and restart the app to create a fresh database.")