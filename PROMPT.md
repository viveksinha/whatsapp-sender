# Prompt: WhatsApp Messaging via Python + Playwright

## What this does

Sends WhatsApp messages programmatically using **Playwright** to automate
**WhatsApp Web** in a headless Chromium browser. No official API keys, no
Twilio, no Meta Business account required — just your regular WhatsApp
account.

## How it works

1. **First run (one-time setup):** A visible Chromium window opens
   `web.whatsapp.com`. You scan the QR code with your phone. The browser
   session is saved to `.wa_session/` so you never need to scan again.

2. **Subsequent runs:** Chromium launches headlessly, navigates to
   `web.whatsapp.com/send?phone=<number>`, types the message into the
   compose box using `document.execCommand('insertText', ...)`, and clicks
   the Send button.

3. **Message formatting:** WhatsApp Web supports lightweight markdown:
   - `*bold*` → **bold**
   - `_italic_` → _italic_
   - `~strikethrough~` → ~~strikethrough~~
   - `` ```monospace``` `` → `monospace`

## Prompt for an AI agent

If you want an AI agent (e.g. GPT, Claude) to generate and send WhatsApp
messages, here is a system prompt you can use:

---

> You are a notification assistant. When asked to notify someone via WhatsApp,
> compose the message using WhatsApp-compatible formatting:
>
> - Use `*text*` for bold headlines
> - Use `_text_` for timestamps or secondary info
> - Use emoji sparingly for status indicators (✅ ⚠️ ❌ 🔴 🟡 🟢)
> - Keep messages concise — WhatsApp is a mobile-first medium
> - Structure with blank lines between sections
> - Never use HTML or Markdown links (`[text](url)`) — just paste the bare URL
>
> After composing the message, call the `send_whatsapp(phone, message)` function
> to deliver it.
>
> Example message format:
> ```
> *Server Alert*
> _3 Apr 2026 · 14:30_
>
> 🔴 CPU: 94% — above 80% threshold
> 🟢 Memory: 62% — OK
> 🟢 Disk: 41% — OK
>
> Dashboard: https://grafana.example.com/d/health
> ```

---

## File overview

| File | Purpose |
|------|---------|
| `whatsapp.py` | Core module — `WhatsAppSender` class and `send_whatsapp()` helper |
| `example.py` | Demo scripts showing simple, formatted, alert, and batch sends |
| `.env.example` | Template for your phone number config |
| `requirements.txt` | Python dependencies (just `playwright`) |

## Quick start

```bash
# 1. Install dependencies
pip install -r requirements.txt
playwright install chromium

# 2. Configure your phone number
cp .env.example .env
# Edit .env with your number

# 3. First run — scan QR code
python whatsapp.py "Hello world"

# 4. Use in your own code
python -c "
import asyncio
from whatsapp import send_whatsapp
asyncio.run(send_whatsapp('+91-9876543210', 'Automated message!'))
"
```
