"""Optional Telegram delivery — batched message sender."""
import html
import urllib.parse
import urllib.request
import json


def send_to_telegram(token: str, chat_id: str, leads, batch_size: int = 30, header: str = ""):
    """Send leads to Telegram in batched messages with HTML formatting."""
    if not leads:
        return 0

    chunks = [leads[i:i + batch_size] for i in range(0, len(leads), batch_size)]
    sent = 0

    for idx, chunk in enumerate(chunks, 1):
        parts = []
        if header:
            parts.append(f"<b>{html.escape(header)}</b> (batch {idx}/{len(chunks)} · total {len(leads)})\n")
        for lead in chunk:
            url = html.escape(lead.url)
            handle = html.escape(lead.handle)
            loc = html.escape(lead.location[:30] or "—")
            parts.append(
                f'• <a href="{url}">@{handle}</a> — {lead.followers}f · '
                f'{lead.posts}p ({lead.ppd:.1f}/d) · {loc}'
            )

        body = "\n".join(parts)

        data = urllib.parse.urlencode({
            "chat_id": chat_id,
            "parse_mode": "HTML",
            "disable_web_page_preview": "true",
            "text": body,
        }).encode("utf-8")

        url = f"https://api.telegram.org/bot{token}/sendMessage"
        req = urllib.request.Request(url, data=data, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                result = json.loads(resp.read())
                if result.get("ok"):
                    sent += len(chunk)
        except Exception as e:
            print(f"telegram batch {idx} failed: {e}")

    return sent
