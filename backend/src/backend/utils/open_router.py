"""Interface with OpenRouter to be able to switch between models easily."""

import base64
import io
import os
from pathlib import Path

import dotenv
from openai import OpenAI
from PIL import Image


class OpenRouter:
    """OpenRouter wrapper."""

    def __init__(self, default_model="google/gemini-2.5-flash"):
        """Init.

        Args:
            default_model: Default model to use.
        """
        dotenv.load_dotenv()
        api_key = os.environ.get("OPENROUTER_API_KEY")
        print(api_key)
        assert api_key is not None, "OPENROUTER_API_KEY environment variable is not set."

        self.client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=api_key,
        )
        self.default_model = default_model

    def chat(
        self,
        text,
        context: str | None = None,
        images: list[Image.Image] | Image.Image | Path | list[Path] | None = None,
        pdf_path: Path | None = None,
        model: str | None = None,
    ):
        """Chat with models.

        Args:
            text: Query text
            context: Query context
            images: Image or images to be given to model
            pdf_path: Pdf to be given to model
            model: Default model override

        Return:
            string
        """
        # Override default model
        if not model:
            model = self.default_model

        messages = []

        # Add context
        if context:
            messages.append({"role": "system", "content": context})

        content = []

        # Add images
        if images:
            if not isinstance(images, list):
                images = [images]

            for img in images:
                # Convert Path to pillow image
                if isinstance(img, Path):
                    img = Image.open(img)

                buf = io.BytesIO()
                img.save(buf, format="PNG")
                img_b64 = base64.b64encode(buf.getvalue()).decode("utf-8")
                content.append(
                    {
                        "type": "image_url",
                        "image_url": {"url": f"data:image/png;base64,{img_b64}"},
                    }
                )

        # Add Pdf
        if pdf_path:
            # read the file, base64-encode
            with open(pdf_path, "rb") as f:
                pdf_bytes = f.read()
            pdf_b64 = base64.b64encode(pdf_bytes).decode("utf-8")
            content.append(
                {
                    "type": "file",
                    "file": {
                        "filename": pdf_path.name,
                        "file_data": f"data:application/pdf;base64,{pdf_b64}",
                    },
                }
            )

        # Finally, add text
        content.append({"type": "text", "text": text})

        # Build payload
        messages.append({"role": "user", "content": content})

        completion = self.client.chat.completions.create(
            model=model,
            messages=messages,
        )

        return completion.choices[0].message.content
