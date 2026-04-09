benefits_field_mapping = {
    'benefit_no': ['no'],
    'use_benefit': ['event_use'],
    'benefit_name': ['event_name'],
    'benefit_division': ['event_type'],
    'benefit_start_date': ['event_begin'],
    'benefit_end_date': ['event_finish'],
    'use_group_binding': ['event_obj'],
    'created_date': ['reg_date'],
}

benefits_additional_field_mapping = {
    **benefits_field_mapping,
    'created_date': ['reg_date'],
    'period_sale': ['event_round', 'event_per'],
}
