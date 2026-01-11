import os
import shutil
import re
import time
from datetime import datetime
from collections import defaultdict

# --- CONFIGURATION ---
# Set the source directory containing your photos (can have many subfolders)
# This script will recursively scan all subfolders
SOURCE_DIR = "/path/to/your/source/photos"  # CHANGE THIS TO YOUR SOURCE ROOT

# Set the destination directory (should be the same as used in create_folders.py)
DEST_DIR = "/path/to/your/photo/backup"  # CHANGE THIS TO YOUR BACKUP ROOT

# Allowed file extensions for photos and videos
VALID_EXTS = {
    '.jpg', '.jpeg', '.png', '.heic', '.webp',       
    '.mov', '.mp4', '.avi', '.m4v', '.3gp', '.mkv', '.gif'   
}

# Regex patterns to extract dates from filenames
# Pattern 1: Matches dates like "2019-02-16", "2019.02.16", "2019_02_16"
# Pattern 2: Matches dates like "20180528" (continuous digits)
DATE_PATTERNS = [
    re.compile(r'(20\d{2})[-:._](\d{2})[-:._](\d{2})'), # Matches 2019-02-16
    re.compile(r'(20\d{2})(\d{2})(\d{2})'),             # Matches 20180528
]

# --- STATS ---
stats_per_year = defaultdict(int)
stats_unsure = 0  
files_copied = 0
files_skipped = 0
total_folders_scanned = 0
start_time = time.time()

def parse_filename_date(filename):
    """ 
    Look for a valid date (year 2010-2026) in the filename using regex patterns.
    Returns a datetime object if found, None otherwise.
    """
    for pattern in DATE_PATTERNS:
        match = pattern.search(filename)
        if match:
            try:
                y, m, d = map(int, match.groups())
                if 2010 <= y <= 2026: return datetime(y, m, d, 12, 0, 0)
            except ValueError: continue
    return None

def get_unique_path(dest_folder, filename):
    """ 
    Generates a unique file path to prevent overwriting existing files.
    If filename already exists, appends a counter like "file_1.jpg".
    """
    name, ext = os.path.splitext(filename)
    counter = 1
    dest_path = os.path.join(dest_folder, filename)
    while os.path.exists(dest_path):
        dest_path = os.path.join(dest_folder, f"{name}_{counter}{ext}")
        counter += 1
    return dest_path

# --- START ---
print(f"🚀 STARTING DEEP RECURSIVE PHOTO ORGANIZATION...")
print(f"   Source Root: {SOURCE_DIR}")
print(f"   Target:      {DEST_DIR}")

if not os.path.exists(SOURCE_DIR):
    print("❌ ERROR: Source directory not found. Please check the SOURCE_DIR path.")
    exit()

if not os.path.exists(DEST_DIR):
    print("❌ ERROR: Destination directory not found. Please run create_folders.py first.")
    exit()

print("-" * 60)

# Recursively walk through all subfolders in the source directory
for root, dirs, files in os.walk(SOURCE_DIR):
    total_folders_scanned += 1
    
    # Optional: Skip certain folders like "Bin" or "Trash" if you don't want to include them
    if "Bin" in root or "Failed Videos" in root:
        continue

    # Show progress for folders (uncomment if you want to see every folder name)
    current_folder = os.path.basename(root)
    # print(f"📂 Scanning: {current_folder}")

    for file in files:
        # Skip hidden files
        if file.startswith('.'): continue
        
        # Check file extension
        ext = os.path.splitext(file)[1].lower()
        if ext not in VALID_EXTS:
            continue
        
        src_full_path = os.path.join(root, file)
        
        # 1. Try to extract date from filename
        date_obj = parse_filename_date(file)

        # 2. Determine destination folder
        if date_obj:
            year_str = str(date_obj.year)
            dest_folder = os.path.join(DEST_DIR, year_str)
            stats_per_year[year_str] += 1
        else:
            # No date found in filename -> Unknown_Date folder
            dest_folder = os.path.join(DEST_DIR, "Unknown_Date")
            stats_unsure += 1
            # Try to get system modification date for metadata
            try:
                ts = os.path.getmtime(src_full_path)
                date_obj = datetime.fromtimestamp(ts)
            except: pass

        # 3. Copy file safely (with unique naming if needed)
        final_path = get_unique_path(dest_folder, file)
        
        try:
            shutil.copy2(src_full_path, final_path)
            
            # Set file timestamp to extracted date if available
            if date_obj: 
                ts = date_obj.timestamp()
                os.utime(final_path, (ts, ts))
            
            files_copied += 1
            # Progress indicator every 100 files
            if files_copied % 100 == 0:
                print(f"   ...Copied {files_copied} files (Currently scanning: {current_folder})")
                
        except Exception as e:
            print(f"❌ Error copying {file}: {e}")
            files_skipped += 1

# --- FINAL REPORT ---
end_time = time.time()
duration = end_time - start_time

print("\n" + "="*60)
print("📊 DEEP RECURSIVE ORGANIZATION REPORT")
print("="*60)
print(f"⏱  Time taken: {duration:.2f} seconds")
print(f"📂 Total sub-folders scanned: {total_folders_scanned}")
print(f"📄 Total files processed: {files_copied + files_skipped}")
print(f"✅ Files successfully copied: {files_copied}")
if files_skipped > 0:
    print(f"❌ Files skipped due to errors: {files_skipped}")
print("-" * 60)
print(f"⚠️  Files moved to Unknown_Date (no date in filename): {stats_unsure}")
if stats_unsure > 0:
    print("    (You can use fix_unknown_folder.py to organize these later)")
print("-" * 60)
print("🗓  Files organized by year:")
for year in sorted(stats_per_year.keys()):
    print(f"   📂 {year}: {stats_per_year[year]} files")
print("="*60)