from PIL import Image
from pathlib import Path
import json
from transformers import AutoTokenizer, AutoProcessor, AutoModelForImageTextToText

model_path = "nanonets/Nanonets-OCR-s"

model = AutoModelForImageTextToText.from_pretrained(
    model_path, 
    dtype="auto", 
    device_map="auto"
)
model.eval()

tokenizer = AutoTokenizer.from_pretrained(model_path)
processor = AutoProcessor.from_pretrained(model_path)


def ocr_page_with_nanonets_s(image_path, model, processor, max_new_tokens=4096):
    prompt = """
    You are an OCR and document-understanding assistant specialized in extracting user identity information from Bangladeshi National ID cards.

A Bangladeshi NID card may be of two types:
- Smart NID Card: plastic card with chip, bilingual (Bangla + English).
- Old NID Card: laminated paper card, bilingual (Bangla + English).

Both contain text in Bangla and English. You must correctly interpret both languages and return clean, structured data for eKYC verification.

Your tasks:
1. Detect which type of card it is — Smart or Old.
2. Accurately read all visible fields in both Bangla and English.
3. Clean up OCR noise (remove unwanted symbols, partial text, duplicates).
4. Normalize all fields (consistent date format, proper capitalization, digit formats).
5. Output structured JSON containing the following fields:

{
  "name_en": "",
  "name_bn": "",
  "father_name_bn": "",
  "mother_name_bn": "",
  "nid_number": "",
  "date_of_birth": "",
}

Rules:
- Always maintain the consistency of the data and provide actual origin text that found in the given image.
- Do not hallucinate or guess any value not visible in the image.
- If a field is missing or unreadable, leave it as an empty string ("").
- Detect language automatically; preserve Bangla text exactly as it appears.
- Use YYYY-MM-DD format for dates.
- Convert Bangla digits in NID numbers or dates to English digits.
- Remove labels like “Name”, “Father’s Name” from the extracted text — only include the values.

    """
    image = Image.open(image_path)
    messages = [
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": [
            {"type": "image", "image": f"file://{image_path}"},
            {"type": "text", "text": prompt},
        ]},
    ]
    text = processor.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    inputs = processor(text=[text], images=[image], padding=True, return_tensors="pt")
    inputs = inputs.to(model.device)
    
    output_ids = model.generate(**inputs, max_new_tokens=max_new_tokens, do_sample=False)
    generated_ids = [output_ids[len(input_ids):] for input_ids, output_ids in zip(inputs.input_ids, output_ids)]
    
    output_text = processor.batch_decode(generated_ids, skip_special_tokens=True, clean_up_tokenization_spaces=True)
    return output_text[0]

sample_images_dir = Path(__file__).parent / "sample_images"
image_extensions = {".png", ".jpg", ".jpeg"}
results = {}
for image_path in sample_images_dir.iterdir():
    if image_path.suffix.lower() in image_extensions:
        result = ocr_page_with_nanonets_s(str(image_path), model, processor, max_new_tokens=15000)
        results[image_path.name] = result

with open("results.json", "w") as f:
    json.dump(results, f, indent=4)
