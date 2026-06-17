"""Roster, free agents, mystery bags, chemistry, and belt seed data for Bookerverse."""

# Wrestler row: name, archetype, color, pop, work, charisma, starting_stock, unlocked, costume_variants
# Costume variant = {name, pop_bonus, work_bonus, charisma_bonus, unlock_cost}

# A small, marquee starting roster. Everyone else is signed from the Shop.
STARTING_ROSTER = [
    ("Roman Reigns",   "Tribal Chief",       "#0F172A", 92, 82, 90, 110, True, [{"name":"OTC Suit","pop_bonus":4,"work_bonus":0,"charisma_bonus":4,"unlock_cost":25000}]),
    ("Cody Rhodes",    "American Nightmare",  "#E53935", 82, 84, 84, 60, True, []),
    ("CM Punk",        "Best in the World",   "#0A0A0A", 88, 86, 92, 70, True, []),
    ("The Rock",       "Final Boss",          "#1F2937", 95, 80, 96, 80, True, []),
    ("John Cena",      "Cenation Leader",     "#22C55E", 90, 78, 86, 65, True, []),
    ("Kenny Omega",    "Best Bout Machine",   "#1E3A8A", 78, 95, 78, 55, True, [{"name":"Cleaner","pop_bonus":3,"work_bonus":2,"charisma_bonus":1,"unlock_cost":15000}]),
    ("Bryan Danielson","American Dragon",     "#15803D", 80, 96, 74, 58, True, []),
    ("Rhea Ripley",    "Mami",                "#991B1B", 88, 82, 88, 100, True, [{"name":"Judgment Day","pop_bonus":2,"work_bonus":2,"charisma_bonus":4,"unlock_cost":20000}]),
    ("Becky Lynch",    "The Man",             "#F59E0B", 84, 84, 88, 55, True, []),
    ("Bianca Belair",  "EST",                 "#7C3AED", 80, 86, 80, 50, True, []),
]

