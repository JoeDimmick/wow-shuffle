"""
WoW TBC Adamantite Shuffle & Cooking - Configuration
Item groupings, prospect yield rates, DE rates, and cooking recipes.
"""

# Item Groups for categorization and display
ITEM_GROUPS = {
    "Ore": [
        "Adamantite Ore",
    ],
    "Enchanting Mats": [
        "Arcane Dust",
        "Lesser Planar Essence",
        "Greater Planar Essence",
        "Small Prismatic Shard",
        "Large Prismatic Shard",
    ],
    "Blue Gems (Uncut)": [
        "Living Ruby",
        "Star of Elune",
        "Noble Topaz",
        "Nightseye",
        "Dawnstone",
        "Talasite",
    ],
    "Living Ruby Cuts": [
        "Bold Living Ruby",
        "Bright Living Ruby",
        "Delicate Living Ruby",
        "Flashing Living Ruby",
        "Runed Living Ruby",
        "Subtle Living Ruby",
        "Teardrop Living Ruby",
    ],
    "Star of Elune Cuts": [
        "Lustrous Star of Elune",
        "Solid Star of Elune",
        "Sparkling Star of Elune",
        "Stormy Star of Elune",
    ],
    "Noble Topaz Cuts": [
        "Glinting Noble Topaz",
        "Inscribed Noble Topaz",
        "Luminous Noble Topaz",
        "Potent Noble Topaz",
        "Veiled Noble Topaz",
        "Wicked Noble Topaz",
    ],
    "Nightseye Cuts": [
        "Glowing Nightseye",
        "Royal Nightseye",
        "Shifting Nightseye",
        "Sovereign Nightseye",
        "Balanced Nightseye",
        "Infused Nightseye",
    ],
    "Dawnstone Cuts": [
        "Brilliant Dawnstone",
        "Gleaming Dawnstone",
        "Great Dawnstone",
        "Mystic Dawnstone",
        "Rigid Dawnstone",
        "Smooth Dawnstone",
        "Thick Dawnstone",
    ],
    "Talasite Cuts": [
        "Dazzling Talasite",
        "Enduring Talasite",
        "Jagged Talasite",
        "Radiant Talasite",
        "Steady Talasite",
    ],
    "Green Gems": [
        "Blood Garnet",
        "Shadow Draenite",
        "Golden Draenite",
        "Flame Spessarite",
        "Azure Moonstone",
        "Deep Peridot",
    ],
    "Crafted Rings": [
        "Azure Moonstone Ring",
        "Golden Draenite Ring",
        "Thick Adamantite Band",
        "Heavy Adamantite Ring",
    ],
    "Other Materials": [
        "Adamantite Powder",
        "Fel Iron Bar",
        "Adamantite Bar",
        "Primal Earth",
        "Mercurial Adamantite",
    ],
    # =========================================================================
    # TBC Cooking (all in one category for single Auctionator export)
    # =========================================================================
    "Cooking": [
        # Meat & Fish (raw ingredients)
        "Clefthoof Meat",
        "Warped Flesh",
        "Talbuk Venison",
        "Ravager Flesh",
        "Basilisk Flesh",
        "Chunk o' Basilisk",
        "Serpent Flesh",
        "Jaggal Clam Meat",
        "Spotted Feltail",
        "Golden Darter",
        "Icefin Bluefish",
        "Huge Spotted Feltail",
        "Figluster's Mudfish",
        "Zangarian Sporefish",
        "Bloodfin Catfish",
        # Cooked Food
        "Roasted Clefthoof",
        "Warp Burger",
        "Talbuk Steak",
        "Spicy Hot Talbuk",
        "Ravager Dog",
        "Blackened Basilisk",
        "Crunchy Serpent",
        "Feltail Delight",
        "Golden Fish Sticks",
        "Poached Bluefish",
        "Grilled Mudfish",
        "Blackened Sporefish",
        "Broiled Bloodfin",
    ],
}

