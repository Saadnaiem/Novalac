import json
import sys
from pathlib import Path

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE


def export_ppt_images(ppt_path: Path, output_dir: Path) -> list[dict]:
    output_dir.mkdir(parents=True, exist_ok=True)

    presentation = Presentation(ppt_path)
    slides_payload: list[dict] = []
    image_counters: dict[int, int] = {}

    def next_filename(slide_idx: int, ext: str) -> str:
        count = image_counters.get(slide_idx, 0) + 1
        image_counters[slide_idx] = count
        sanitized_ext = (ext or "png").lstrip('.')
        return f"slide{slide_idx:02d}_img{count}.{sanitized_ext}"

    def handle_shape(shape, slide_idx: int, collector: list[dict]) -> None:
        shape_type = shape.shape_type

        if shape_type == MSO_SHAPE_TYPE.GROUP:
            for sub_shape in shape.shapes:
                handle_shape(sub_shape, slide_idx, collector)
            return

        if shape_type == MSO_SHAPE_TYPE.PICTURE:
            image = shape.image
            filename = next_filename(slide_idx, image.ext)
            destination = output_dir / filename
            with open(destination, "wb") as fp:
                fp.write(image.blob)
            collector.append({"type": "image", "src": str(destination.relative_to(output_dir.parent))})
            return

        if getattr(shape, "has_text_frame", False) and shape.has_text_frame:
            paragraphs = []
            for paragraph in shape.text_frame.paragraphs:
                text = "".join(run.text for run in paragraph.runs).strip()
                if text:
                    paragraphs.append({"text": text, "level": paragraph.level})
            if paragraphs:
                collector.append({"type": "text", "paragraphs": paragraphs})

    for slide_index, slide in enumerate(presentation.slides, start=1):
        items: list[dict] = []
        for shape in slide.shapes:
            handle_shape(shape, slide_index, items)
        slides_payload.append({"slide": slide_index, "items": items})

    return slides_payload


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: python extract_ppt_assets.py <presentation_path> [output_dir]", file=sys.stderr)
        sys.exit(1)

    ppt_path = Path(sys.argv[1]).resolve()
    if not ppt_path.exists():
        print(f"Presentation not found: {ppt_path}", file=sys.stderr)
        sys.exit(1)

    if len(sys.argv) >= 3:
        output_dir = Path(sys.argv[2]).resolve()
    else:
        output_dir = ppt_path.with_name(f"{ppt_path.stem}_assets")

    slides_payload = export_ppt_images(ppt_path, output_dir)

    json_path = ppt_path.with_name(f"{ppt_path.stem}_slides.json")
    with open(json_path, "w", encoding="utf-8") as fp:
        json.dump(slides_payload, fp, ensure_ascii=False, indent=2)

    print(json.dumps(slides_payload, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
