"""Pre-built SVG icon library.

Each entry is a <symbol id="icon-X" viewBox="0 0 60 60"> element.
They are injected as a hidden <svg> at the top of <body> in every generated
composition, so the HTML generator can place them with:

    <svg width="60" height="60"><use href="#icon-telegram"/></svg>

The LLM only needs to know the id -- it never draws icons from scratch.
"""

from __future__ import annotations

ICONS: dict[str, str] = {

    # ── Messaging ─────────────────────────────────────────────────────────────

    "telegram": """<symbol id="icon-telegram" viewBox="0 0 60 60">
  <circle cx="30" cy="30" r="30" fill="#229ED9"/>
  <path d="M13 29.5l28.5-11c1.3-.5 2.4.3 2 1.8l-4.8 22.5c-.4 1.5-1.4 1.8-2.7 1.1l-7.4-5.4-3.5 3.4c-.4.4-1 .5-1.4.5l.5-7.7 13.4-12c.6-.5-.1-.8-.8-.3L17 34.2l-6.7-2.1c-1.5-.5-1.5-1.5.3-2.2Z" fill="white"/>
</symbol>""",

    "viber": """<symbol id="icon-viber" viewBox="0 0 60 60">
  <rect x="1" y="1" width="58" height="58" rx="14" fill="#7360F2"/>
  <path d="M24.5 21c1.3.1 2.5.7 3.3 1.8l1.6 2.1c.5.7.4 1.7-.2 2.2l-1.4 1.3c-.2.2-.2.5 0 .8.7 1.2 1.6 2.3 2.7 3.2 1 1 2.2 1.9 3.4 2.5.3.2.6.1.9-.1l1.3-1.4c.5-.6 1.5-.7 2.2-.2l2.1 1.6c1 .8 1.5 2 1.6 3.1.1 1-.8 1.8-1.8 1.9C33.2 41.8 23.5 36 20.4 29c-1.5-3.2-2-5.6-1.8-7.5.2-1 1.1-1.7 2-1.8l3.9.3Z" fill="white"/>
</symbol>""",

    "whatsapp": """<symbol id="icon-whatsapp" viewBox="0 0 60 60">
  <circle cx="30" cy="30" r="30" fill="#25D366"/>
  <path d="M43.5 16.2C39.9 12.6 35.2 10.5 30 10.5c-10.8 0-19.5 8.7-19.5 19.5 0 3.4.9 6.8 2.6 9.7L10 50l10.6-2.8c2.8 1.5 5.9 2.3 9.1 2.3H30c10.5 0 19.5-8.7 19.5-19.5-.1-5.3-2.2-10-5.8-13.6l-.2-.2ZM30 46.6h-.3c-2.9 0-5.7-.8-8.2-2.3l-.6-.3-5.9 1.5 1.6-5.8-.4-.6c-1.6-2.6-2.5-5.6-2.5-8.6 0-9.1 7.4-16.6 16.6-16.6 4.5 0 8.6 1.8 11.7 4.9 3.1 3.1 4.8 7.2 4.8 11.7-.1 9-7.5 16.1-16.8 16.1Zm9.1-12.4c-.5-.3-3-1.5-3.5-1.6-.5-.2-.8-.2-1.1.3-.3.5-1.2 1.5-1.5 1.9-.3.3-.5.4-1 .1-.5-.2-2-.7-3.9-2.4-1.4-1.3-2.4-2.8-2.6-3.3-.3-.5 0-.7.2-1l.7-.8c.2-.3.3-.5.5-.8.2-.3.1-.6 0-.8-.1-.3-1.1-2.7-1.5-3.6-.4-.9-.8-.8-1.1-.8h-1c-.3 0-.8.1-1.2.5-.4.5-1.6 1.6-1.6 3.9s1.7 4.5 1.9 4.8c.2.3 3.4 5.2 8.3 7.3 1.2.5 2.1.8 2.8 1 1.2.3 2.2.3 3 .2.9-.1 2.9-1.2 3.3-2.3.4-1.2.4-2.2.3-2.4-.1-.2-.5-.4-1-.6Z" fill="white"/>
</symbol>""",

    "email": """<symbol id="icon-email" viewBox="0 0 60 60">
  <rect x="4" y="12" width="52" height="38" rx="6" fill="#FF5F1F"/>
  <path d="M8 18l22 14 22-14" stroke="white" stroke-width="3.5" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
</symbol>""",

    "instagram": """<symbol id="icon-instagram" viewBox="0 0 60 60">
  <defs>
    <linearGradient id="ig-grad" x1="0%" y1="100%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#f09433"/>
      <stop offset="35%" stop-color="#e6683c"/>
      <stop offset="60%" stop-color="#dc2743"/>
      <stop offset="80%" stop-color="#cc2366"/>
      <stop offset="100%" stop-color="#bc1888"/>
    </linearGradient>
  </defs>
  <rect x="1" y="1" width="58" height="58" rx="14" fill="url(#ig-grad)"/>
  <rect x="11" y="11" width="38" height="38" rx="10" fill="none" stroke="white" stroke-width="3.5"/>
  <circle cx="30" cy="30" r="10" fill="none" stroke="white" stroke-width="3.5"/>
  <circle cx="42" cy="18" r="3.5" fill="white"/>
</symbol>""",

    "linkedin": """<symbol id="icon-linkedin" viewBox="0 0 60 60">
  <rect x="1" y="1" width="58" height="58" rx="10" fill="#0A66C2"/>
  <rect x="9" y="23" width="9" height="29" fill="white"/>
  <circle cx="13.5" cy="14" r="6" fill="white"/>
  <path d="M27 23h8.5v4c2-3.5 6-5.5 10-5.5 9 0 11 6 11 14v16.5H47V38c0-4.5-.5-8-5-8-5.5 0-6 4.5-6 8v14H27V23Z" fill="white"/>
</symbol>""",

    "youtube": """<symbol id="icon-youtube" viewBox="0 0 60 60">
  <rect x="3" y="12" width="54" height="36" rx="11" fill="#FF0000"/>
  <path d="M24 20l20 10-20 10V20Z" fill="white"/>
</symbol>""",

    "facebook": """<symbol id="icon-facebook" viewBox="0 0 60 60">
  <rect x="1" y="1" width="58" height="58" rx="14" fill="#1877F2"/>
  <path d="M36 12v8h-4c-1.5 0-2 .8-2 2.5V27h6l-1 8h-5v21H22V35h-5v-8h5v-5c0-6.5 4-10 10-10 2.5 0 6 .5 8 1Z" fill="white"/>
</symbol>""",

    # ── Automation / Tools ────────────────────────────────────────────────────

    "n8n": """<symbol id="icon-n8n" viewBox="0 0 60 60">
  <circle cx="9" cy="30" r="9" fill="#FF6D5A"/>
  <circle cx="30" cy="30" r="9" fill="none" stroke="#FF6D5A" stroke-width="3.5"/>
  <circle cx="51" cy="30" r="9" fill="#FF6D5A"/>
  <line x1="18" y1="30" x2="21" y2="30" stroke="#FF6D5A" stroke-width="3.5" stroke-linecap="round"/>
  <line x1="39" y1="30" x2="42" y2="30" stroke="#FF6D5A" stroke-width="3.5" stroke-linecap="round"/>
</symbol>""",

    "slack": """<symbol id="icon-slack" viewBox="0 0 60 60">
  <rect width="60" height="60" rx="14" fill="white"/>
  <!-- green pillow (horizontal) -->
  <rect x="9" y="26" width="18" height="8" rx="4" fill="#2EB67D"/>
  <!-- red pillow (vertical) -->
  <rect x="26" y="9" width="8" height="18" rx="4" fill="#E01E5A"/>
  <!-- yellow pillow (horizontal) -->
  <rect x="33" y="26" width="18" height="8" rx="4" fill="#ECB22E"/>
  <!-- blue pillow (vertical) -->
  <rect x="26" y="33" width="8" height="18" rx="4" fill="#36C5F0"/>
  <!-- overlap dots -->
  <rect x="9" y="18" width="8" height="8" rx="4" fill="#2EB67D"/>
  <rect x="18" y="9" width="8" height="8" rx="4" fill="#E01E5A"/>
  <rect x="43" y="34" width="8" height="8" rx="4" fill="#ECB22E"/>
  <rect x="34" y="43" width="8" height="8" rx="4" fill="#36C5F0"/>
</symbol>""",

    "notion": """<symbol id="icon-notion" viewBox="0 0 60 60">
  <rect x="1" y="1" width="58" height="58" rx="12" fill="white" stroke="#E5E5E5" stroke-width="2"/>
  <path d="M16 14h18l12 12v22H16V14Z" fill="white"/>
  <path d="M34 14l12 12H34V14Z" fill="#E5E5E5"/>
  <rect x="21" y="22" width="18" height="2.5" rx="1.25" fill="#1A1A2E"/>
  <rect x="21" y="28" width="18" height="2.5" rx="1.25" fill="#1A1A2E"/>
  <rect x="21" y="34" width="12" height="2.5" rx="1.25" fill="#1A1A2E"/>
</symbol>""",

    # ── AI / APIs ─────────────────────────────────────────────────────────────

    "openai": """<symbol id="icon-openai" viewBox="0 0 60 60">
  <circle cx="30" cy="30" r="30" fill="#10A37F"/>
  <!-- Simplified OpenAI polygon mark: two overlapping hexagons/rings -->
  <path d="M30 12c-3 0-5.5 1.5-7 3.8-1.7-.5-3.5-.3-5 .7-1.5.9-2.5 2.4-2.8 4.1-1.6.7-2.9 2-3.5 3.7-.6 1.7-.4 3.5.5 5-1 1.5-1.2 3.4-.5 5 .6 1.7 2 3 3.6 3.7.3 1.7 1.3 3.2 2.8 4.1 1.5 1 3.3 1.2 5 .7 1.5 2.3 4 3.8 7 3.8s5.5-1.5 7-3.8c1.7.5 3.5.3 5-.7 1.5-.9 2.5-2.4 2.8-4.1 1.6-.7 2.9-2 3.5-3.7.6-1.7.4-3.5-.5-5 1-1.5 1.2-3.4.5-5-.6-1.7-2-3-3.6-3.7-.3-1.7-1.3-3.2-2.8-4.1-1.5-1-3.3-1.2-5-.7-1.5-2.3-4-3.8-7-3.8Zm0 8c.8 0 1.6.3 2.1.9L30 22l-2.1-1.1c.5-.6 1.3-.9 2.1-.9Zm-10 5c.8 0 1.5.4 2 1L20 30l2-3.9c-.5-.8-.5-1.8 0-2.6L22 22l-2 1.1V25Zm20 0v-1.9L38 22l.5 1.4c.5.8.5 1.8 0 2.6L40 30l-2-4c.5-.6 1.2-1 2-1Zm-10 5.5c1.1 0 2 .9 2 2s-.9 2-2 2-2-.9-2-2 .9-2 2-2Zm-5 7.5l-2.1 1.1c-.1-.7.2-1.4.8-1.8l1.3.7Zm10 0l1.3-.7c.6.4.9 1.1.8 1.8L35 42Z" fill="white" opacity="0.9"/>
</symbol>""",

    "anthropic": """<symbol id="icon-anthropic" viewBox="0 0 60 60">
  <rect x="1" y="1" width="58" height="58" rx="12" fill="#1A1A2E"/>
  <!-- Stylised "A" mark in brand orange -->
  <path d="M14 46L27 14h6L46 46h-7.5l-2.8-8H24.3l-2.8 8H14Zm12.5-14h7l-3.5-10.5L26.5 32Z" fill="#FF5F1F"/>
</symbol>""",

    "google": """<symbol id="icon-google" viewBox="0 0 60 60">
  <circle cx="30" cy="30" r="30" fill="white"/>
  <!-- G shape -->
  <path d="M45.5 30.5H30v7h9c-1.2 4.8-5.5 8-9.8 8-6 0-11-5-11-11s5-11 11-11c2.8 0 5.3 1 7.2 2.8l5-5C38.6 18 34.5 16 30 16c-9.9 0-18 8.1-18 18s8.1 18 18 18 18-8.1 18-18c0-1.2-.2-2.4-.5-3.5Z" fill="#4285F4"/>
  <path d="M12 22.5l6.2 4.6c1.7-5 6.4-8.6 11.8-8.6 2.8 0 5.3 1 7.2 2.8l5-5C38.6 13 34.5 11 30 11c-7.9 0-14.7 4.5-18 11.5Z" fill="#EA4335"/>
  <path d="M30 47c4.4 0 8.4-1.7 11.3-4.5l-5.3-4.5C34.2 39.6 32.2 40.5 30 40.5c-4.3 0-7.9-3-9.1-7L15 38c3.3 5.5 9.3 9 15 9Z" fill="#34A853"/>
  <path d="M45.5 30.5c0-1.2-.2-2.4-.5-3.5H30v7h9c-.6 2.5-2.1 4.7-4.3 6.1l5.3 4.5C43.2 41.7 45.5 36.4 45.5 30.5Z" fill="#FBBC05"/>
</symbol>""",

    # ── CRM / Business ────────────────────────────────────────────────────────

    "pipedrive": """<symbol id="icon-pipedrive" viewBox="0 0 60 60">
  <circle cx="30" cy="30" r="30" fill="#1A1A2E"/>
  <!-- Pipedrive "pipe" shape: vertical bar + circle on top -->
  <circle cx="30" cy="22" r="10" fill="none" stroke="#FF5F1F" stroke-width="4.5"/>
  <line x1="30" y1="32" x2="30" y2="52" stroke="#FF5F1F" stroke-width="4.5" stroke-linecap="round"/>
</symbol>""",

    "hubspot": """<symbol id="icon-hubspot" viewBox="0 0 60 60">
  <rect x="1" y="1" width="58" height="58" rx="12" fill="#FF7A59"/>
  <!-- HubSpot sprocket: central circle + satellite dots with connectors -->
  <circle cx="30" cy="30" r="7" fill="white"/>
  <circle cx="30" cy="11" r="5" fill="white"/>
  <circle cx="30" cy="49" r="5" fill="white"/>
  <circle cx="11" cy="30" r="5" fill="white"/>
  <circle cx="49" cy="30" r="5" fill="white"/>
  <line x1="30" y1="23" x2="30" y2="18" stroke="white" stroke-width="3.5" stroke-linecap="round"/>
  <line x1="30" y1="37" x2="30" y2="44" stroke="white" stroke-width="3.5" stroke-linecap="round"/>
  <line x1="23" y1="30" x2="16" y2="30" stroke="white" stroke-width="3.5" stroke-linecap="round"/>
  <line x1="37" y1="30" x2="44" y2="30" stroke="white" stroke-width="3.5" stroke-linecap="round"/>
</symbol>""",

    "bitrix24": """<symbol id="icon-bitrix24" viewBox="0 0 60 60">
  <rect x="1" y="1" width="58" height="58" rx="12" fill="#CF3038"/>
  <text x="30" y="40" text-anchor="middle" font-size="26" font-weight="900" fill="white" style="font-family:'Inter',sans-serif">24</text>
</symbol>""",

    "uspacy": """<symbol id="icon-uspacy" viewBox="0 0 60 60">
  <rect x="1" y="1" width="58" height="58" rx="12" fill="#FF5F1F"/>
  <text x="30" y="42" text-anchor="middle" font-size="38" font-weight="900" fill="white" style="font-family:'Inter',sans-serif">U</text>
</symbol>""",

    "salesforce": """<symbol id="icon-salesforce" viewBox="0 0 60 60">
  <rect x="1" y="1" width="58" height="58" rx="12" fill="#00A1E0"/>
  <!-- Cloud outline simplified -->
  <path d="M42 38H18c-4.5 0-8-3.5-8-8 0-3.8 2.7-7 6.3-7.8C16.9 20.4 19.4 18 22.5 18c1.3 0 2.5.4 3.5 1C27.5 16.2 30.4 15 33.5 15c5.8 0 10.5 4.7 10.5 10.5 0 .5 0 1-.1 1.5C46.5 28.3 48 30.5 48 33c0 2.8-2.7 5-6 5Z" fill="white"/>
</symbol>""",

    # ── Generic / UI ─────────────────────────────────────────────────────────

    "phone": """<symbol id="icon-phone" viewBox="0 0 60 60">
  <circle cx="30" cy="30" r="30" fill="#FF5F1F"/>
  <path d="M19 18c0-1.5 1.2-2.5 2.5-2.5l4.5 2.5L23 25l-2 1.5c2.5 5 6 8.5 11 11L33.5 36l7-3 2.5 4.5c0 1.3-1 2.5-2.5 2.5C27 40 18 31 18 19Z" fill="white"/>
</symbol>""",

    "calendar": """<symbol id="icon-calendar" viewBox="0 0 60 60">
  <rect x="5" y="10" width="50" height="44" rx="6" fill="#FF5F1F"/>
  <rect x="5" y="10" width="50" height="14" rx="6" fill="#E54A10"/>
  <rect x="5" y="16" width="50" height="8" fill="#E54A10"/>
  <rect x="15" y="5" width="7" height="14" rx="3.5" fill="#1A1A2E"/>
  <rect x="38" y="5" width="7" height="14" rx="3.5" fill="#1A1A2E"/>
  <rect x="11" y="32" width="11" height="9" rx="2.5" fill="white" opacity="0.85"/>
  <rect x="26" y="32" width="11" height="9" rx="2.5" fill="white" opacity="0.85"/>
  <rect x="41" y="32" width="11" height="9" rx="2.5" fill="white" opacity="0.4"/>
  <rect x="11" y="45" width="11" height="9" rx="2.5" fill="white" opacity="0.85"/>
  <rect x="26" y="45" width="11" height="9" rx="2.5" fill="white" opacity="0.85"/>
</symbol>""",

    "document": """<symbol id="icon-document" viewBox="0 0 60 60">
  <path d="M12 4h28l14 14v40H12V4Z" fill="#60A5FA"/>
  <path d="M40 4v14h14Z" fill="#3B82F6"/>
  <rect x="18" y="24" width="24" height="3.5" rx="1.75" fill="white"/>
  <rect x="18" y="32" width="24" height="3.5" rx="1.75" fill="white"/>
  <rect x="18" y="40" width="16" height="3.5" rx="1.75" fill="white"/>
</symbol>""",

    "chart": """<symbol id="icon-chart" viewBox="0 0 60 60">
  <rect x="1" y="1" width="58" height="58" rx="12" fill="#1A1A2E"/>
  <rect x="10" y="40" width="9" height="14" rx="2" fill="#FF5F1F"/>
  <rect x="23" y="30" width="9" height="24" rx="2" fill="#60A5FA"/>
  <rect x="36" y="20" width="9" height="34" rx="2" fill="#FF5F1F"/>
  <rect x="49" y="34" width="9" height="20" rx="2" fill="#4ADE80"/>
  <line x1="7" y1="55" x2="55" y2="55" stroke="rgba(255,255,255,0.25)" stroke-width="2"/>
</symbol>""",

    "check": """<symbol id="icon-check" viewBox="0 0 60 60">
  <circle cx="30" cy="30" r="30" fill="#4ADE80"/>
  <path d="M14 30l11 11 21-22" stroke="white" stroke-width="5.5" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
</symbol>""",

    "bot": """<symbol id="icon-bot" viewBox="0 0 60 60">
  <rect x="7" y="16" width="46" height="36" rx="8" fill="#1A1A2E" stroke="#FF5F1F" stroke-width="2.5"/>
  <circle cx="22" cy="30" r="5.5" fill="#FF5F1F"/>
  <circle cx="38" cy="30" r="5.5" fill="#FF5F1F"/>
  <rect x="22" y="39" width="16" height="5" rx="2.5" fill="#60A5FA"/>
  <line x1="30" y1="16" x2="30" y2="9" stroke="#FF5F1F" stroke-width="2.5" stroke-linecap="round"/>
  <circle cx="30" cy="7" r="3.5" fill="#FF5F1F"/>
</symbol>""",

    "crm": """<symbol id="icon-crm" viewBox="0 0 60 60">
  <rect x="1" y="1" width="58" height="58" rx="12" fill="#1A1A2E" stroke="#FF5F1F" stroke-width="2"/>
  <circle cx="20" cy="22" r="6" fill="none" stroke="#FF5F1F" stroke-width="2.5"/>
  <circle cx="40" cy="22" r="6" fill="none" stroke="#60A5FA" stroke-width="2.5"/>
  <path d="M10 44c0-5.5 4.5-10 10-10s10 4.5 10 10" stroke="#FF5F1F" stroke-width="2.5" fill="none" stroke-linecap="round"/>
  <path d="M30 44c0-5.5 4.5-10 10-10s10 4.5 10 10" stroke="#60A5FA" stroke-width="2.5" fill="none" stroke-linecap="round"/>
</symbol>""",

    "google-sheets": """<symbol id="icon-google-sheets" viewBox="0 0 60 60">
  <path d="M12 3h26l16 16v42H12V3Z" fill="#34A853"/>
  <path d="M38 3v16h16Z" fill="#23863F"/>
  <rect x="18" y="24" width="24" height="2.5" rx="1" fill="white"/>
  <rect x="18" y="30" width="24" height="2.5" rx="1" fill="white"/>
  <rect x="18" y="36" width="24" height="2.5" rx="1" fill="white"/>
  <rect x="18" y="42" width="24" height="2.5" rx="1" fill="white"/>
  <line x1="29" y1="24" x2="29" y2="45" stroke="white" stroke-width="1.5"/>
</symbol>""",

    "meta": """<symbol id="icon-meta" viewBox="0 0 60 60">
  <rect x="1" y="1" width="58" height="58" rx="12" fill="#0081FB"/>
  <!-- Simplified Meta M / infinity -->
  <path d="M11 35c0-5 3-10 7-10 2.5 0 4 1.5 6 5 2-3.5 4-5 7-5 4 0 7 4 8 9l4-2c-1-7-6-13-12-13-4 0-7 2-9 6-2-4-5-6-9-6-6 0-11 7-11 14 0 6 4 10 8 10 3 0 5-1.5 6.5-4L14 37c-.8-.6-1.5-1.2-1.5-1.5L11 35Z" fill="white"/>
  <path d="M40 30c2.5 0 4 2 4 5s-1.5 5-4 5-4-2.5-4-5 1.5-5 4-5Z" fill="white"/>
</symbol>""",

}


