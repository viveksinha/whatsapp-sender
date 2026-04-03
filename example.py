"""
Example usage of the WhatsApp sender module.

Demonstrates three patterns:
  1. Simple one-liner send
  2. Styled messages with WhatsApp markdown (bold, italic, mono)
  3. Templated alert messages (monitoring / notification use-case)
"""
import asyncio
from datetime import datetime

from whatsapp import WhatsAppSender, send_whatsapp

PHONE = "+91-9876543210"  # replace with your number (or use .env)


# ─── 1. Quick one-liner ──────────────────────────────────────────────────────

async def simple_send():
    await send_whatsapp(PHONE, "Hello from Python! 🐍")


# ─── 2. Rich formatted message ───────────────────────────────────────────────

async def formatted_send():
    """WhatsApp supports *bold*, _italic_, ~strikethrough~, and ```mono```."""
    msg = "\n".join([
        "*Weekly Status Report*",
        f"_{datetime.now().strftime('%d %b %Y · %H:%M')}_",
        "",
        "✅ Deployments: 3 successful",
        "⚠️ Alerts: 1 warning (disk usage 82%)",
        "❌ Failures: 0",
        "",
        "*Action items*",
        "• Upgrade Redis to 7.x",
        "• Review PR #412",
        "",
        "— sent via whatsapp-sender",
    ])
    await send_whatsapp(PHONE, msg)


# ─── 3. Templated alert builder ──────────────────────────────────────────────

def build_alert(
    title: str,
    items: list[dict],
    footer: str = "",
) -> str:
    """
    Build a WhatsApp-formatted alert message.

    Each item dict should have: emoji, label, detail
    Example:
        {"emoji": "🔴", "label": "CPU", "detail": "92% — threshold 80%"}
    """
    ts = datetime.now().strftime("%-d %b %Y · %H:%M")
    lines = [f"*{title}*", f"_{ts}_", ""]
    for it in items:
        lines.append(f"  {it['emoji']} {it['label']}: {it['detail']}")
    if footer:
        lines.extend(["", footer])
    return "\n".join(lines)


async def alert_send():
    msg = build_alert(
        title="Server Health Alert",
        items=[
            {"emoji": "🔴", "label": "CPU",    "detail": "92% — threshold 80%"},
            {"emoji": "🟡", "label": "Memory", "detail": "71% — threshold 75%"},
            {"emoji": "🟢", "label": "Disk",   "detail": "45% — OK"},
        ],
        footer="Dashboard: https://grafana.example.com/d/health",
    )
    await send_whatsapp(PHONE, msg)


# ─── 4. Using the context-manager class directly ─────────────────────────────

async def batch_send():
    """Send multiple messages in one session (avoids repeated browser launches)."""
    async with WhatsAppSender(phone=PHONE) as wa:
        await wa.send("Message 1 of 3")
        await wa.send("Message 2 of 3")
        await wa.send("Message 3 of 3")


# ─── Run all examples ────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("Pick an example to run:")
    print("  1 — Simple send")
    print("  2 — Formatted status report")
    print("  3 — Alert notification")
    print("  4 — Batch send (3 messages)")
    choice = input("\nEnter 1/2/3/4: ").strip()
    fns = {"1": simple_send, "2": formatted_send, "3": alert_send, "4": batch_send}
    fn = fns.get(choice)
    if fn:
        asyncio.run(fn())
    else:
        print("Invalid choice.")
