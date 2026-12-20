"""Brand settings for lettergifts.in. Edit here to change look or voice."""

BRAND_LABEL = "LETTER GIFT"          # tracked caps at the top of every card
HANDLE = "lettergifts.in"            # footer, left
FOOTER_CTA = "Write yours"           # footer, right (an arrow is drawn after it)

# Card size: 4:5 portrait, same as the brand's existing carousel
WIDTH, HEIGHT = 1080, 1350

# Palette sampled from the brand's existing post (approximate)
PARCHMENT = "#F1EBE1"
INK = "#341E1C"
BURGUNDY = "#8D2E33"
WAX = "#943135"
PAPER = "#FBF4E8"
BACK_SHEET = "#DBB5B3"

# Themes used only if the content bank runs out and an ANTHROPIC_API_KEY is set
CONTENT_PILLARS = [
    "the message you typed and deleted a hundred times",
    "things you never told them properly",
    "a letter for their birthday",
    "a letter for an anniversary",
    "saying sorry in words that actually feel sincere",
    "thanking your mother or father for something small they did",
    "a letter to a best friend who stayed",
    "missing someone who lives far away",
    "a first confession of love",
    "a letter to your partner after a hard week",
    "why a text is not enough for the feelings that matter",
    "a letter you would want to find on a bad day",
]

# Niche hashtags (generic ones like #love get buried)
BASE_HASHTAGS = [
    "#digitalletter", "#personalisedgifts", "#loveletter",
    "#giftsforher", "#giftsforhim", "#anniversarygift", "#lettergifts",
]

CLAUDE_MODEL = "claude-sonnet-5-5"
