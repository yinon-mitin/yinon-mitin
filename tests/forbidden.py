"""Words that must never appear in the profile, stored as SHA-256 so the list itself stays private."""
import hashlib
import re

FORBIDDEN_SHA256 = {
    "03a8f0dd8edb33781a836ac497800b5f9c5c47c2ddbfd0f89581140589725a85",
    "ebf20cefc9169e0b714703d63d480c3e63c64a8535a13acf5a62ea66c5f0ea8c",
    "ba218d9c794a93870442186baeed3a637feb65c4bcdfa5ced840c39b0fade986",
}


def forbidden_words_in(text: str) -> list[str]:
    words = set(re.findall(r"[a-z]+", text.lower()))
    return sorted(w for w in words if hashlib.sha256(w.encode()).hexdigest() in FORBIDDEN_SHA256)
