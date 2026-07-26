"""
Project Configuration
"""

# Allowed Shapes

ALLOWED_SHAPES = [
    "ASSCHER",
    "CUSHION BRILLIANT",
    "CUSHION MODIFIED",
    "HEART",
    "MARQUISE",
    "ROUND",
    "PEAR",
    "RADIANT",
    "SQUARE RADIANT",
    "PRINCESS",
    "EMERALD",
    "OVAL",
]

# Allowed Colors

ALLOWED_COLORS = [
    "D",
    "E",
    "F",
    "G",
]

# Allowed Cut / Polish / Symmetry

ALLOWED_FINISH = [
    "",
    "EX",
    "ID",
    "8X",
]

# Ratio Rules

RATIO_RULES = {

    "ASSCHER": (1.00,1.07),

    "ROUND": (1.00,1.05),

    "EMERALD": (1.37,1.50),

    "PEAR": (1.48,1.62),

    "RADIANT": (1.38,1.50),

    "MARQUISE": (1.85,2.00),

    "CUSHION BRILLIANT": (1.30,1.55),

    "CUSHION MODIFIED": (1.00,1.10),

    "PRINCESS": (1.00,1.07),

    "HEART": (0.85,0.95),

    "OVAL": (1.00,1.10),

    "SQUARE RADIANT": (1.00,1.10),
}