# Signable directly from the Shop for cash (Free Agent Market). Many more stars to chase.
MARKET_FREE_AGENTS = [
    ("Will Ospreay",     "Aerial Assassin",       "#06B6D4", 76, 97, 72, 52, False, []),
    ("Stone Cold",       "Texas Rattlesnake",     "#0A0A0A", 93, 82, 92, 70, False, []),
    ("Iron Man",         "Genius Billionaire",    "#B91C1C", 86, 78, 88, 55, False, [{"name":"Mark 85 Suit","pop_bonus":3,"work_bonus":3,"charisma_bonus":1,"unlock_cost":18000}]),
    ("Spider-Man",       "Friendly Neighborhood", "#DC2626", 84, 92, 80, 52, False, [{"name":"Symbiote Suit","pop_bonus":4,"work_bonus":2,"charisma_bonus":-2,"unlock_cost":15000}]),
    ("John Wick",        "Baba Yaga",             "#111827", 78, 90, 70, 48, False, []),
    ("Batman",           "The Dark Knight",       "#1E293B", 85, 88, 78, 55, False, [{"name":"Beware the Batman","pop_bonus":3,"work_bonus":3,"charisma_bonus":0,"unlock_cost":17000},{"name":"Adam West '66","pop_bonus":5,"work_bonus":-2,"charisma_bonus":6,"unlock_cost":12000}]),
    ("Goku",             "Saiyan Warrior",        "#FBC02D", 90, 92, 76, 60, False, [{"name":"Super Saiyan","pop_bonus":4,"work_bonus":4,"charisma_bonus":0,"unlock_cost":22000},{"name":"Ultra Instinct","pop_bonus":6,"work_bonus":6,"charisma_bonus":2,"unlock_cost":50000}]),
    ("Naruto Uzumaki",   "Konoha Hokage",         "#F97316", 82, 86, 80, 50, False, [{"name":"Sage Mode","pop_bonus":3,"work_bonus":4,"charisma_bonus":1,"unlock_cost":18000}]),
    ("Geralt of Rivia",  "White Wolf",            "#475569", 76, 90, 72, 45, False, []),
    ("Master Chief",     "Spartan-117",           "#15803D", 78, 84, 70, 45, False, []),
    ("Kratos",           "God of War",            "#7F1D1D", 90, 84, 78, 58, False, []),
    ("Captain America",  "First Avenger",         "#1E3A8A", 86, 86, 86, 55, False, []),
    ("Wolverine",        "Best at What He Does",  "#FACC15", 88, 88, 80, 60, False, [{"name":"Age of Apocalypse","pop_bonus":4,"work_bonus":3,"charisma_bonus":1,"unlock_cost":20000}]),
    ("Doctor Strange",   "Sorcerer Supreme",      "#7C3AED", 80, 80, 82, 50, False, []),
    ("Hulk",             "Strongest Avenger",     "#15803D", 92, 70, 76, 90, False, [{"name":"World Breaker","pop_bonus":5,"work_bonus":3,"charisma_bonus":-2,"unlock_cost":35000}]),
    ("Thanos",           "Mad Titan",             "#6D28D9", 95, 76, 82, 110, False, []),
    ("Deadpool",         "Merc with a Mouth",     "#B91C1C", 86, 84, 98, 70, False, [{"name":"X-Force","pop_bonus":2,"work_bonus":2,"charisma_bonus":4,"unlock_cost":15000}]),
    ("Mike Tyson",       "Baddest Man",           "#0A0A0A", 90, 82, 80, 75, False, []),
    ("Muhammad Ali",     "The Greatest",          "#FBC02D", 96, 88, 94, 95, False, []),
    ("Bruce Lee",        "Dragon",                "#FACC15", 92, 98, 88, 100, False, []),
    ("Saitama",          "One-Punch Man",         "#FBBF24", 80, 99, 70, 50, False, []),
    ("Eddie Guerrero",   "Latino Heat",           "#15803D", 88, 94, 92, 75, False, []),
    ("Andre the Giant",  "Eighth Wonder",         "#7F1D1D", 92, 70, 82, 80, False, []),
    ("Bret Hart",        "The Hitman",            "#DC2626", 84, 96, 78, 65, False, []),
]

# ---------------- Mystery Bags (gacha) ----------------
BAG_COST = 10000
SHARDS_REQUIRED = 3

