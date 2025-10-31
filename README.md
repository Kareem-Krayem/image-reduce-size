# Image Size Reducer

A Python script that optimizes images from a subfolder inside the `images` folder, reduces their file size by at least 80% while maintaining high quality, and packages them into a zip file. After successful optimization, the source subfolder is automatically deleted.

## Features

- **High-quality compression**: Uses WebP format (with JPEG fallback) for optimal compression
- **80%+ size reduction**: Automatically adjusts quality and dimensions to achieve target reduction
- **Batch processing**: Processes all images in a folder at once
- **Smart optimization**: Tries multiple strategies to balance quality and file size
- **Progress tracking**: Shows detailed progress and statistics
- **Auto-cleanup**: Automatically deletes the source folder after successful optimization

## Installation

1. Install the required packages:
```bash
pip3 install -r requirements.txt
```

Or if you have pip:
```bash
pip install -r requirements.txt
```

## Usage

### Basic Usage

1. Create a subfolder inside the `images` folder (e.g., `images/my_photos/`)
2. Place your images in that subfolder
3. Run the script:
```bash
python3 image_optimizer.py
```

Or if you have python:
```bash
python image_optimizer.py
```

**What happens:**
- If there's only one subfolder in `images/`, it will be auto-detected and processed
- If there are multiple subfolders, specify which one to process: `python3 image_optimizer.py --input my_photos`
- The script will:
  - Read all images from the subfolder (recursively)
  - Optimize them and save to `optimized_images` folder
  - Create a zip file (e.g., `my_photos_optimized.zip`)
  - **Automatically delete the source subfolder** after successful processing

### Advanced Usage

```bash
# Process a specific subfolder inside images/
python3 image_optimizer.py --input my_photos

# Specify custom output folder and zip name
python3 image_optimizer.py --input my_photos --output-folder my_optimized --zip my_photos.zip

# Adjust target reduction (default is 80%)
python3 image_optimizer.py --target-reduction 0.85  # 85% reduction

# Set starting quality level
python3 image_optimizer.py --quality 90

# Keep the source folder (don't delete after processing)
python3 image_optimizer.py --no-delete
```

### Command-line Options

- `--input` / `-i`: Subfolder name inside `images/` folder, or full path to folder (default: auto-detect if only one subfolder exists)
- `--output-folder` / `-o`: Output folder for optimized images (default: `optimized_images`)
- `--zip` / `-z`: Output zip filename (default: auto-generated as `{folder_name}_optimized.zip`)
- `--target-reduction` / `-t`: Target size reduction as decimal (default: `0.80` for 80%)
- `--quality` / `-q`: Starting quality level 1-100 (default: `85`)
- `--no-delete`: Keep the source folder after processing (default: deletes source folder)

## Supported Image Formats

Input formats: JPG, JPEG, PNG, GIF, BMP, WebP, TIFF
Output format: WebP (with JPEG fallback if needed)

## How It Works

The script:
1. Looks for subfolders inside the `images` folder
2. Auto-detects the subfolder if only one exists, or you can specify it with `--input`
3. Recursively scans the subfolder for all image files
4. For each image, tries multiple optimization strategies:
   - WebP format with different quality levels
   - Optional resizing for very large images
   - Falls back to JPEG if WebP isn't suitable
5. Achieves at least 80% size reduction while maintaining visual quality
6. Creates a zip file containing all optimized images (named after the source folder)
7. **Automatically deletes the source subfolder** after successful processing (unless `--no-delete` is used)

## Requirements

- Python 3.7+
- Pillow (PIL) library

