import os
import shutil
import time
from datetime import datetime

# --- CONFIGURATION ---
# Path to the Unknown_Date folder containing files without dates in filenames
SOURCE_DIR = "/path/to/your/photo/backup/Unknown_Date"  # CHANGE THIS TO YOUR UNKNOWN FOLDER

# Path to the main backup directory (where the year folders are)
TARGET_ROOT = "/path/to/your/photo/backup"  # CHANGE THIS TO YOUR BACKUP ROOT

# Allowed file extensions for photos and videos
VALID_EXTS = {
    '.jpg', '.jpeg', '.png', '.heic', '.webp',       
    '.mov', '.mp4', '.avi', '.m4v', '.3gp', '.mkv', '.gif'   
}

# --- STATS ---
files_moved = 0
files_skipped = 0
stats_per_year = {}

def get_unique_path(dest_folder, filename):
    """ 
    Generates a unique file path to prevent overwriting existing files.
    If filename already exists, appends "_fixed_1", "_fixed_2", etc.
    """
    name, ext = os.path.splitext(filename)
    counter = 1
    dest_path = os.path.join(dest_folder, filename)
    while os.path.exists(dest_path):
        dest_path = os.path.join(dest_folder, f"{name}_fixed_{counter}{ext}")
        counter += 1
    return dest_path

# --- START ---
print(f"🚀 STARTING UNKNOWN FOLDER ORGANIZATION...")
print(f"   Source (Unknown files): {SOURCE_DIR}")
print(f"   Target (Year folders):  {TARGET_ROOT}")

if not os.path.exists(SOURCE_DIR):
    print("❌ ERROR: Source directory (Unknown_Date) not found.")
    print("   Make sure you've run one of the copy scripts first and have unknown files.")
    exit()

if not os.path.exists(TARGET_ROOT):
    print("❌ ERROR: Target directory not found. Please check TARGET_ROOT path.")
    exit()

print("-" * 60)

# Process each file in the Unknown_Date folder
for filename in os.listdir(SOURCE_DIR):
    # Skip hidden files
    if filename.startswith('.'): continue
    
    src_path = os.path.join(SOURCE_DIR, filename)
    
    # Skip folders (if any exist)
    if os.path.isdir(src_path): continue

    # Check if file extension is allowed
    ext = os.path.splitext(filename)[1].lower()
    if ext not in VALID_EXTS:
        continue

    # 1. Get the file's modification date from the filesystem
    try:
        timestamp = os.path.getmtime(src_path)
        date_obj = datetime.fromtimestamp(timestamp)
        year = date_obj.year
    except Exception as e:
        print(f"❌ Could not read modification date for {filename}: {e}")
        files_skipped += 1
        continue

    # 2. Check if the year is within our expected range (2010 - 2026)
    if 2010 <= year <= 2026:
        dest_folder = os.path.join(TARGET_ROOT, str(year))
        
        # Ensure the year folder exists (should already exist from create_folders.py)
        os.makedirs(dest_folder, exist_ok=True)
        
        # 3. Move the file to the appropriate year folder
        final_path = get_unique_path(dest_folder, filename)
        
        try:
            shutil.move(src_path, final_path)
            
            files_moved += 1
            stats_per_year[year] = stats_per_year.get(year, 0) + 1
            
            # Progress indicator every 50 files
            if files_moved % 50 == 0:
                print(f"   ...Moved {files_moved} files (Latest: {year})")
                
        except Exception as e:
            print(f"❌ Error moving {filename}: {e}")
            files_skipped += 1
    else:
        # If modification date is outside our range, leave it in Unknown_Date
        files_skipped += 1
        # Uncomment below to see which files are being skipped
        # print(f"⚠️ Skipped {filename}: Year {year} is out of range")

# --- REPORT ---
print("\n" + "="*60)
print("📊 UNKNOWN FOLDER ORGANIZATION REPORT")
print("="*60)
print(f"✅ Total files moved to year folders: {files_moved}")
print(f"⚠️  Files remaining in Unknown_Date: {files_skipped}")
print("-" * 60)
print("🗓  Files organized into years:")
for year in sorted(stats_per_year.keys()):
    print(f"   📂 {year}: {stats_per_year[year]} files")
print("="*60)