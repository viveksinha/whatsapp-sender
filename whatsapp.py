"""
WhatsApp Web Automation — Send messages via Playwright + WhatsApp Web.

No official API required. Uses a persistent Chromium session so you only
scan the QR code once; subsequent sends run headlessly.

Usage:
    from whatsapp import WhatsAppSender

    async with WhatsAppSender(phone="+91-9876543210") as wa:
        await wa.send("Hello from Python!")

Or as a CLI:
    python whatsapp.py "+919876543210" "Hello from the terminal"
"""
from __future__ import annotations

import asyncio
import json
import os
import urllib.parse
from datetime import datetime
from pathlib import Path

from playwright.async_api import async_playwright, TimeoutError as PwTimeout

DEFAULT_SESSION_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".wa_session")
DEFAULT_MARKER_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".wa_logged_in")

_CHROME_UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/123.0.0.0 Safari/537.36"
)


class WhatsAppSender:
    """Async context-manager that wraps WhatsApp Web automation."""

    def __init__(
        self,
        phone: str,
        session_dir: str = DEFAULT_SESSION_DIR,
        marker_file: str = DEFAULT_MARKER_FILE,
        headless: bool = True,
        login_timeout_ms: int = 300_000,
    ):
        self.phone = phone.replace("+", "").replace(" ", "").replace("-", "")
        self.display_phone = phone
        self.session_dir = session_dir
        self.marker_file = marker_file
        self.headless = headless
        self.login_timeout_ms = login_timeout_ms

    async def __aenter__(self):
        await self.ensure_session()
        return self

    async def __aexit__(self, *exc):
        pass

    # ── Session / QR login ────────────────────────────────────────────────

    async def ensure_session(self) -> bool:
        """If no saved session exists, open a visible browser for QR scan."""
        if os.path.exists(self.marker_file):
            return True

        print("\n[WhatsApp] No saved session found — opening browser for QR scan…")
        print("[WhatsApp] Please scan the QR code in the browser window.")
        print("[WhatsApp] Once logged in the session will be saved locally.\n")

        async with async_playwright() as p:
            ctx = await p.chromium.launch_persistent_context(
                self.session_dir,
                headless=False,
                args=["--no-sandbox", "--disable-setuid-sandbox"],
                user_agent=_CHROME_UA,
                viewport={"width": 1280, "height": 900},
            )
            page = ctx.pages[0] if ctx.pages else await ctx.new_page()
            await page.goto("https://web.whatsapp.com", wait_until="domcontentloaded")

            print(f"[WhatsApp] Waiting up to {self.login_timeout_ms // 60_000} minutes for login…")
            try:
                await page.wait_for_selector(
                    '[data-testid="chat-list"], #pane-side',
                    timeout=self.login_timeout_ms,
                )
                print("[WhatsApp] Logged in! Session saved.")
                await page.wait_for_timeout(3000)
                Path(self.marker_file).write_text(datetime.now().isoformat())
            except PwTimeout:
                print("[WhatsApp] Login timed out.")
                await ctx.close()
                return False
            await ctx.close()

        return True

    # ── Send a message ────────────────────────────────────────────────────

    async def send(self, message: str) -> bool:
        """
        Send a WhatsApp message. Returns True on success.

        Opens the chat via web.whatsapp.com/send?phone=…, types the message
        using document.execCommand('insertText', …), and clicks Send.
        """
        if not self.phone:
            print("[WhatsApp] Skipped — no phone number configured.")
            return False

        session_ok = await self.ensure_session()
        if not session_ok:
            return False

        wa_url = f"https://web.whatsapp.com/send?phone={self.phone}"
        print(f"[WhatsApp] Sending message to {self.display_phone}…")

        async with async_playwright() as p:
            ctx = await p.chromium.launch_persistent_context(
                self.session_dir,
                headless=self.headless,
                args=["--no-sandbox", "--disable-setuid-sandbox"],
                user_agent=_CHROME_UA,
                viewport={"width": 1280, "height": 900},
            )
            page = ctx.pages[0] if ctx.pages else await ctx.new_page()

            try:
                await page.goto(wa_url, wait_until="domcontentloaded", timeout=30_000)

                compose = await page.wait_for_selector(
                    'div[contenteditable="true"][data-tab="10"]',
                    timeout=20_000,
                )
                await compose.click()
                await page.wait_for_timeout(500)

                await page.evaluate(
                    f"document.execCommand('insertText', false, {json.dumps(message)})"
                )
                await page.wait_for_timeout(1000)

                send_btn = await page.query_selector(
                    '[data-testid="send"], [aria-label="Send"], '
                    'button span[data-icon="send"]'
                )
                if send_btn:
                    await send_btn.click()
                    await page.wait_for_timeout(3000)
                    print("[WhatsApp] Message sent!")
                    return True

                if compose:
                    await compose.press("Enter")
                    await page.wait_for_timeout(3000)
                    print("[WhatsApp] Message sent (via Enter)!")
                    return True

                print("[WhatsApp] Could not find send button or input box.")
                return False

            except Exception as e:
                print(f"[WhatsApp] Error: {e}")
                return False
            finally:
                await ctx.close()


# ── Convenience function (no class needed) ────────────────────────────────

async def send_whatsapp(
    phone: str,
    message: str,
    session_dir: str = DEFAULT_SESSION_DIR,
    marker_file: str = DEFAULT_MARKER_FILE,
) -> bool:
    """One-shot helper: send a single message and return."""
    async with WhatsAppSender(phone, session_dir, marker_file) as wa:
        return await wa.send(message)


# ── CLI entry point ───────────────────────────────────────────────────────

def _load_env(env_path: str) -> dict[str, str]:
    vals: dict[str, str] = {}
    if not os.path.exists(env_path):
        return vals
    with open(env_path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if "=" in line:
                k, v = line.split("=", 1)
                vals[k.strip()] = v.strip().strip('"').strip("'")
    return vals


def main():
    import sys

    env = _load_env(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))

    if len(sys.argv) >= 3:
        phone, message = sys.argv[1], sys.argv[2]
    elif len(sys.argv) == 2:
        phone = env.get("WHATSAPP_PHONE", "")
        message = sys.argv[1]
    else:
        phone = env.get("WHATSAPP_PHONE", "")
        message = ""

    if not phone:
        print("Usage:  python whatsapp.py [+PHONE] MESSAGE")
        print("   or:  set WHATSAPP_PHONE in .env and run  python whatsapp.py MESSAGE")
        sys.exit(1)
    if not message:
        print("Usage:  python whatsapp.py [+PHONE] MESSAGE")
        sys.exit(1)

    asyncio.run(send_whatsapp(phone, message))


if __name__ == "__main__":
    main()
