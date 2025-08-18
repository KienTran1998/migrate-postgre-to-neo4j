
from .lib import build_context_funcs


def build_key(norm_name, norm_type_name):
    if norm_name in [None, "", "NULL", "NaN"]:
        norm_name = "(empty)"
    if norm_type_name in [None, "", "NULL", "NaN"]:
        norm_type_name = "(empty)"
    key = f"({norm_name}, {norm_type_name})"
    return key


def build_context_master(id_,
                         report_type,
                         report_date,
                         report_month,
                         report_quarter,
                         report_year,
                         norm_id,
                         norm_name,
                         norm_type_id,
                         norm_type_name,
                         norm_value,
                         unit_code,
                         unit_id,
                         from_source,
                         created_time,
                         updated_time,
                         location_code,
                         base_period,
                         original_source_ref,
                         industry_codes,
                         **kwargs
                         ):
    key = build_key(norm_name, norm_type_name)
    context_func = build_context_funcs[key]
    args = {"id": id_,
            "report_type": report_type,
            "report_date": report_date,
            "report_month": report_month,
            "report_quarter": report_quarter,
            "report_year": report_year,
            "norm_id": norm_id,
            # "norm_name": norm_name, # commented out to ensure any function that uses this will fail loudly
            "norm_type_id": norm_type_id,
            # "norm_type_name": norm_type_name, # commented out to ensure any function that uses this will fail loudly
            "norm_value": norm_value,
            "unit_code": unit_code,
            "unit_id": unit_id,
            "from_source": from_source,
            "created_time": created_time,
            "updated_time": updated_time,
            "location_code": location_code,
            "base_period": base_period,
            "original_source_ref": original_source_ref,
            "industry_codes": industry_codes}
    return context_func(**args)