MYSTERY_PACKS = [
    {
        "key": "aew", "name": "AEW INVASION", "color": "#C8A24B",
        "blurb": "Elite renegades crash the party.", "type": "wrestler", "cost": BAG_COST,
        "members": [
            ("MJF",                "Salt of the Earth",      "#7F1D1D", 82, 84, 95, 60, False, [{"name":"Devil Mask","pop_bonus":4,"work_bonus":0,"charisma_bonus":4,"unlock_cost":0}]),
            ("Swerve Strickland",  "Whose House",            "#0EA5E9", 80, 90, 84, 55, False, [{"name":"Swerve's House","pop_bonus":4,"work_bonus":2,"charisma_bonus":3,"unlock_cost":0}]),
            ("Jon Moxley",         "Purveyor of Violence",   "#1F2937", 84, 88, 82, 58, False, [{"name":"Death Rider","pop_bonus":3,"work_bonus":4,"charisma_bonus":2,"unlock_cost":0}]),
            ("Orange Cassidy",     "Freshly Squeezed",       "#F59E0B", 78, 82, 88, 48, False, [{"name":"Hands In Pockets","pop_bonus":5,"work_bonus":0,"charisma_bonus":4,"unlock_cost":0}]),
            ("Hangman Page",       "Anxious Millennial",     "#92400E", 78, 90, 76, 52, False, [{"name":"Cowboy Sh*t","pop_bonus":3,"work_bonus":3,"charisma_bonus":2,"unlock_cost":0}]),
            ("Toni Storm",         "Timeless",               "#BE185D", 82, 82, 92, 54, False, [{"name":"Black & White Era","pop_bonus":5,"work_bonus":0,"charisma_bonus":5,"unlock_cost":0}]),
        ],
    },
    {
        "key": "movies", "name": "SILVER SCREEN", "color": "#1E293B",
        "blurb": "Box-office icons step through the ropes.", "type": "wrestler", "cost": BAG_COST,
        "members": [
            ("Rocky Balboa",       "Italian Stallion",       "#991B1B", 84, 80, 86, 55, False, [{"name":"Champ Robe","pop_bonus":4,"work_bonus":2,"charisma_bonus":3,"unlock_cost":0}]),
            ("The Terminator",     "Cybernetic Organism",    "#334155", 86, 78, 70, 58, False, [{"name":"T-800 Endoskeleton","pop_bonus":4,"work_bonus":4,"charisma_bonus":-2,"unlock_cost":0}]),
            ("John Rambo",         "First Blood",            "#3F6212", 82, 82, 72, 52, False, [{"name":"Headband & Bow","pop_bonus":3,"work_bonus":3,"charisma_bonus":1,"unlock_cost":0}]),
            ("Indiana Jones",      "Adventuring Professor",  "#78350F", 80, 80, 84, 50, False, [{"name":"Whip & Fedora","pop_bonus":3,"work_bonus":2,"charisma_bonus":4,"unlock_cost":0}]),
            ("Neo",                "The One",                "#0A0A0A", 84, 90, 76, 56, False, [{"name":"Bullet-Time","pop_bonus":3,"work_bonus":6,"charisma_bonus":1,"unlock_cost":0}]),
            ("Jack Sparrow",       "Captain",                "#A16207", 86, 76, 90, 54, False, [{"name":"Cursed Pirate","pop_bonus":5,"work_bonus":0,"charisma_bonus":5,"unlock_cost":0}]),
        ],
    },
    {
        "key": "70s", "name": "'70s LEGENDS", "color": "#B45309",
        "blurb": "Territory-era pioneers and pop icons.", "type": "wrestler", "cost": BAG_COST,
        "members": [
            ("Ric Flair",          "The Nature Boy",         "#CA8A04", 90, 88, 96, 65, False, [{"name":"Sequin Robe","pop_bonus":4,"work_bonus":1,"charisma_bonus":5,"unlock_cost":0}]),
            ("Dusty Rhodes",       "American Dream",         "#1D4ED8", 88, 80, 92, 58, False, [{"name":"Polka Dots","pop_bonus":4,"work_bonus":0,"charisma_bonus":5,"unlock_cost":0}]),
            ("Harley Race",        "King of the Ring",       "#7F1D1D", 82, 90, 78, 54, False, [{"name":"Royal Crown","pop_bonus":3,"work_bonus":3,"charisma_bonus":2,"unlock_cost":0}]),
            ("Billy Graham",       "Superstar",              "#FBBF24", 84, 74, 90, 52, False, [{"name":"Tie-Dye","pop_bonus":4,"work_bonus":0,"charisma_bonus":4,"unlock_cost":0}]),
            ("Evel Knievel",       "Daredevil",              "#DC2626", 80, 78, 86, 50, False, [{"name":"Star-Spangled Leathers","pop_bonus":5,"work_bonus":1,"charisma_bonus":3,"unlock_cost":0}]),
            ("Pele",               "The King of Football",   "#15803D", 88, 84, 84, 56, False, [{"name":"Selecao #10","pop_bonus":5,"work_bonus":2,"charisma_bonus":2,"unlock_cost":0}]),
        ],
    },
    {
        "key": "80s", "name": "'80s MANIA", "color": "#DB2777",
        "blurb": "Neon, muscles, and rock 'n' wrestling.", "type": "wrestler", "cost": BAG_COST,
        "members": [
            ("Hulk Hogan",         "Real American",          "#FBBF24", 94, 72, 92, 70, False, [{"name":"Hulkamania Tee Rip","pop_bonus":5,"work_bonus":0,"charisma_bonus":4,"unlock_cost":0}]),
            ("Macho Man Savage",   "Macho Madness",          "#7C3AED", 88, 86, 94, 62, False, [{"name":"Cream of the Crop","pop_bonus":4,"work_bonus":2,"charisma_bonus":5,"unlock_cost":0}]),
            ("Ultimate Warrior",   "Parts Unknown",          "#DC2626", 86, 70, 88, 56, False, [{"name":"Face Paint Fury","pop_bonus":5,"work_bonus":1,"charisma_bonus":3,"unlock_cost":0}]),
            ("Roddy Piper",        "Hot Rod",                "#1E3A8A", 84, 84, 90, 54, False, [{"name":"Kilt & Bagpipes","pop_bonus":3,"work_bonus":2,"charisma_bonus":5,"unlock_cost":0}]),
            ("Ricky Steamboat",    "The Dragon",             "#15803D", 80, 94, 78, 52, False, [{"name":"Dragon Robe","pop_bonus":3,"work_bonus":5,"charisma_bonus":1,"unlock_cost":0}]),
            ("Jake Roberts",       "The Snake",              "#334155", 78, 86, 88, 50, False, [{"name":"DDT & Damien","pop_bonus":2,"work_bonus":3,"charisma_bonus":5,"unlock_cost":0}]),
        ],
    },
    {
        "key": "90s", "name": "'90s ATTITUDE", "color": "#0A0A0A",
        "blurb": "The boom period's biggest draws.", "type": "wrestler", "cost": BAG_COST,
        "members": [
            ("Shawn Michaels",     "Heartbreak Kid",         "#06B6D4", 88, 96, 90, 68, False, [{"name":"DX Crotch Chop","pop_bonus":3,"work_bonus":3,"charisma_bonus":4,"unlock_cost":0}]),
            ("The Undertaker",     "The Deadman",            "#111827", 90, 84, 86, 70, False, [{"name":"American Badass","pop_bonus":4,"work_bonus":3,"charisma_bonus":2,"unlock_cost":0}]),
            ("Triple H",           "The Game",               "#52525B", 86, 88, 84, 64, False, [{"name":"Cerebral Assassin","pop_bonus":3,"work_bonus":4,"charisma_bonus":2,"unlock_cost":0}]),
            ("Mick Foley",         "Hardcore Legend",        "#7F1D1D", 82, 80, 88, 54, False, [{"name":"Mankind","pop_bonus":2,"work_bonus":4,"charisma_bonus":4,"unlock_cost":0}]),
            ("Goldberg",           "Who's Next",             "#0A0A0A", 88, 70, 80, 58, False, [{"name":"The Streak","pop_bonus":5,"work_bonus":2,"charisma_bonus":1,"unlock_cost":0}]),
            ("Sting",              "The Icon",               "#1E40AF", 84, 84, 82, 56, False, [{"name":"Crow Sting","pop_bonus":4,"work_bonus":2,"charisma_bonus":4,"unlock_cost":0}]),
        ],
    },
    {
        "key": "00s", "name": "'00s RUTHLESS", "color": "#B91C1C",
        "blurb": "The Ruthless Aggression era stars.", "type": "wrestler", "cost": BAG_COST,
        "members": [
            ("Batista",            "The Animal",             "#52525B", 86, 78, 82, 60, False, [{"name":"Thumbs Down","pop_bonus":4,"work_bonus":2,"charisma_bonus":2,"unlock_cost":0}]),
            ("Edge",               "Rated-R Superstar",      "#7F1D1D", 84, 88, 88, 58, False, [{"name":"Spear Setup","pop_bonus":3,"work_bonus":3,"charisma_bonus":4,"unlock_cost":0}]),
            ("Rey Mysterio",       "Ultimate Underdog",      "#7C3AED", 84, 94, 80, 56, False, [{"name":"619 Mask","pop_bonus":4,"work_bonus":4,"charisma_bonus":1,"unlock_cost":0}]),
            ("Kurt Angle",         "Olympic Hero",           "#DC2626", 80, 96, 82, 56, False, [{"name":"It's True","pop_bonus":2,"work_bonus":5,"charisma_bonus":3,"unlock_cost":0}]),
            ("Brock Lesnar",       "The Beast",              "#1F2937", 90, 82, 74, 72, False, [{"name":"Suplex City","pop_bonus":5,"work_bonus":3,"charisma_bonus":-1,"unlock_cost":0}]),
            ("Randy Orton",        "The Viper",              "#0EA5E9", 84, 88, 84, 58, False, [{"name":"RKO Outta Nowhere","pop_bonus":3,"work_bonus":3,"charisma_bonus":4,"unlock_cost":0}]),
        ],
    },
    {
        "key": "10s", "name": "'10s RECKONING", "color": "#16A34A",
        "blurb": "The reality era's workhorses.", "type": "wrestler", "cost": BAG_COST,
        "members": [
            ("Seth Rollins",       "The Visionary",          "#16A34A", 84, 92, 84, 58, False, [{"name":"Burn It Down","pop_bonus":3,"work_bonus":4,"charisma_bonus":3,"unlock_cost":0}]),
            ("Kevin Owens",        "The Prizefighter",       "#0A0A0A", 80, 86, 88, 52, False, [{"name":"Fight Forever","pop_bonus":2,"work_bonus":3,"charisma_bonus":5,"unlock_cost":0}]),
            ("AJ Styles",          "Phenomenal",             "#DC2626", 84, 96, 80, 60, False, [{"name":"Styles Clash","pop_bonus":3,"work_bonus":5,"charisma_bonus":2,"unlock_cost":0}]),
            ("Finn Balor",         "The Demon",              "#7C3AED", 80, 90, 80, 54, False, [{"name":"Demon King","pop_bonus":4,"work_bonus":3,"charisma_bonus":3,"unlock_cost":0}]),
            ("Asuka",              "The Empress",            "#BE185D", 82, 92, 80, 56, False, [{"name":"Empress Mask","pop_bonus":3,"work_bonus":5,"charisma_bonus":2,"unlock_cost":0}]),
            ("Charlotte Flair",    "The Queen",              "#CA8A04", 84, 88, 86, 58, False, [{"name":"Genetically Superior","pop_bonus":4,"work_bonus":2,"charisma_bonus":4,"unlock_cost":0}]),
        ],
    },
    {
        "key": "20s", "name": "'20s NEW ERA", "color": "#0EA5E9",
        "blurb": "Today's must-see main-eventers.", "type": "wrestler", "cost": BAG_COST,
        "members": [
            ("Gunther",            "The Ring General",       "#1E3A8A", 84, 92, 80, 60, False, [{"name":"Imperium","pop_bonus":3,"work_bonus":5,"charisma_bonus":2,"unlock_cost":0}]),
            ("LA Knight",          "The Megastar",           "#FBBF24", 82, 80, 94, 54, False, [{"name":"YEAH!","pop_bonus":4,"work_bonus":0,"charisma_bonus":6,"unlock_cost":0}]),
            ("Jey Uso",            "Main Event",             "#7C3AED", 84, 82, 88, 56, False, [{"name":"YEET","pop_bonus":5,"work_bonus":1,"charisma_bonus":4,"unlock_cost":0}]),
            ("Damian Priest",      "Senor Money",            "#0A0A0A", 82, 84, 82, 54, False, [{"name":"Punishment","pop_bonus":3,"work_bonus":3,"charisma_bonus":3,"unlock_cost":0}]),
            ("Liv Morgan",         "Revolution",             "#BE185D", 80, 80, 88, 52, False, [{"name":"Liv Morgan Revolution","pop_bonus":4,"work_bonus":1,"charisma_bonus":5,"unlock_cost":0}]),
            ("Jade Cargill",       "The Storm",              "#15803D", 84, 78, 86, 58, False, [{"name":"That B*tch","pop_bonus":5,"work_bonus":1,"charisma_bonus":4,"unlock_cost":0}]),
        ],
    },
]

