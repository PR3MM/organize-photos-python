# Photo Organizer Scripts

A collection of Python scripts to automatically organize your photo and video collection into year-based folders.

## Overview

These scripts help you organize large collections of photos and videos by automatically detecting dates in filenames and sorting them into folders by year. They handle duplicates safely and preserve file metadata.

## Scripts Overview

### 1. `create_folders.py`
**When to use:** Run this first, before organizing any photos.

**What it does:**
- Creates a folder structure with one folder for each year (2010-2026)
- Creates an "Unknown_Date" folder for files where dates can't be determined
- Only needs to be run once to set up your backup structure

**Usage:**
```bash
python create_folders.py
```

**Configuration:** Edit the `DEST_DIR` variable to point to where you want your organized photos stored.

---

### 2. `copy_photos.py`
**When to use:** For organizing photos from a single folder or flat directory structure.

**What it does:**
- Scans a source folder (and its subfolders) for photos/videos
- Extracts dates from filenames using regex patterns
- Copies files to appropriate year folders based on filename dates
- Files without recognizable dates go to "Unknown_Date"
- Preserves file metadata and timestamps
- Handles duplicates by adding counters to filenames

**Usage:**
```bash
python copy_photos.py
```

**Configuration:**
- Set `SOURCE_DIR` to your source photos folder
- Set `DEST_DIR` to your backup root (same as in create_folders.py)

**Supported filename formats:**
- `IMG_20190528.jpg`
- `2019-05-28_photo.jpg`
- `VID_20221101.mp4`
- `photo.2018.12.25.png`

---

### 3. `copy_deep_dive.py`
**When to use:** For organizing photos from complex folder structures with many subfolders (like Google Photos exports).

**What it does:**
- Recursively scans all subfolders in the source directory
- Extracts dates from filenames (same patterns as copy_photos.py)
- Copies files to year folders based on filename dates
- Can skip certain folders (like "Bin" or "Trash")
- Provides detailed progress reports including folders scanned

**Usage:**
```bash
python copy_deep_dive.py
```

**Configuration:**
- Set `SOURCE_DIR` to your source root folder (with many subfolders)
- Set `DEST_DIR` to your backup root

**Use case:** Perfect for organizing exported Google Photos, iCloud backups, or any deeply nested photo collection.

---

### 4. `fix_unknown_folder.py`
**When to use:** After running copy_photos.py or copy_deep_dive.py, to organize files that couldn't be dated from filenames.

**What it does:**
- Processes files in the "Unknown_Date" folder
- Uses file modification dates to determine the year
- Moves files to appropriate year folders
- Only moves files with modification dates between 2010-2026

**Usage:**
```bash
python fix_unknown_folder.py
```

**Configuration:**
- Set `SOURCE_DIR` to your "Unknown_Date" folder
- Set `TARGET_ROOT` to your backup root

**Note:** This script MOVES files (not copies), so make sure you have backups!

---

## Typical Workflow

1. **Setup:** Run `create_folders.py` to create your folder structure
2. **Organize:** Choose based on your source:
   - Simple folder: Use `copy_photos.py`
   - Complex/deep folders: Use `copy_deep_dive.py`
3. **Fix unknowns:** Run `fix_unknown_folder.py` to organize remaining files

## Supported File Types

- **Photos:** .jpg, .jpeg, .png, .heic, .webp, .gif
- **Videos:** .mov, .mp4, .avi, .m4v, .3gp, .mkv

## Requirements

- Python 3.x
- Standard library modules (os, shutil, re, time, datetime, collections)

## Safety Features

- **No overwrites:** Automatically handles duplicate filenames
- **Preserves metadata:** Copies file timestamps and metadata
- **Progress reporting:** Shows progress for large collections
- **Error handling:** Continues processing even if some files fail
- **Validation:** Only processes supported file types

## Customization

All scripts have configuration sections at the top. Edit the path variables to match your setup:

- Change year ranges in `create_folders.py`
- Modify supported file extensions
- Adjust regex patterns for different date formats
- Customize duplicate naming schemes

## Troubleshooting

- **Permission errors:** Run with appropriate permissions or as administrator
- **Path not found:** Double-check your configured paths
- **No files processed:** Verify file extensions are supported
- **Wrong dates:** Check filename formats match the regex patterns

## License

Feel free to use and modify these scripts for your personal photo organization needs.