"""Plain Discord markdown for posts: a bold title, code blocks, and 2000-unit splitting."""

import re

LIMIT = 2000  # Discord's message limit, counted in UTF-16 units
FENCE_OPEN, FENCE_CLOSE = "```\n", "\n```"


def u16(text):
    return len(text.encode("utf-16-le", "surrogatepass")) // 2


# Control characters (ESC included) except newline and tab, plus invisible direction and separator characters.
_CONTROL = re.compile("[\x00-\x08\x0b-\x1f\x7f-\x9f\u2028\u2029\u200b-\u200f\u202a-\u202e\u2060-\u2064\u2066-\u2069\ufeff\u00ad\u034f\u061c\u180e]")


def strip_controls(text):
    return _CONTROL.sub("", text)


def plain(text):
    """Safe inside a code block: no escape codes, and no run of 3 backticks that could close the block."""
    text = strip_controls(text)
    return re.sub(r"`(?=``)", "`\u200b", text)  # a zero-width space breaks every run of 3 backticks


def clip(text, limit):
    return text if len(text) <= limit else text[: limit - 1] + "\u2026"


def render(kind, secondary, lines):
    """Split lines into code block posts that each fit Discord's limit.

    Only the first post carries the title. Each post opens and closes its own code block.
    """
    prefix = f"**{kind}** | {secondary}\n"
    fixed = u16(FENCE_OPEN) + u16(FENCE_CLOSE)
    messages, current, size = [], [], 0
    for line in lines:
        line = plain(line)
        room = LIMIT - fixed - u16(prefix)
        while u16(line) > room - 1:  # one oversized line can't be split further, so trim it
            line = line[:-1]
        if current and size + u16(line) + 1 > room:
            messages.append(prefix + FENCE_OPEN + "\n".join(current) + FENCE_CLOSE)
            current, size, prefix = [], 0, ""
        current.append(line)
        size += u16(line) + 1
    if current:
        messages.append(prefix + FENCE_OPEN + "\n".join(current) + FENCE_CLOSE)
    return messages