# ---------------- Chemistry (rivalries & dream matches) ----------------
# Keyed by a sorted slug pair. Positive = electric matchup/grudge (quality bonus),
# negative = poor stylistic chemistry (quality penalty). Applied when they OPPOSE.
CHEMISTRY = {
    ("cody-rhodes", "roman-reigns"):       {"label": "Bloodline Saga", "bonus": 0.7},
    ("cm-punk", "roman-reigns"):           {"label": "Best vs Tribal Chief", "bonus": 0.6},
    ("cm-punk", "cody-rhodes"):            {"label": "Bad Blood", "bonus": 0.5},
    ("john-cena", "the-rock"):             {"label": "Once in a Lifetime", "bonus": 0.7},
    ("bryan-danielson", "kenny-omega"):    {"label": "Dream Match", "bonus": 0.8},
    ("becky-lynch", "bianca-belair"):      {"label": "Main Event Rivalry", "bonus": 0.6},
    ("becky-lynch", "rhea-ripley"):        {"label": "Title Grudge", "bonus": 0.5},
    ("shawn-michaels", "bret-hart"):       {"label": "Iron Man Classic", "bonus": 0.8},
    ("the-undertaker", "shawn-michaels"):  {"label": "Streak Epic", "bonus": 0.8},
    ("stone-cold", "the-rock"):            {"label": "Attitude Era", "bonus": 0.8},
    ("ric-flair", "dusty-rhodes"):         {"label": "NWA War", "bonus": 0.7},
    ("ricky-steamboat", "ric-flair"):      {"label": "Five-Star Trilogy", "bonus": 0.9},
    ("rey-mysterio", "eddie-guerrero"):    {"label": "Familia Drama", "bonus": 0.7},
    ("goku", "saitama"):                   {"label": "Power Fantasy", "bonus": 0.6},
    ("batman", "deadpool"):                {"label": "Tonal Whiplash", "bonus": -0.5},
    ("master-chief", "doctor-strange"):    {"label": "Stylistic Clash", "bonus": -0.4},
    ("andre-the-giant", "saitama"):        {"label": "Awkward Pairing", "bonus": -0.4},
}

