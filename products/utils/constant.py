
"""
Product option types:
2A => Combo Box
3A => radio button
3B => radio button + line break";
4A => Area input
4B => Text input
5A => color chip
5B => Text Chip
"""

CONST_MAPPING_PRODUCT_OPTION_TYPE = {
    "2A": "S",
    "3A": "R",
    "3B": "R",
    "5A": "P",
    "5B": "B"
}

CONST_MAPPING_PRODUCT_OPTION_TYPE_REVERSE = {
    "S": "2A",
    "R": "3A",
    "P": "5A",
    "B": "5B"
}

CONST_MAPPING_PRODUCT_ADDITIONAL_OPTION_TYPE = {
    "4A": "ADDITIONAL_OPTION",  # ADDITIONAL_OPTION -> no neeed mapping
    "4B": "ADDITIONAL_OPTION"
}

CONST_MAPPING_PRODUCT_ADDITIONAL_OPTION_TYPE_REVERSE = {
    "ADDITIONAL_OPTION": "4A"   # ADDITIONAL_OPTION -> no neeed mapping
}
