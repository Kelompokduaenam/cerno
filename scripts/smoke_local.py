"""Exercise proxy/session setup; optionally upload a synthetic OCR screenshot."""
import argparse
from io import BytesIO
from pathlib import Path
import time
from uuid import uuid4

import requests


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ocr", action="store_true")
    args = parser.parse_args()
    web = "http://localhost:5173"
    assert requests.get("http://127.0.0.1:8000/healthz", timeout=10).status_code == 200
    assert requests.get(web, timeout=10).status_code == 200
    with requests.Session() as session:
        def call(method, path, expected, **kwargs):
            result = session.request(method, web + "/api/v1" + path, timeout=15, **kwargs)
            assert result.status_code == expected, f"{method} {path}: expected {expected}, got {result.status_code}"
            return result.json() if result.content else None

        credentials = {"email": f"setup-{uuid4().hex}@example.test", "password": uuid4().hex}
        call("POST", "/auth/register", 201, json=credentials, headers={"Origin": web})
        login = call("POST", "/auth/login", 200, json=credentials, headers={"Origin": web})
        csrf = login["csrf_token"]
        assert call("GET", "/auth/me", 200)["email"] == credentials["email"]
        for _ in range(2):
            assert call("GET", "/auth/csrf", 200, headers={"Origin": web})["csrf_token"] == csrf
        call("GET", "/auth/csrf", 403, headers={"Origin": "https://untrusted.example"})
        call("POST", "/auth/logout", 200, headers={"Origin": web, "X-CSRF-Token": csrf})
        call("GET", "/auth/me", 401)
        print("Frontend HTTP + proxy + PostgreSQL + session/refresh/CSRF/logout: OK")
        if args.ocr:
            from PIL import Image, ImageDraw, ImageFont
            image = Image.new("RGB", (1200, 240), "white")
            font = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 34)
            ImageDraw.Draw(image).text((40, 60), "Halo, rapat kampus besok pukul 09.00.", font=font, fill="black")
            content = BytesIO()
            image.save(content, format="PNG")
            job = call("POST", "/ocr-jobs", 202, files={"screenshot": ("synthetic.png", content.getvalue(), "image/png")})
            started = time.monotonic()
            while time.monotonic() - started < 120:
                polled = call("GET", f"/ocr-jobs/{job['id']}", 200, headers={"X-Access-Token": job["access_token"]})
                if polled["status"] == "completed":
                    assert "rapat" in polled["extracted_text"].lower()
                    print("Synthetic OCR through proxy -> Blob/Queue -> worker -> result: OK")
                    break
                assert polled["status"] != "failed", "OCR worker failed"
                time.sleep(1)
            else:
                raise AssertionError("OCR polling timed out")


if __name__ == "__main__":
    main()