# ---------------- Tag-team synergy ----------------
# Sorted slug pair on the SAME side -> quality/score bonus.
TAG_TEAMS = {
    ("hangman-page", "kenny-omega"):     {"label": "Hangman & Omega", "bonus": 0.8},
    ("jey-uso", "roman-reigns"):         {"label": "The Bloodline", "bonus": 0.7},
    ("cody-rhodes", "kenny-omega"):      {"label": "American Elite", "bonus": 0.5},
    ("becky-lynch", "bianca-belair"):    {"label": "Unlikely Allies", "bonus": 0.5},
    ("seth-rollins", "roman-reigns"):    {"label": "The Shield", "bonus": 0.8},
    ("edge", "randy-orton"):             {"label": "Rated-RKO", "bonus": 0.7},
    ("matt-hardy", "jeff-hardy"):        {"label": "Hardy Boyz", "bonus": 0.7},
    ("the-rock", "john-cena"):           {"label": "Once in a Lifetime Tag", "bonus": 0.6},
}

# ---------------- Championships ----------------
# type: "singles" (1 holder) | "tag" (2 holders)
DEFAULT_BELTS = [
    {"name": "World Heavyweight", "type": "singles", "champ": "Roman Reigns"},
    {"name": "Women's World",     "type": "singles", "champ": "Rhea Ripley"},
]

