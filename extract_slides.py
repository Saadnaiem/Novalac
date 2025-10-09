import os
import sys
import re
from pathlib import Path
from pptx import Presentation
from PIL import Image
import io

def build_filename(prefix: str, slide_index: int, image_index: int, suffix: str = "png") -> str:
    safe_prefix = re.sub(r"[^a-zA-Z0-9_-]", "_", prefix.strip()) or "slide"
    return f"{safe_prefix}_slide{slide_index}_img{image_index}.{suffix}"


def extract_slides_from_pptx(pptx_path, output_dir, prefix=None):
    """
    Extract slides from PowerPoint file as images
    """
    try:
        # Load the presentation
        prs = Presentation(pptx_path)
        base_prefix = prefix or Path(pptx_path).stem
        
        print(f"Found {len(prs.slides)} slides in {pptx_path}")
        
        # Create output directory if it doesn't exist
        os.makedirs(output_dir, exist_ok=True)
        
        extracted_files = []
        
        # For each slide, we'll try to extract images and text
        for i, slide in enumerate(prs.slides, 1):
            slide_info = f"Slide {i}:"
            
            # Extract text content
            text_content = []
            for shape in slide.shapes:
                if hasattr(shape, "text") and shape.text.strip():
                    text_content.append(shape.text.strip())
            
            if text_content:
                slide_info += f" Text: {' | '.join(text_content[:3])}"  # Show first 3 text elements
            
            # Extract images from the slide
            image_count = 0
            for shape in slide.shapes:
                if shape.shape_type == 13:  # Picture type
                    try:
                        image = shape.image
                        image_bytes = image.blob
                        
                        # Save the image
                        filename = build_filename(base_prefix, i, image_count + 1)
                        filepath = os.path.join(output_dir, filename)
                        
                        # Convert to PIL Image and save as PNG
                        pil_image = Image.open(io.BytesIO(image_bytes))
                        pil_image.save(filepath, "PNG")
                        
                        extracted_files.append(filename)
                        image_count += 1
                        print(f"  Extracted image: {filename}")
                        
                    except Exception as e:
                        print(f"  Error extracting image from slide {i}: {e}")
            
            # If no images found, create a text-based representation
            if image_count == 0:
                print(f"  No images found in slide {i}")
                if text_content:
                    # Create a simple text image for slides without pictures
                    filename = f"{build_filename(base_prefix, i, 0, suffix='txt')}"
                    filepath = os.path.join(output_dir, filename)
                    with open(filepath, 'w', encoding='utf-8') as f:
                        f.write(f"Slide {i} Content:\n\n")
                        f.write('\n\n'.join(text_content))
                    print(f"  Created text file: {filename}")
            
            print(slide_info)
        
        return extracted_files

    except Exception as e:
        print(f"Error processing PowerPoint file: {e}")
        return []

if __name__ == "__main__":
    args = sys.argv[1:]
    pptx_file = args[0] if args else "Nan.pptx"
    output_directory = args[1] if len(args) > 1 else "."
    prefix = args[2] if len(args) > 2 else None

    if os.path.exists(pptx_file):
        print(f"Extracting slides from {pptx_file}...")
        extracted = extract_slides_from_pptx(pptx_file, output_directory, prefix)
        print(f"\nExtraction complete! Found {len(extracted)} image files.")

        if extracted:
            print("\nExtracted files:")
            for file in extracted:
                print(f"  - {file}")
        else:
            print("No images were extracted. The slides might contain only text or other content types.")
    else:
        print(f"PowerPoint file '{pptx_file}' not found!")