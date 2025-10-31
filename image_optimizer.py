#!/usr/bin/env python3
"""
Image Optimizer Script
Optimizes images from the 'images' folder, reduces size by at least 80%,
and creates a zip file with the optimized images.
"""

import os
import zipfile
import shutil
from pathlib import Path
from PIL import Image
import io
import argparse


def get_image_files(folder_path, recursive=False):
    """Get all image files from the specified folder."""
    image_extensions = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp', '.tiff', '.tif'}
    image_files = []
    
    folder = Path(folder_path)
    if not folder.exists():
        raise FileNotFoundError(f"Images folder '{folder_path}' not found!")
    
    if recursive:
        # Recursively find all image files
        for file in folder.rglob('*'):
            if file.is_file() and file.suffix.lower() in image_extensions:
                image_files.append(file)
    else:
        # Only top-level files
        for file in folder.iterdir():
            if file.is_file() and file.suffix.lower() in image_extensions:
                image_files.append(file)
    
    return image_files


def find_subfolders(parent_folder):
    """Find all subfolders in the parent folder."""
    parent = Path(parent_folder)
    if not parent.exists():
        return []
    
    subfolders = [item for item in parent.iterdir() if item.is_dir()]
    return subfolders


def optimize_image(input_path, output_format='WEBP', quality=85, max_dimension=None):
    """
    Optimize an image to reduce file size while maintaining high quality.
    
    Args:
        input_path: Path to the input image
        output_format: Output format ('WEBP', 'JPEG', 'PNG')
        quality: Quality setting (1-100, higher is better quality)
        max_dimension: Maximum width or height (None to keep original size)
    
    Returns:
        Optimized image as bytes
    """
    with Image.open(input_path) as img:
        # Convert RGBA to RGB if saving as JPEG
        if output_format == 'JPEG' and img.mode in ('RGBA', 'LA', 'P'):
            # Create white background for transparency
            background = Image.new('RGB', img.size, (255, 255, 255))
            if img.mode == 'P':
                img = img.convert('RGBA')
            background.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
            img = background
        elif img.mode != 'RGB':
            img = img.convert('RGB')
        
        # Resize if max_dimension is specified and image is larger
        if max_dimension:
            width, height = img.size
            if width > max_dimension or height > max_dimension:
                img.thumbnail((max_dimension, max_dimension), Image.Resampling.LANCZOS)
        
        # Optimize and save to bytes
        output = io.BytesIO()
        
        save_kwargs = {
            'format': output_format,
            'optimize': True,
        }
        
        if output_format == 'JPEG':
            save_kwargs['quality'] = quality
            save_kwargs['progressive'] = True
            save_kwargs['mojibake'] = False
        elif output_format == 'WEBP':
            save_kwargs['quality'] = quality
            save_kwargs['method'] = 6  # Best compression method
        elif output_format == 'PNG':
            save_kwargs['optimize'] = True
            save_kwargs['compress_level'] = 9
        
        img.save(output, **save_kwargs)
        output.seek(0)
        return output.getvalue()


def optimize_images_folder(input_folder, output_folder='optimized_images', 
                          target_reduction=0.80, quality_start=85, recursive=False):
    """
    Optimize all images in the input folder.
    
    Args:
        input_folder: Path to folder containing images
        output_folder: Path to folder for optimized images
        target_reduction: Target size reduction (0.80 = 80%)
        quality_start: Starting quality level for optimization
        recursive: Whether to search recursively in subfolders
    """
    image_files = get_image_files(input_folder, recursive=recursive)
    
    if not image_files:
        print("No image files found in the images folder!")
        return None
    
    print(f"Found {len(image_files)} image(s) to optimize...")
    
    # Create output folder
    output_path = Path(output_folder)
    output_path.mkdir(exist_ok=True)
    
    optimized_files = []
    total_original_size = 0
    total_optimized_size = 0
    
    for img_file in image_files:
        print(f"Processing: {img_file.name}...")
        
        original_size = img_file.stat().st_size
        total_original_size += original_size
        
        # Try WebP first (best compression)
        quality = quality_start
        max_dimension = None
        best_result = None
        best_size = float('inf')
        best_format = 'WEBP'
        
        # Try different strategies to achieve target reduction
        strategies = [
            ('WEBP', 85, None),  # WebP with high quality, no resize
            ('WEBP', 80, None),  # WebP with slightly lower quality
            ('WEBP', 75, None),  # WebP with medium quality
            ('WEBP', 70, 2048),  # WebP with resize to 2048px
            ('WEBP', 65, 1920),  # WebP with resize to 1920px
        ]
        
        for fmt, q, max_dim in strategies:
            try:
                optimized_data = optimize_image(img_file, output_format=fmt, 
                                               quality=q, max_dimension=max_dim)
                optimized_size = len(optimized_data)
                reduction = 1 - (optimized_size / original_size)
                
                # If we achieved target reduction or better, use this
                if reduction >= target_reduction or optimized_size < best_size:
                    if optimized_size < best_size:
                        best_result = optimized_data
                        best_size = optimized_size
                        best_format = fmt
                        best_quality = q
                        best_dim = max_dim
                
                # If we achieved target, stop trying
                if reduction >= target_reduction:
                    break
            except Exception as e:
                print(f"  Warning: Error with {fmt} format: {e}")
                continue
        
        if best_result is None:
            # Fallback to JPEG if WebP fails
            print(f"  Warning: Could not optimize {img_file.name} with WebP, trying JPEG...")
            best_result = optimize_image(img_file, output_format='JPEG', 
                                       quality=75, max_dimension=1920)
            best_size = len(best_result)
            best_format = 'JPEG'
        
        # Save optimized image
        output_file = output_path / f"{img_file.stem}.{best_format.lower()}"
        with open(output_file, 'wb') as f:
            f.write(best_result)
        
        optimized_files.append(output_file)
        total_optimized_size += best_size
        
        reduction = 1 - (best_size / original_size)
        print(f"  ✓ Reduced from {original_size / 1024:.2f} KB to {best_size / 1024:.2f} KB "
              f"({reduction * 100:.1f}% reduction)")
    
    total_reduction = 1 - (total_optimized_size / total_original_size)
    print(f"\nTotal reduction: {total_original_size / 1024 / 1024:.2f} MB → "
          f"{total_optimized_size / 1024 / 1024:.2f} MB ({total_reduction * 100:.1f}% reduction)")
    
    return optimized_files