# Buyable belts to expand your card. Custom belts can also be created.
BUYABLE_BELTS = [
    {"key": "ic",         "name": "Intercontinental",   "type": "singles", "cost": 18000},
    {"key": "us",         "name": "United States",      "type": "singles", "cost": 15000},
    {"key": "tv",         "name": "Television",         "type": "singles", "cost": 12000},
    {"key": "tag",        "name": "World Tag Team",     "type": "tag",     "cost": 35000},
    {"key": "womens-tag", "name": "Women's Tag Team",   "type": "tag",     "cost": 30000},
]

BELT_TYPE_COST = {"singles": 20000, "tag": 35000}

# =====================================================================
#  DEEPER GAMEPLAY TUNING  (injuries, contracts, morale, objectives, draft)
# =====================================================================

# Per-stipulation chance (per wrestler, per match) of picking up an injury.
INJURY_RISK = {
    "Singles": 0.030, "Tag Team": 0.035, "Triple Threat": 0.050,
    "Steel Cage": 0.090, "Title Match": 0.045,
}
# (severity, label, min_weeks, max_weeks, weight)
INJURY_TABLE = [
    ("minor", "Tweaked knee",   2, 3, 46),
    ("minor", "Bruised ribs",   2, 4, 30),
    ("major", "Torn muscle",    4, 7, 16),
    ("major", "Concussion",     5, 9, 8),
]

