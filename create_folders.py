import os

# --- CONFIGURATION ---
# Set the path where you want to create the organized photo folders
# This should be the root directory for your photo backup
DEST_DIR = "/path/to/your/photo/backup"  # CHANGE THIS TO YOUR DESIRED PATH

# Range of years to create folders for
START_YEAR = 2010
END_YEAR = 2026

print(f"📂 Creating folder structure at: {DEST_DIR}")

# 1. Create the Main Parent Folder
try:
    os.makedirs(DEST_DIR, exist_ok=True)
    print(f"✅ Created/Verified main folder: {DEST_DIR}")
except PermissionError:
    print("❌ ERROR: No permission to create folders at this location.")
    print("   On macOS: Go to System Settings > Privacy > Full Disk Access > Add Terminal.")
    print("   On Windows/Linux: Run as administrator or check folder permissions.")
    exit()
except Exception as e:
    print(f"❌ Error creating main folder: {e}")
    exit()

# 2. Create Year Folders (one for each year from START_YEAR to END_YEAR)
for year in range(START_YEAR, END_YEAR + 1):
    year_folder = os.path.join(DEST_DIR, str(year))
    os.makedirs(year_folder, exist_ok=True)
    print(f"   Created: {year_folder}")

# 3. Create 'Unknown_Date' Folder for files where date cannot be determined
unknown_folder = os.path.join(DEST_DIR, "Unknown_Date")
os.makedirs(unknown_folder, exist_ok=True)
print(f"   Created: {unknown_folder}")

print("\n🎉 Folder structure is ready!")
print("   You can now use the copy scripts to organize your photos.")