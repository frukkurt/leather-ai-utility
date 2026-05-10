import os
import base64
import re
from typing import Optional

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

FALLBACK_IMAGE_PATH = "fallback_image/0c1bb616-2e7a-4d42-8c41-cd4dc7e6986a.png"

REF_IMAGE_URLS = [
    "https://aksmmzjkpfdbdtfwuebb.supabase.co/storage/v1/object/sign/image/ref1.jpg?token=eyJraWQiOiJzdG9yYWdlLXVybC1zaWduaW5nLWtleV83NDY0YWI1OS0yODk5LTRiMzMtODRmZS1kOTk0ZWFlZjY1NGQiLCJhbGciOiJIUzI1NiJ9.eyJ1cmwiOiJpbWFnZS9yZWYxLmpwZyIsImlhdCI6MTc3ODQyODI3NiwiZXhwIjoxODA5OTY0Mjc2fQ.kywFLlb09IUdI3ISDYzq45jvSW-xGq8Cp-JXFWaWwYw"
]

OPENROUTER_KEYS = [
    os.getenv("OPENROUTER_API_KEY_1"),
    os.getenv("OPENROUTER_API_KEY_2"),
    os.getenv("OPENROUTER_API_KEY_3"),
]

PROMPT = """
Use the FIRST image as the pet photo.

Use the following images only as leather craft style references.

Convert the pet photo into a premium handmade leather keychain design.

Requirements:
- keep the pet identity and main shape
- use leather texture from reference images
- stitching details
- handcrafted leather style
- clean background
- no text
"""


def get_client(api_key: str):
    return OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key,
    )


def fallback_image_response(error_message: str = "Unknown error"):
    with open(FALLBACK_IMAGE_PATH, "rb") as f:
        image_bytes = f.read()

    image_base64 = base64.b64encode(image_bytes).decode("utf-8")
    mime_type = "image/png"

    return {
        "success": False,
        "fallback": True,
        "mime_type": mime_type,
        "image_base64": image_base64,
        "image_data_url": f"data:{mime_type};base64,{image_base64}",
        "error": error_message
    }


def build_ref_images():
    return [
        {
            "type": "image_url",
            "image_url": {
                "url": url
            }
        }
        for url in REF_IMAGE_URLS
    ]


def extract_generated_base64(completion):
    data = completion.model_dump()

    try:
        image_data_url = data["choices"][0]["message"]["images"][0]["image_url"]["url"]
    except Exception:
        return None, data

    match = re.match(r"data:(image/\w+);base64,(.*)", image_data_url)

    if not match:
        return None, data

    return {
        "mime_type": match.group(1),
        "base64": match.group(2),
        "data_url": image_data_url
    }, data


def generate_leather_image_by_url(image_url: str) -> dict:
    if not image_url:
        return fallback_image_response("Missing image_url")

    ref_images = build_ref_images()
    last_error = None

    for index, api_key in enumerate(OPENROUTER_KEYS, start=1):
        if not api_key:
            continue

        try:
            client = get_client(api_key)

            completion = client.chat.completions.create(
                extra_headers={
                    "HTTP-Referer": "http://localhost:8000",
                    "X-OpenRouter-Title": "Leather AI",
                },
                model="google/gemini-2.5-flash-image",
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": PROMPT
                            },
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": image_url.strip()
                                }
                            },
                            *ref_images
                        ]
                    }
                ]
            )

            generated_image, raw_response = extract_generated_base64(completion)

            if not generated_image:
                last_error = f"Key {index}: Cannot extract generated image"
                continue

            return {
                "success": True,
                "fallback": False,
                "mime_type": generated_image["mime_type"],
                "image_base64": generated_image["base64"],
                "image_data_url": generated_image["data_url"]
            }

        except Exception as e:
            print(f"API key {index} failed:", str(e))
            last_error = f"Key {index}: {str(e)}"
            continue

    return fallback_image_response(last_error or "All API keys failed")