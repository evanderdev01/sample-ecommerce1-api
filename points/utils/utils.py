mileages_points_field_mapping = {
    "case": ["mtype"],
    "member_id": ["member_id"],
    "admin_id": ["admin_id"],
    "issue_date": ["reg_date"],
    "reason": ["title"],
    "available_points_increase": ["amount", "ctype"],
    "available_points_decrease": ["amount", "ctype"],
}

mileages_credits_field_mapping = {
    "issue_date": ["reg_date"],
    "member_id": ["member_id"],
    "increase_amount": ["amount", "ctype"],
    "decrease_amount": ["amount", "ctype"],
    "balance": ["member_emoney"],
    "admin_id": ["admin_id"],
    "admin_name": ["admin_id"],
    "reason": ["title"],
    "case": ["mtype"],

}