# Contracts
CONTRACT_MIN_WEEKS = 18
CONTRACT_MAX_WEEKS = 44
RENEW_WEEKS = 26            # how many weeks a renewal adds

# Draft (prospect class)
DRAFT_INTERVAL = 12        # a fresh draft class appears every N weeks
DRAFT_CLASS_SIZE = 4

PROSPECT_FIRST = ["Axel", "Vince", "Dex", "Kaiser", "Riot", "Cyrus", "Bronco", "Zane",
                  "Maddox", "Rook", "Titus", "Lance", "Jagger", "Nyx", "Vega", "Cobra",
                  "Dash", "Hex", "Onyx", "Blaze", "Crux", "Rye", "Talon", "Vox"]
PROSPECT_LAST = ["Stone", "Vain", "Cross", "Knight", "Steele", "Vex", "Reign", "Blaze",
                 "Frost", "Savage", "Drake", "Wilde", "Thorn", "Volt", "Quake", "Ryker",
                 "Mane", "Slate", "Fury", "Holt", "Vance", "Kane", "Royce", "Storm"]
PROSPECT_ARCHETYPES = ["Rookie Phenom", "Indie Darling", "Hometown Hero", "Masked Marvel",
                       "Brawling Bruiser", "Technical Wizard", "High-Risk Daredevil",
                       "Powerhouse Prospect", "Charismatic Upstart"]
PROSPECT_COLORS = ["#7C3AED", "#DC2626", "#0EA5E9", "#16A34A", "#FBBF24", "#0A0A0A",
                   "#BE185D", "#B45309", "#1E3A8A", "#15803D", "#0EA5E9", "#92400E"]

# Faction perks (chosen at creation). Each gives a small in-ring edge.
FACTION_PERKS = {
    "stable_power":  {"label": "Strength in Numbers", "desc": "+ score when 2+ members team up."},
    "mic_masters":   {"label": "Mic Masters",          "desc": "+ promo impact for members."},
    "iron_men":      {"label": "Iron Men",             "desc": "Members get injured less often."},
}
FACTION_COLORS = ["#7C3AED", "#DC2626", "#0EA5E9", "#16A34A", "#FBBF24", "#BE185D", "#B45309", "#1E3A8A"]

# Weekly objective templates: (key, desc, reward_cash, reward_fans)
OBJECTIVE_POOL = [
    ("book_3_matches",    "Book at least 3 matches on the card",       2000, 60),
    ("four_star_main",    "Earn 4\u2605+ in the Main Event",            3500, 120),
    ("title_defense",     "Put a championship on the line",             3000, 90),
    ("cut_promo",         "Feature at least one promo segment",         1500, 50),
    ("faction_match",     "Book a match featuring a faction member",    2000, 70),
    ("clean_sweep_4star", "Land two 4\u2605+ matches in one night",      4000, 140),
    ("steel_cage",        "Book a Steel Cage match",                    2500, 80),
    ("underdog",          "Have your opener score 4\u2605+",             2500, 75),
]
