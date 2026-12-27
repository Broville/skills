# Accepted YouTube URL Forms

Accept only an exact 11-character ASCII video ID or a URL with the exact host youtube.com, www.youtube.com, m.youtube.com, or youtu.be. Supported routes are /watch?v=ID, /shorts/ID, /embed/ID, /v/ID and the short-host /ID; query extras may be ignored except duplicate v values are rejected. The parser accepts bare recognized host prefixes with an added https scheme. Reject userinfo, lookalike/embedded hosts, wrong schemes/ports, malformed path and video IDs, and do not parse arbitrary surrounding text via regex fallback.

Use a synthetic 11-character ID for offline parser tests. Access, captions and copyright are independently verified; a syntactically valid video ID is not proof that a video or permitted transcript exists.
