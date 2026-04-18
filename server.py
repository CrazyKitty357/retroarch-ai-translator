from flask import Flask, request, jsonify
from PIL import Image, ImageDraw, ImageFont
import base64
import io
import requests
import time
import json

app = Flask(__name__)

with open("config.json", "r") as f:
    config = json.load(f)

LLAMA_URL = config.get("LLAMA_URL")
LLAMA_MODEL = config.get("LLAMA_MODEL")
LLAMA_APIKEY = config.get("LLAMA_APIKEY")
PORT = config.get("PORT")
FONT_SIZE = config.get("FONT_SIZE")
DEBUG = config.get("DEBUG")

def get_font(size=24):
    try:
        return ImageFont.truetype("DejaVuSans.ttf", size)
    except:
        return ImageFont.load_default()

def pil_to_base64(img):
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode("utf-8")

def call_llama(image_b64, src="ja", tgt="en"):
    prompt = f"Read all text in this image (language: {src}) and translate it to {tgt}. Return ONLY the translated text."

    payload = {
        "model": LLAMA_MODEL,
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/png;base64,{image_b64}"
                        }
                    }
                ]
            }
        ],
        "temperature": 0.2
    }

    try:
        r = requests.post(LLAMA_URL, json=payload, timeout=30)
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"].strip()
    except Exception as e:
        print("LLAMA ERROR:", e)
        return ""

def create_overlay(base_image, text):
    overlay = Image.new("RGBA", base_image.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    if not text:
        return overlay

    font = get_font(FONT_SIZE)
    draw.rectangle([(5,5),(base_image.width-5,120)], fill=(0,0,0,180))
    draw.text((15,15), text, font=font, fill=(255,255,255,255))

    return overlay

@app.route("/", methods=["POST"])
def handle():
    start = time.time()

    body = request.get_json(force=True)
    img_b64 = body.get("image")
    if not img_b64:
        return jsonify({"image": ""}), 400

    if DEBUG == True:
        print("[DEBUG]: saving testimage to ./testimage.png...")
        with open("./testimage.png", "wb") as f:
            f.write(base64.b64decode(img_b64))
        print("[DEBUG]: Test image saved.")

    src = request.args.get("source_lang", body.get("source_lang", "ja"))
    tgt = request.args.get("target_lang", body.get("target_lang", "en"))

    if DEBUG == True:
        print(f"[DEBUG]: translating {src} to {tgt}")

    try:
        img = Image.open(io.BytesIO(base64.b64decode(img_b64))).convert("RGB")
    except:
        return jsonify({"image": ""}), 400

    translated = call_llama(img_b64, src, tgt)

    overlay = create_overlay(img, translated)
    out_b64 = pil_to_base64(overlay)

    print(f"time: {int((time.time()-start)*1000)}ms | text: {translated}")

    return jsonify({"image": out_b64})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=PORT)