# Mapping of cut gems back to their uncut base gem
CUT_TO_UNCUT = {
    # Living Ruby cuts
    "Bold Living Ruby": "Living Ruby",
    "Bright Living Ruby": "Living Ruby",
    "Delicate Living Ruby": "Living Ruby",
    "Flashing Living Ruby": "Living Ruby",
    "Runed Living Ruby": "Living Ruby",
    "Subtle Living Ruby": "Living Ruby",
    "Teardrop Living Ruby": "Living Ruby",
    # Star of Elune cuts
    "Lustrous Star of Elune": "Star of Elune",
    "Solid Star of Elune": "Star of Elune",
    "Sparkling Star of Elune": "Star of Elune",
    "Stormy Star of Elune": "Star of Elune",
    # Noble Topaz cuts
    "Glinting Noble Topaz": "Noble Topaz",
    "Inscribed Noble Topaz": "Noble Topaz",
    "Luminous Noble Topaz": "Noble Topaz",
    "Potent Noble Topaz": "Noble Topaz",
    "Veiled Noble Topaz": "Noble Topaz",
    "Wicked Noble Topaz": "Noble Topaz",
    # Nightseye cuts
    "Glowing Nightseye": "Nightseye",
    "Royal Nightseye": "Nightseye",
    "Shifting Nightseye": "Nightseye",
    "Sovereign Nightseye": "Nightseye",
    "Balanced Nightseye": "Nightseye",
    "Infused Nightseye": "Nightseye",
    # Dawnstone cuts
    "Brilliant Dawnstone": "Dawnstone",
    "Gleaming Dawnstone": "Dawnstone",
    "Great Dawnstone": "Dawnstone",
    "Mystic Dawnstone": "Dawnstone",
    "Rigid Dawnstone": "Dawnstone",
    "Smooth Dawnstone": "Dawnstone",
    "Thick Dawnstone": "Dawnstone",
    # Talasite cuts
    "Dazzling Talasite": "Talasite",
    "Enduring Talasite": "Talasite",
    "Jagged Talasite": "Talasite",
    "Radiant Talasite": "Talasite",
    "Steady Talasite": "Talasite",
}

# Prospect yield rates per 5 Adamantite Ore
PROSPECT_YIELDS = {
    # Green gems (each type has equal chance)
    "green_gems_per_5_ore": 0.9,  # Total green gems expected per 5 ore
    "green_gem_types": 6,          # Number of green gem types (equal distribution)

    # Blue gems (each type has equal chance)
    "blue_gems_per_5_ore": 0.15,   # Total blue gems expected per 5 ore
    "blue_gem_types": 6,           # Number of blue gem types (equal distribution)

    # Adamantite Powder
    "powder_per_5_ore": 0.05,      # Adamantite Powder per 5 ore
}

# Disenchant rates for green quality rings (level 60-70 TBC items)
DE_RATES = {
    "Arcane Dust": {
        "chance": 0.75,
        "min_qty": 1,
        "max_qty": 3,
        "avg_qty": 2.0,  # Average of 1-3
    },
    "Lesser Planar Essence": {
        "chance": 0.20,
        "min_qty": 1,
        "max_qty": 2,
        "avg_qty": 1.5,  # Average of 1-2
    },
    "Small Prismatic Shard": {
        "chance": 0.05,
        "min_qty": 1,
        "max_qty": 1,
        "avg_qty": 1.0,
    },
}

# Crafted ring recipes with material costs
RING_RECIPES = {
    "Azure Moonstone Ring": {
        "skill_required": 320,
        "materials": {
            "Azure Moonstone": 1,
            "Adamantite Bar": 1,
        },
    },
    "Golden Draenite Ring": {
        "skill_required": 320,
        "materials": {
            "Golden Draenite": 1,
            "Adamantite Bar": 1,
        },
    },
    "Thick Adamantite Band": {
        "skill_required": 325,
        "materials": {
            "Adamantite Bar": 2,
        },
    },
    "Heavy Adamantite Ring": {
        "skill_required": 335,
        "materials": {
            "Adamantite Bar": 1,
            "Mercurial Adamantite": 1,
        },
    },
}