def get_icon_defs_html() -> str:
    """Return a hidden <svg> block containing all icon symbols.

    Insert this immediately after <body> in the generated HTML.
    """
    symbols = "\n".join(ICONS.values())
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" style="display:none;position:absolute">'
        "\n<defs>\n"
        + symbols
        + "\n</defs>\n</svg>"
    )


# ── Prompt snippet injected into HTML_GENERATOR_SYSTEM ─────────────────────
ICON_MENU = """
AVAILABLE ICONS (pre-built; always use these instead of drawing from scratch)
Place with: <svg width="60" height="60"><use href="#icon-X"/></svg>
You can resize by changing width/height; the icon scales proportionally.

  Messaging  : telegram  viber  whatsapp  email  instagram  linkedin
               youtube  facebook  meta
  Automation : n8n  slack  notion
  AI / APIs  : openai  anthropic  google
  CRM/Biz    : pipedrive  hubspot  bitrix24  uspacy  salesforce  crm
               google-sheets
  Generic    : phone  calendar  document  chart  check  bot

ICON USAGE RULES — READ TWICE, THIS IS STRICTLY ENFORCED
- An icon may ONLY appear in a scene if the brand/service name is written, as
  a literal word, somewhere in THAT SAME SCENE's quote, title, subtitle, label,
  or accent. No exceptions.
- BEFORE you place any `<use href="#icon-X"/>`, find the word "X" in that
  scene's text. If you cannot point to the exact word, DELETE the icon.
- This applies especially to the CTA / closing scene. CTAs naturally tempt you
  to add Email/Telegram/Phone "contact" icons. DON'T — unless the script's CTA
  text literally lists those channels. A bare website URL or "book a call" does
  NOT license any platform icons.
  WRONG: CTA says "discovery.anix.agency" → you add Email+Telegram+Phone icons.
         (None of those words appear. All three icons are forbidden here.)
  RIGHT: scene says "…звіти у пошту або Telegram" → icon-email + icon-telegram OK.
- When in doubt, use NO icon. A scene with clean typography always beats a
  scene with decorative-but-irrelevant brand logos.
- ALWAYS use pre-built icons for any brand/app. NEVER draw a brand icon
  from scratch (rounded-rect + checkmark is NOT a Telegram icon).
- For a labeled destination (e.g. "Email" below an icon), stack vertically:
    <div style="display:flex;flex-direction:column;align-items:center;gap:12px">
      <svg width="64" height="64"><use href="#icon-email"/></svg>
      <span style="font-size:28px;font-weight:700;color:#fff">Email</span>
    </div>
- For an inline "source → process → destination" flow, place icons in a
  horizontal flex row with arrow connectors between them (plain divs, not SVG
  paths; arrows are simpler and cleaner as text characters "→" at 40px or as
  a CSS border-right + triangle pseudo-element).
- Size guidance: 56-72px for standalone destination icons, 40-48px when used
  as node labels inside an SVG diagram.
"""