def create_zip_file(files, zip_filename='optimized_images.zip'):
    """Create a zip file containing the optimized images."""
    print(f"\nCreating zip file: {zip_filename}...")
    
    with zipfile.ZipFile(zip_filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for file in files:
            zipf.write(file, file.name)
            print(f"  ✓ Added {file.name}")
    
    zip_size = Path(zip_filename).stat().st_size
    print(f"✓ Zip file created: {zip_filename} ({zip_size / 1024 / 1024:.2f} MB)")


def delete_folder(folder_path):
    """Delete a folder and all its contents."""
    folder = Path(folder_path)
    if folder.exists() and folder.is_dir():
        try:
            shutil.rmtree(folder)
            print(f"✓ Deleted folder: {folder}")
            return True
        except Exception as e:
            print(f"✗ Error deleting folder {folder}: {e}")
            return False
    return False


def main():
    parser = argparse.ArgumentParser(description='Optimize images and create zip file')
    parser.add_argument('--input', '-i', default='images', 
                       help='Input folder containing images or subfolder name (default: images)')
    parser.add_argument('--output-folder', '-o', default='optimized_images',
                       help='Output folder for optimized images (default: optimized_images)')
    parser.add_argument('--zip', '-z', default=None,
                       help='Output zip filename (default: auto-generated from folder name)')
    parser.add_argument('--target-reduction', '-t', type=float, default=0.80,
                       help='Target size reduction (default: 0.80 = 80%%)')
    parser.add_argument('--quality', '-q', type=int, default=85,
                       help='Starting quality level (default: 85)')
    parser.add_argument('--no-delete', action='store_true',
                       help='Do not delete the source folder after processing')
    
    args = parser.parse_args()
    
    try:
        input_path = Path(args.input)
        source_folder_to_delete = None
        
        # Check if input is a direct path or a folder name inside 'images'
        if input_path.exists() and input_path.is_dir():
            # Direct path provided
            processing_folder = input_path
        else:
            # Check if it's a subfolder inside 'images'
            images_folder = Path('images')
            potential_subfolder = images_folder / args.input
            
            if potential_subfolder.exists() and potential_subfolder.is_dir():
                processing_folder = potential_subfolder
                source_folder_to_delete = potential_subfolder
            elif images_folder.exists():
                # Check for subfolders in images folder
                subfolders = find_subfolders(images_folder)
                if len(subfolders) == 1:
                    # Auto-detect the only subfolder
                    processing_folder = subfolders[0]
                    source_folder_to_delete = subfolders[0]
                    print(f"Auto-detected subfolder: {processing_folder.name}")
                elif len(subfolders) > 1:
                    print(f"Found {len(subfolders)} subfolders in 'images':")
                    for sf in subfolders:
                        print(f"  - {sf.name}")
                    print("\nPlease specify which folder to process using --input <folder_name>")
                    return 1
                else:
                    # Fall back to images folder itself
                    processing_folder = images_folder
            else:
                raise FileNotFoundError(f"Neither '{input_path}' nor 'images' folder found!")
        
        # Generate zip filename if not provided
        if args.zip is None:
            folder_name = processing_folder.name
            args.zip = f"{folder_name}_optimized.zip"
        
        print(f"Processing folder: {processing_folder}")
        print(f"Output zip: {args.zip}\n")
        
        # Optimize images
        optimized_files = optimize_images_folder(
            str(processing_folder),
            args.output_folder,
            args.target_reduction,
            args.quality,
            recursive=True  # Search recursively in case there are nested folders
        )
        
        if optimized_files:
            # Create zip file
            create_zip_file(optimized_files, args.zip)
            print(f"\n✓ All done! Optimized images are in '{args.output_folder}' and '{args.zip}'")
            
            # Delete source folder if specified and processing was successful
            if source_folder_to_delete and not args.no_delete:
                print(f"\nDeleting source folder: {source_folder_to_delete}...")
                delete_folder(source_folder_to_delete)
        else:
            print("No images were optimized.")
            return 1
    
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0


if __name__ == '__main__':
    exit(main())