# TBC Cooking Recipes with material costs
COOKING_RECIPES = {
    # Stamina food
    "Roasted Clefthoof": {
        "skill_required": 325,
        "materials": {"Clefthoof Meat": 1},
        "buff": "+20 Stamina, +20 Spirit",
    },
    "Talbuk Steak": {
        "skill_required": 325,
        "materials": {"Talbuk Venison": 1},
        "buff": "+20 Stamina, +20 Spirit",
    },
    "Feltail Delight": {
        "skill_required": 300,
        "materials": {"Spotted Feltail": 1},
        "buff": "+20 Stamina, +20 Spirit",
    },
    # Attack Power food
    "Ravager Dog": {
        "skill_required": 300,
        "materials": {"Ravager Flesh": 1},
        "buff": "+40 Attack Power, +20 Spirit",
    },
    "Grilled Mudfish": {
        "skill_required": 320,
        "materials": {"Figluster's Mudfish": 1},
        "buff": "+20 Agility, +20 Spirit",
    },
    "Warp Burger": {
        "skill_required": 325,
        "materials": {"Warped Flesh": 1},
        "buff": "+20 Agility, +20 Spirit",
    },
    "Spicy Hot Talbuk": {
        "skill_required": 325,
        "materials": {"Talbuk Venison": 1, "Hot Spices": 1},
        "buff": "+20 Hit Rating, +20 Spirit",
    },
    # Spell Power food
    "Blackened Basilisk": {
        "skill_required": 315,
        "materials": {"Chunk o' Basilisk": 1},
        "buff": "+23 Spell Damage, +20 Spirit",
    },
    "Poached Bluefish": {
        "skill_required": 320,
        "materials": {"Icefin Bluefish": 1},
        "buff": "+23 Spell Damage, +20 Spirit",
    },
    "Crunchy Serpent": {
        "skill_required": 335,
        "materials": {"Serpent Flesh": 1},
        "buff": "+23 Spell Damage, +20 Spirit",
    },
    # Healing/MP5 food
    "Golden Fish Sticks": {
        "skill_required": 325,
        "materials": {"Golden Darter": 1},
        "buff": "+44 Healing, +20 Spirit",
    },
    "Blackened Sporefish": {
        "skill_required": 310,
        "materials": {"Zangarian Sporefish": 1},
        "buff": "+20 Stamina, +8 MP5",
    },
    "Broiled Bloodfin": {
        "skill_required": 300,
        "materials": {"Bloodfin Catfish": 1},
        "buff": "+8 MP5",
    },
}

# Helper to get item's group
def get_item_group(item_name: str) -> str:
    """Return the group name for a given item, or 'Unknown' if not found."""
    for group_name, items in ITEM_GROUPS.items():
        if item_name in items:
            return group_name
    return "Unknown"

# Get all tracked items as a flat list
def get_all_items() -> list:
    """Return a flat list of all tracked items."""
    items = []
    for group_items in ITEM_GROUPS.values():
        items.extend(group_items)
    return items

# Group colors for dashboard display
GROUP_COLORS = {
    "Ore": "#8B4513",                    # Brown
    "Enchanting Mats": "#9932CC",         # Purple
    "Blue Gems (Uncut)": "#4169E1",       # Royal Blue
    "Living Ruby Cuts": "#DC143C",        # Crimson
    "Star of Elune Cuts": "#87CEEB",      # Sky Blue
    "Noble Topaz Cuts": "#FF8C00",        # Dark Orange
    "Nightseye Cuts": "#483D8B",          # Dark Slate Blue
    "Dawnstone Cuts": "#FFD700",          # Gold
    "Talasite Cuts": "#32CD32",           # Lime Green
    "Green Gems": "#228B22",              # Forest Green
    "Crafted Rings": "#C0C0C0",           # Silver
    "Other Materials": "#808080",         # Gray
    # Cooking color
    "Cooking": "#CD853F",                 # Peru (tan/brown)
    "Unknown": "#A9A9A9",                 # Dark Gray
}
