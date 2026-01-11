import os
import shutil
import re
import time
from datetime import datetime
from collections import defaultdict

# --- CONFIGURATION ---
# Set the source directory containing your photos to organize
# This can be a single folder or a directory with subfolders
SOURCE_DIR = "/path/to/your/source/photos"  # CHANGE THIS TO YOUR SOURCE FOLDER

# Set the destination directory (should be the same as used in create_folders.py)
DEST_DIR = "/path/to/your/photo/backup"  # CHANGE THIS TO YOUR BACKUP ROOT

# Allowed file extensions for photos and videos
VALID_EXTS = {
    '.jpg', '.jpeg', '.png', '.heic', '.webp',       
    '.mov', '.mp4', '.avi', '.m4v', '.3gp', '.mkv'   
}

# Regex patterns to extract dates from filenames
# Pattern 1: Matches dates like "2019-02-16", "2019.02.16", "2019_02_16"
# Pattern 2: Matches dates like "20180528" (continuous digits)
DATE_PATTERNS = [
    re.compile(r'(20\d{2})[-:._](\d{2})[-:._](\d{2})'), 
    re.compile(r'(20\d{2})(\d{2})(\d{2})'),             
]

# --- STATS ---
stats_per_year = defaultdict(int)
stats_unsure = 0   # Count for Unknown_Date
files_copied = 0
files_skipped = 0
start_time = time.time()

def parse_filename_date(filename):
    """
    Scans filename for year/month/day using regex patterns.
    Handles formats like MVIMG_2022..., VID_2022..., 2018-05...
    Returns a datetime object if a valid date is found, None otherwise.
    """
    for pattern in DATE_PATTERNS:
        match = pattern.search(filename)
        if match:
            try:
                y, m, d = map(int, match.groups())
                # Sanity check: Year must be between 2010 and 2026
                if 2010 <= y <= 2026: 
                    return datetime(y, m, d, 12, 0, 0)
            except ValueError: 
                continue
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
print(f"🚀 STARTING PHOTO ORGANIZATION...")
print(f"   Source: {SOURCE_DIR}")
print(f"   Target: {DEST_DIR}")

if not os.path.exists(SOURCE_DIR):
    print("❌ ERROR: Source directory not found. Please check the SOURCE_DIR path.")
    exit()

if not os.path.exists(DEST_DIR):
    print("❌ ERROR: Destination directory not found. Please run create_folders.py first.")
    exit()

print("-" * 60)

# Walk through all files in source directory (including subfolders)
for root, _, files in os.walk(SOURCE_DIR):
    for file in files:
        # Skip hidden files (starting with .)
        if file.startswith('.'): continue
        
        # Check if file extension is allowed
        ext = os.path.splitext(file)[1].lower()
        if ext not in VALID_EXTS:
            continue
        
        src_full_path = os.path.join(root, file)
        
        # 1. Try to extract date from filename
        date_obj = parse_filename_date(file)

        # 2. Determine destination folder based on extracted date
        if date_obj:
            # Date found -> move to corresponding year folder
            year_str = str(date_obj.year)
            dest_folder = os.path.join(DEST_DIR, year_str)
            stats_per_year[year_str] += 1
        else:
            # No date found -> move to Unknown_Date folder
            dest_folder = os.path.join(DEST_DIR, "Unknown_Date")
            stats_unsure += 1
            
            # Try to get system modification date for metadata (doesn't affect folder choice)
            try:
                ts = os.path.getmtime(src_full_path)
                date_obj = datetime.fromtimestamp(ts)
            except: pass

        # 3. Copy file to destination with unique name if needed
        final_path = get_unique_path(dest_folder, file)
        
        try:
            shutil.copy2(src_full_path, final_path)
            
            # Set file timestamp to extracted date (if available)
            if date_obj: 
                ts = date_obj.timestamp()
                os.utime(final_path, (ts, ts))
            
            files_copied += 1
            
            # Progress indicator every 100 files
            if files_copied % 100 == 0:
                print(f"   ...Copied {files_copied} files")
                
        except Exception as e:
            print(f"❌ Error copying {file}: {e}")
            files_skipped += 1

# --- FINAL REPORT ---
end_time = time.time()
duration = end_time - start_time

print("\n" + "="*60)
print("📊 PHOTO ORGANIZATION REPORT")
print("="*60)
print(f"⏱  Time taken: {duration:.2f} seconds")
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