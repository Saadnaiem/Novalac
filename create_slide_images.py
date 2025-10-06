import os
from PIL import Image

def create_combined_slide_images():
    """
    Combine multiple images from each slide into single slide images
    """
    # Check available images
    image_files = [f for f in os.listdir('.') if f.startswith('nan_slide') and f.endswith('.png')]
    
    # Group images by slide number
    slides = {}
    for img_file in image_files:
        # Extract slide number from filename (e.g., nan_slide1_img1.png -> 1)
        parts = img_file.split('_')
        slide_num = int(parts[1].replace('slide', ''))
        
        if slide_num not in slides:
            slides[slide_num] = []
        slides[slide_num].append(img_file)
    
    print(f"Found images for {len(slides)} slides")
    
    # For each slide, if there are multiple images, we'll use the largest one
    # or combine them if needed
    final_slides = {}
    
    for slide_num in sorted(slides.keys()):
        images = slides[slide_num]
        print(f"Slide {slide_num}: {len(images)} images")
        
        if len(images) == 1:
            # Single image, use as is
            final_slides[slide_num] = images[0]
        else:
            # Multiple images, find the largest one (likely the main chart/content)
            largest_img = None
            largest_size = 0
            
            for img_file in images:
                try:
                    with Image.open(img_file) as img:
                        size = img.width * img.height
                        if size > largest_size:
                            largest_size = size
                            largest_img = img_file
                except Exception as e:
                    print(f"Error reading {img_file}: {e}")
            
            if largest_img:
                # Copy the largest image as the main slide image
                main_slide_name = f"nan_slide_{slide_num}.png"
                
                # Copy the largest image
                with Image.open(largest_img) as img:
                    img.save(main_slide_name)
                
                final_slides[slide_num] = main_slide_name
                print(f"  Created {main_slide_name} from {largest_img}")
    
    return final_slides

if __name__ == "__main__":
    final_slides = create_combined_slide_images()
    
    print(f"\nCreated {len(final_slides)} main slide images:")
    for slide_num in sorted(final_slides.keys()):
        print(f"  Slide {slide_num}: {final_slides[slide_num]}")