# WhatsApp Sender

Send WhatsApp messages from Python using Playwright + WhatsApp Web.
No API keys, no Twilio, no Meta Business account — just your regular WhatsApp.

## Setup

```bash
pip install -r requirements.txt
playwright install chromium
cp .env.example .env   # edit with your phone number
```

## Usage

### CLI

```bash
# Send to the number in .env
python whatsapp.py "Hello from the terminal"

# Send to a specific number
python whatsapp.py "+919876543210" "Hello!"
```

### Python

```python
import asyncio
from whatsapp import send_whatsapp

asyncio.run(send_whatsapp("+91-9876543210", "Hello from Python!"))
```

### As a class (for multiple messages)

```python
from whatsapp import WhatsAppSender

async def main():
    async with WhatsAppSender(phone="+91-9876543210") as wa:
        await wa.send("First message")
        await wa.send("Second message")
```

## First run

On the first run, a visible browser window opens WhatsApp Web.
Scan the QR code with your phone. The session is saved to `.wa_session/`
and all future sends run headlessly.

## Message formatting

WhatsApp supports: `*bold*`, `_italic_`, `~strikethrough~`, `` ```mono``` ``

## Files

| File | Description |
|------|-------------|
| `whatsapp.py` | Core module — `WhatsAppSender` class + `send_whatsapp()` helper |
| `example.py` | Demo scripts (simple, formatted, alert, batch) |
| `PROMPT.md` | AI agent prompt + detailed explanation of how it works |
| `.env.example` | Phone number config template |
