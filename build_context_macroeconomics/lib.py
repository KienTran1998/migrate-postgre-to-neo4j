import datetime
import math


def build_context_0(**kwargs):
    """
    Creates a natural language description in Vietnamese from metric data.
    """
    # Baked-in values as per instructions
    norm_name = ""
    norm_type_name = "Cán cân thương mại"

    # Use norm_type_name as the primary identifier if norm_name is empty
    metric_name = norm_type_name if norm_type_name else norm_name

    # Retrieve values from kwargs
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    industry_code = kwargs.get("industry_code")

    # Handle unusable metric if unit_code is missing
    if unit_code is None or unit_code == "":
        return f"{metric_name}: Chỉ số này không thể sử dụng do thiếu mã đơn vị."

    # Determine cadence and time period string
    time_str = ""
    cadence_str = ""
    if report_type == 1:
        cadence_str = "hàng ngày"
        report_day = kwargs.get("report_day")
        report_month = kwargs.get("report_month")
        time_str = f"ngày {report_day} tháng {report_month} năm {report_year}"
    elif report_type == 2:
        cadence_str = "hàng tháng"
        report_month = kwargs.get("report_month")
        time_str = f"tháng {report_month} năm {report_year}"
    elif report_type == 3:
        cadence_str = "hàng quý"
        report_quarter = kwargs.get("report_quarter")
        if report_quarter is None:
            raise ValueError(
                "report_type is quarterly (3) but report_quarter is missing.")

        if isinstance(report_quarter, str):
            try:
                report_quarter = int(report_quarter)
            except (ValueError, TypeError):
                raise ValueError(f"Invalid report_quarter: {report_quarter}")

        match report_quarter:
            case 6:
                time_str = f"6 tháng đầu năm {report_year}"
            case 9:
                time_str = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_str = f"quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    elif report_type == 4:
        cadence_str = "hàng năm"
        time_str = f"năm {report_year}"

    # Build industry part if present
    industry_str = f" cho ngành {industry_code}" if industry_code else ""

    # Handle NULL value case
    if norm_value is None:
        return (
            f"{metric_name}{industry_str} {time_str} có giá trị không xác định. "
            f"Số liệu này được cập nhật {cadence_str}."
        )

    # Handle numeric value cases (positive, negative, zero)
    verb = "đạt" if norm_value > 0 else "là"
    # Format number to have commas and remove trailing .0
    formatted_value = f"{norm_value:,.2f}".rstrip('0').rstrip('.')

    # Add unit only if it's meaningful
    unit_display = f" {unit_code}" if unit_code and unit_code != "No Unit Used" else ""

    # Assemble the final description
    description = (
        f"{metric_name}{industry_str} {time_str} {verb} {formatted_value}{unit_display}. "
        f"Số liệu này được cập nhật {cadence_str}."
    )

    return description


def build_context_1(**kwargs):
    """
    Creates a natural language description in Vietnamese for a specific economic norm.
    """
    # Baked-in variables as per requirements
    norm_name = "Tổng nguồn thu ngân sách nhà nước (dự toán)"
    norm_type_name = "Cân đối Ngân sách Nhà nước"

    # Retrieve variables from kwargs
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    report_quarter = kwargs.get("report_quarter")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    industry_code = kwargs.get("industry_code")

    # Handle cases where unit_code is missing, making the metric unusable
    if unit_code is None or unit_code == "":
        return "Chỉ số này không khả dụng do thiếu mã đơn vị."

    # Determine the update frequency (cadence) from report_type
    cadence_map = {
        1: "hàng ngày",
        2: "hàng tháng",
        3: "hàng quý",
        4: "hàng năm"
    }
    cadence_str = cadence_map.get(report_type, "")

    # Dynamically build the time period string
    time_str = ""
    if report_type == 4:  # Yearly
        time_str = f"năm {report_year}"
    elif report_type == 3:  # Quarterly with special cumulative cases
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports")
        if isinstance(report_quarter, str):
            report_quarter = int(report_quarter)

        match report_quarter:
            case 6:
                time_str = f"6 tháng đầu năm {report_year}"
            case 9:
                time_str = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_str = f"Quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    # Other report types can be added here if needed

    # Handle NULL (unknown) values
    if norm_value is None:
        return (f"Dữ liệu cho chỉ tiêu {norm_name} của {time_str} chưa được công bố. "
                f"Chỉ tiêu này thuộc {norm_type_name} và được cập nhật {cadence_str}.")

    # Process and format the value (convert from VNĐ to Tỷ VNĐ)
    value_in_billions = norm_value / 1_000_000_000
    value_str = f"{value_in_billions:,.0f}".replace(",", ".")
    unit_str = "tỷ VNĐ"

    # Incorporate industry code if present
    industry_phrase = f" trong ngành {industry_code}" if industry_code else ""

    # Assemble the final natural language description
    description = (
        f"Dự toán {norm_name}{industry_phrase} cho {time_str} là {value_str} {unit_str}. "
        f"Chỉ tiêu này thuộc {norm_type_name} và được cập nhật {cadence_str}."
    )

    return description


def build_context_10(**kwargs):
    """
    Creates a natural language description in Vietnamese for the financial metric
    "Chi bổ sung quỹ dự trữ tài chính (dự toán)".
    """
    # Baked-in variables as per requirements
    norm_name = "Chi bổ sung quỹ dự trữ tài chính (dự toán)"
    norm_type_name = "Cân đối Ngân sách Nhà nước"

    # Retrieve variables from kwargs
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    location_code = kwargs.get("location_code")
    industry_code = kwargs.get("industry_code")
    report_quarter = kwargs.get("report_quarter")

    # Rule: Check for unusable unit_code
    if unit_code is None or unit_code == "":
        return "Số liệu này không thể sử dụng do thiếu mã đơn vị."

    # Build location string
    location_str = ""
    if industry_code:
        location_map = {"VN": "tại Việt Nam"}
        location_part = location_map.get(
            location_code, f"tại {location_code}" if location_code else "")
        location_str = f"của ngành {industry_code} {location_part}".strip()
    elif location_code:
        location_map = {"VN": "của Việt Nam"}
        location_str = location_map.get(location_code, f"của {location_code}")

    # Build time period and cadence string
    cadence_map = {1: "hàng ngày", 2: "hàng tháng",
                   3: "hàng quý", 4: "hàng năm"}
    cadence_vi = cadence_map.get(report_type)
    if not cadence_vi:
        raise ValueError(f"Invalid report_type: {report_type}")

    period_str = f"cho năm {report_year}"
    if report_type == 3:  # Quarterly logic
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports (type 3)")
        if isinstance(report_quarter, str):
            try:
                report_quarter = int(report_quarter)
            except (ValueError, TypeError):
                raise ValueError(
                    f"Invalid report_quarter format: {report_quarter}")

        match report_quarter:
            case 6:
                period_str = f"lũy kế 6 tháng đầu năm {report_year}"
            case 9:
                period_str = f"lũy kế 9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                period_str = f"trong Quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")

    # Build value string
    if norm_value is None:
        value_part = "có giá trị không xác định"
    else:
        # Handle special unit conversion instruction
        if unit_code and "convert to Tỷ VNĐ" in unit_code:
            value = norm_value / 1_000_000_000
            unit = "tỷ VNĐ"
        else:
            value = norm_value
            unit = unit_code

        # Format number for Vietnamese locale (e.g., 1.000.000)
        if value == int(value):
            formatted_num = f"{int(value):,}".replace(",", ".")
        else:
            formatted_num = f"{value:,.2f}".replace(
                ",", "X").replace(".", ",").replace("X", ".")
        value_part = f"là {formatted_num} {unit}"

    # Assemble the final description
    desc_part1 = f"{norm_name} {location_str} {period_str} {value_part}.".replace(
        "  ", " ").strip()
    desc_part2 = f"Đây là một chỉ số thuộc {norm_type_name}, được cập nhật {cadence_vi}."

    return f"{desc_part1} {desc_part2}"


def build_context_100(**kwargs):
    """
    Creates a natural language description in Vietnamese for an economic norm.

    This function uses hardcoded norm_name and norm_type_name and dynamically
    builds the description based on time period, value, and other metadata
    provided in the kwargs.
    """
    # Baked-in variables as required
    norm_name = "Điện tử máy tính"
    norm_type_name = "Nhập khẩu/xuất khẩu"

    # Retrieve values from kwargs
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    industry_code = kwargs.get("industry_code")

    # Handle NULL norm_value
    if norm_value is None:
        return f"Giá trị cho chỉ số {norm_type_name.lower()} mặt hàng {norm_name.lower()} chưa có."

    # Handle missing unit_code
    if unit_code is None or unit_code == "":
        return "Chỉ số này không thể sử dụng do thiếu mã đơn vị."

    # Determine cadence and time period based on report_type
    time_period = ""
    cadence = ""

    if isinstance(report_type, str):
        report_type = int(report_type)

    if report_type == 1:  # daily
        cadence = "hàng ngày"
        report_day = kwargs.get("report_day")
        report_month = kwargs.get("report_month")
        time_period = f"ngày {report_day} tháng {report_month} năm {report_year}"
    elif report_type == 2:  # monthly
        cadence = "hàng tháng"
        report_month = kwargs.get("report_month")
        time_period = f"tháng {report_month} năm {report_year}"
    elif report_type == 3:  # quarterly
        cadence = "hàng quý"
        report_quarter = kwargs.get("report_quarter")
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports")
        if isinstance(report_quarter, str):
            report_quarter = int(report_quarter)

        match report_quarter:
            case 6:
                time_period = f"6 tháng đầu năm {report_year}"
            case 9:
                time_period = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_period = f"Quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    elif report_type == 4:  # yearly
        cadence = "hàng năm"
        time_period = f"năm {report_year}"
    else:
        raise ValueError(f"Invalid report_type: {report_type}")

    # Format value to use dot as a thousands separator for Vietnamese locale
    formatted_value = f"{norm_value:,.2f}".replace(",", ".")

    # Incorporate industry_code if present
    industry_part = ""
    if industry_code:
        industry_part = f"cho ngành {industry_code} "

    # Assemble the final description
    description = (
        f"Trong {time_period}, giá trị {norm_type_name.lower()} "
        f"mặt hàng {norm_name.lower()} {industry_part}là {formatted_value} {unit_code}. "
        f"Số liệu được cập nhật {cadence}."
    )

    return description.replace("  ", " ").strip()


def build_context_101(**kwargs):
    """
    Creates a natural language description in Vietnamese for a given metric.
    """
    # Baked-in variables as per requirements
    norm_name = "Máy móc thiết bị"
    norm_type_name = "Nhập khẩu/xuất khẩu"

    # Extract data from kwargs
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    industry_code = kwargs.get("industry_code")

    # Requirement: Handle cases where unit_code is missing
    if unit_code is None or unit_code == "":
        return "Chỉ số này không sử dụng được do thiếu mã đơn vị."

    # Requirement: Generate "cadence" from "report_type"
    cadence_map = {
        1: "hàng ngày",
        2: "hàng tháng",
        3: "hàng quý",
        4: "hàng năm"
    }
    cadence_text = cadence_map.get(report_type)
    if not cadence_text:
        raise ValueError(f"Invalid report_type: {report_type}")

    # Build the time period string based on report type
    time_period_text = ""
    if report_type == 1:  # Daily
        report_day = kwargs.get("report_day")
        report_month = kwargs.get("report_month")
        time_period_text = f"vào ngày {report_day} tháng {report_month} năm {report_year}"
    elif report_type == 2:  # Monthly
        report_month = kwargs.get("report_month")
        time_period_text = f"trong tháng {report_month} năm {report_year}"
    elif report_type == 4:  # Yearly
        time_period_text = f"trong năm {report_year}"
    elif report_type == 3:  # Quarterly
        # Requirement: Use the specified function template for quarterly logic
        report_quarter = kwargs.get("report_quarter")
        if isinstance(report_quarter, str):
            try:
                report_quarter = int(report_quarter)
            except (ValueError, TypeError):
                raise ValueError(f"Invalid report_quarter: {report_quarter}")

        match report_quarter:
            case 6 | 9:
                time_period_text = f"trong {report_quarter} tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_period_text = f"trong quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")

    # Requirement: Handle NULL values
    if norm_value is None:
        value_text = "không xác định"
    else:
        # Format number for Vietnamese locale (e.g., 1.234.567,89)
        formatted_value = "{:,.2f}".format(norm_value).replace(
            ',', 'X').replace('.', ',').replace('X', '.')
        value_text = f"{formatted_value} {unit_code}"

    # Build the final description
    description = f"Giá trị {norm_type_name.lower()} {norm_name}"

    # Requirement: Incorporate industry_code if present
    if industry_code:
        description += f" (ngành {industry_code})"

    description += f" {time_period_text} là {value_text}."

    # Requirement: Make cadence information explicit
    description += f" Chỉ số này được cập nhật {cadence_text}."

    return description


def build_context_102(**kwargs):
    # Baked-in variables
    norm_name = "Máy móc thiết bị, phụ tùng"
    # norm_type_name "Nhập khẩu/xuất khẩu" is used to create a more descriptive metric name
    metric_display_name = f"nhập khẩu {norm_name.lower()}"

    # Retrieve variables from kwargs
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    industry_code = kwargs.get("industry_code")

    # Check for unusable metric due to missing unit
    if unit_code is None or unit_code == "":
        return "Chỉ số này không thể sử dụng do thiếu mã đơn vị."

    # Handle NULL norm_value
    if norm_value is None:
        value_str = "không xác định"
    else:
        # Format the value and append the unit
        value_str = f"{norm_value:,.2f} {unit_code}".replace(
            ",", "TEMP").replace(".", ",").replace("TEMP", ".")

    # Determine cadence and time period
    cadence = ""
    time_period = ""

    if isinstance(report_type, str):
        report_type = int(report_type)

    match report_type:
        case 1:  # daily
            cadence = "hàng ngày"
            report_day = kwargs.get("report_day")
            report_month = kwargs.get("report_month")
            time_period = f"ngày {report_day} tháng {report_month} năm {report_year}"
        case 2:  # monthly
            cadence = "hàng tháng"
            report_month = kwargs.get("report_month")
            time_period = f"tháng {report_month} năm {report_year}"
        case 3:  # quarterly
            cadence = "hàng quý"
            report_quarter = kwargs.get("report_quarter")
            if isinstance(report_quarter, str):
                report_quarter = int(report_quarter)

            match report_quarter:
                case 6:
                    time_period = f"6 tháng đầu năm {report_year}"
                case 9:
                    time_period = f"9 tháng đầu năm {report_year}"
                case 1 | 2 | 3 | 4:
                    time_period = f"quý {report_quarter} năm {report_year}"
                case _:
                    raise ValueError(
                        f"Invalid report_quarter: {report_quarter}")
        case 4:  # yearly
            cadence = "hàng năm"
            time_period = f"năm {report_year}"
        case _:
            raise ValueError(f"Invalid report_type: {report_type}")

    # Build the description
    description = f"Giá trị {metric_display_name} trong {time_period} là {value_str}"

    # Add industry code if present
    if industry_code:
        description += f" cho ngành {industry_code}"

    description += f". Số liệu được cập nhật {cadence}."

    # Final formatting for None values
    if norm_value is None:
        description = description.replace(f" {unit_code}", "")

    return description


def build_context_103(**kwargs):
    """
    Creates a natural language description in Vietnamese for import/export
    of electronics, computers, and components.
    """
    # Static values baked into the code
    norm_name = "Điện tử, máy tính và linh kiện"
    norm_type_name = "Nhập khẩu/xuất khẩu"

    # Retrieve variables from kwargs
    report_type = kwargs.get("report_type")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    report_year = kwargs.get("report_year")
    industry_code = kwargs.get("industry_code")

    # Handle cases with no unit_code
    if unit_code is None or unit_code == "":
        return "Chỉ số này không thể sử dụng do thiếu mã đơn vị."

    # Determine the verb and format the value string
    if norm_value is None:
        value_str = "không xác định"
        verb = "là"
    else:
        try:
            # "đạt" (achieved) is used for positive values.
            # "là" (is) is used for zero or negative values.
            verb = "đạt" if float(norm_value) > 0 else "là"
            value_str = f"{float(norm_value):,.2f} {unit_code}"
        except (ValueError, TypeError):
            value_str = "không xác định"
            verb = "là"

    # Determine cadence and time period based on report_type
    time_period_str = ""
    cadence_str = ""

    if report_type:
        report_type = int(report_type)

    if report_type == 1:  # Daily
        cadence_str = "hàng ngày"
        report_day = kwargs.get("report_day")
        report_month = kwargs.get("report_month")
        time_period_str = f"vào ngày {report_day} tháng {report_month} năm {report_year}"
    elif report_type == 2:  # Monthly
        cadence_str = "hàng tháng"
        report_month = kwargs.get("report_month")
        time_period_str = f"vào tháng {report_month} năm {report_year}"
    elif report_type == 3:  # Quarterly
        cadence_str = "hàng quý"
        report_quarter = kwargs.get("report_quarter")
        if isinstance(report_quarter, str):
            report_quarter = int(report_quarter)

        match report_quarter:
            case 6:
                time_period_str = f"lũy kế 6 tháng đầu năm {report_year}"
            case 9:
                time_period_str = f"lũy kế 9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_period_str = f"vào quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    elif report_type == 4:  # Yearly
        cadence_str = "hàng năm"
        time_period_str = f"vào năm {report_year}"
    else:
        raise ValueError(f"Invalid report_type: {report_type}")

    # Incorporate industry code if present
    industry_str = f" cho ngành {industry_code}" if industry_code else ""

    # Assemble the final description
    description = (
        f"Giá trị {norm_type_name.lower()} {norm_name.lower()}{industry_str} "
        f"{time_period_str} {verb} {value_str}. "
        f"Chỉ số này được cập nhật {cadence_str}."
    )

    return description


def build_context_104(**kwargs):
    # Baked-in variables
    norm_name = "Xăng dầu"
    norm_type_name = "Nhập khẩu/xuất khẩu"

    # Retrieve variables from kwargs
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    industry_code = kwargs.get("industry_code")

    # Rule: Handle unusable metric due to lack of unit_code
    if not unit_code:
        return "Chỉ số này không thể dùng được do thiếu mã đơn vị."

    # Determine cadence and time string based on report_type
    cadence = ""
    time_str = ""

    if report_type == 1:
        cadence = "hàng ngày"
        # Assuming daily reports would include day and month
        report_day = kwargs.get("report_day")
        report_month = kwargs.get("report_month")
        time_str = f"ngày {report_day} tháng {report_month} năm {report_year}"
    elif report_type == 2:
        cadence = "hàng tháng"
        report_month = kwargs.get("report_month")
        time_str = f"tháng {report_month} năm {report_year}"
    elif report_type == 3:
        cadence = "hàng quý"
        report_quarter = kwargs.get("report_quarter")
        if isinstance(report_quarter, str):
            try:
                report_quarter = int(report_quarter)
            except (ValueError, TypeError):
                raise ValueError(
                    f"Invalid non-integer report_quarter: {report_quarter}")

        match report_quarter:
            case 6:
                time_str = f"6 tháng đầu năm {report_year}"
            case 9:
                time_str = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_str = f"quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    elif report_type == 4:
        cadence = "hàng năm"
        time_str = f"năm {report_year}"

    # Build the main sentence based on the norm_value
    subject = f"{norm_type_name} {norm_name}"
    main_sentence = ""

    if norm_value is None:
        main_sentence = f"Giá trị {subject.lower()} {time_str} không xác định."
    else:
        if norm_value > 0:
            verb_phrase = f"đạt {norm_value} {unit_code}"
        elif norm_value < 0:
            verb_phrase = f"giảm {abs(norm_value)} {unit_code}"
        else:  # norm_value == 0
            verb_phrase = f"đạt 0 {unit_code}"
        main_sentence = f"{subject} {time_str} {verb_phrase}."

    # Build cadence and industry sentences
    cadence_str = f"Số liệu được cập nhật {cadence}."

    description_parts = [main_sentence, cadence_str]

    if industry_code:
        industry_str = f"Áp dụng cho ngành {industry_code}."
        description_parts.append(industry_str)

    return " ".join(description_parts)


def build_context_105(**kwargs):
    """
    Creates a natural language description for chemical import/export metrics.
    """
    # Baked-in norm name and type
    norm_name = "Hóa chất"
    norm_type_name = "Nhập khẩu/xuất khẩu"

    # Retrieve variables from kwargs
    report_type = kwargs.get("report_type")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    report_year = kwargs.get("report_year")

    # Check for unusable metric due to missing unit_code
    if not unit_code:
        return "Chỉ số này không thể sử dụng do thiếu mã đơn vị."

    # Determine cadence and time period based on report_type
    cadence_map = {1: "hàng ngày", 2: "hàng tháng",
                   3: "hàng quý", 4: "hàng năm"}
    cadence = cadence_map.get(report_type)
    if not cadence:
        raise ValueError(f"Invalid report_type: {report_type}")

    time_period = ""
    try:
        if report_type == 1:
            # Daily - assuming day and month are provided
            report_day = kwargs.get("report_day")
            report_month = kwargs.get("report_month")
            time_period = f"ngày {report_day} tháng {report_month} năm {report_year}"
        elif report_type == 2:
            # Monthly
            report_month = kwargs.get("report_month")
            time_period = f"tháng {report_month} năm {report_year}"
        elif report_type == 3:
            # Quarterly with special cumulative cases
            report_quarter = kwargs.get("report_quarter")
            if isinstance(report_quarter, str):
                report_quarter = int(report_quarter)

            match report_quarter:
                case 1 | 2 | 3 | 4:
                    time_period = f"quý {report_quarter} năm {report_year}"
                case 6:
                    time_period = f"6 tháng đầu năm {report_year}"
                case 9:
                    time_period = f"9 tháng đầu năm {report_year}"
                case _:
                    raise ValueError(
                        f"Invalid report_quarter: {report_quarter}")
        elif report_type == 4:
            # Yearly
            time_period = f"năm {report_year}"
    except (TypeError, ValueError) as e:
        # Catch potential errors if time components are missing or invalid
        raise ValueError(
            f"Missing or invalid time components for report_type {report_type}: {e}")

    # Construct the final sentence
    if norm_value is None:
        return f"Giá trị cho {norm_type_name} {norm_name} trong {time_period} không xác định. Số liệu được cập nhật {cadence}."
    else:
        # Format number for Vietnamese locale (e.g., 1,234.56 -> 1.234,56)
        formatted_value = f"{norm_value:,.2f}".replace(
            ",", "X").replace(".", ",").replace("X", ".")
        return f"{norm_type_name} {norm_name} trong {time_period} đạt {formatted_value} {unit_code}. Số liệu được cập nhật {cadence}."


def build_context_106(**kwargs):
    """
    Creates a natural language description for chemical product import/export metrics.
    """
    # Baked-in variables
    norm_name = "Sản phẩm hóa chất"
    norm_type_name = "Nhập khẩu/xuất khẩu"

    # Retrieve variables from kwargs
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    report_month = kwargs.get("report_month")
    report_quarter = kwargs.get("report_quarter")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    industry_codes = kwargs.get("industry_codes")

    # Explicitly check for an empty or NULL unit_code
    if unit_code is None or unit_code == "":
        return "Số liệu này không thể sử dụng được do thiếu mã đơn vị."

    # Determine cadence and time period based on report_type
    time_period = ""
    cadence = ""
    if report_type == 2:  # Monthly
        cadence = "hàng tháng"
        time_period = f"tháng {report_month} năm {report_year}"
    elif report_type == 3:  # Quarterly
        cadence = "hàng quý"
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports")
        if isinstance(report_quarter, str):
            report_quarter = int(report_quarter)

        match report_quarter:
            case 6:
                time_period = f"6 tháng đầu năm {report_year}"
            case 9:
                time_period = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_period = f"Quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    elif report_type == 4:  # Yearly
        cadence = "hàng năm"
        time_period = f"năm {report_year}"
    else:  # Daily (report_type=1) and others are not handled per instruction
        raise ValueError(f"Invalid or unhandled report_type: {report_type}")

    # Add industry phrase if industry_code is present
    industry_phrase = ""
    if industry_codes and "chemicals" in industry_codes:
        industry_phrase = " của ngành hóa chất"

    # Build the main part of the description
    description_base = f"Trong {time_period}, giá trị {norm_type_name.lower()} {norm_name.lower()}{industry_phrase}"

    # Handle NULL value case
    if norm_value is None:
        return f"{description_base} là không xác định. Dữ liệu được cập nhật {cadence}."

    # Format value for Vietnamese locale (comma as decimal separator)
    formatted_value = f"{norm_value:g}".replace(".", ",")

    # Final assembly
    description = (
        f"{description_base} là {formatted_value} {unit_code}. "
        f"Dữ liệu được cập nhật {cadence}."
    )

    return description


def build_context_107(**kwargs):
    """
    Creates a natural language description for iron and steel import/export values.
    """
    # Baked-in variables as per requirements
    norm_name = "Sắt thép"
    norm_type_name = "Nhập khẩu/xuất khẩu"

    # Combine and format the metric name for natural language
    metric_name = f"{norm_type_name.lower()} {norm_name.lower()}"

    # Retrieve variables from kwargs
    report_type = kwargs.get("report_type")
    report_month = kwargs.get("report_month")
    report_quarter = kwargs.get("report_quarter")
    report_year = kwargs.get("report_year")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    industry_code = kwargs.get("industry_code")

    # Explicitly check if unit_code is None or an empty string
    if unit_code is None or unit_code == "":
        return "Chỉ số này không thể sử dụng do thiếu mã đơn vị."

    # Determine cadence based on report_type
    cadence_map = {1: "hàng ngày", 2: "hàng tháng",
                   3: "hàng quý", 4: "hàng năm"}
    cadence = cadence_map.get(report_type)
    if not cadence:
        # This case handles if report_type is missing or invalid
        raise ValueError(f"Invalid report_type: {report_type}")

    # Build the time period string based on cadence
    time_str = ""
    if report_type == 1:  # Daily
        report_day = kwargs.get("report_day")
        time_str = f"ngày {report_day} tháng {report_month} năm {report_year}"
    elif report_type == 2:  # Monthly
        time_str = f"tháng {report_month} năm {report_year}"
    elif report_type == 3:  # Quarterly
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports")

        # Ensure report_quarter is an integer for the match statement
        if isinstance(report_quarter, str):
            try:
                report_quarter = int(report_quarter)
            except (ValueError, TypeError):
                raise ValueError(f"Invalid report_quarter: {report_quarter}")

        match report_quarter:
            case 6:
                time_str = f"6 tháng đầu năm {report_year}"
            case 9:
                time_str = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_str = f"Quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    elif report_type == 4:  # Yearly
        time_str = f"năm {report_year}"

    # Incorporate industry code if present
    industry_str = f" trong ngành {industry_code}" if industry_code else ""

    # Assemble the final description
    if norm_value is None:
        description = f"Giá trị {metric_name}{industry_str} {time_str} là không xác định, với dữ liệu được cập nhật {cadence}."
    else:
        # Format value for Vietnamese locale (e.g., 1234.56 -> "1234,56")
        try:
            formatted_value = str(float(norm_value)).replace('.', ',')
        except (ValueError, TypeError):
            # Fallback for non-numeric values, though not expected
            formatted_value = str(norm_value)

        description = f"Giá trị {metric_name}{industry_str} {time_str} là {formatted_value} {unit_code}, được cập nhật {cadence}."

    return description


def build_context_108(**kwargs):
    """
    Creates a natural language description in Vietnamese for import/export of fabric.
    """
    # Baked-in values for the specific norm
    norm_name = "Vải"
    norm_type_name = "Nhập khẩu/xuất khẩu"
    metric_name = f"Kim ngạch {norm_type_name.lower()} {norm_name}"

    # Retrieve variables from kwargs
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    industry_code = kwargs.get("industry_code")

    # Handle unusable metric case
    if unit_code is None or unit_code == "":
        return "Số liệu này không thể sử dụng được do thiếu mã đơn vị."

    # Determine cadence string
    cadence_map = {1: "hàng ngày", 2: "hàng tháng",
                   3: "hàng quý", 4: "hàng năm"}
    cadence_str = f"Số liệu được cập nhật {cadence_map.get(report_type, 'định kỳ')}."

    # Determine time period string
    time_str = ""
    if report_type == 1:
        day = kwargs.get("report_day", "[ngày không xác định]")
        month = kwargs.get("report_month")
        time_str = f"vào ngày {day} tháng {month} năm {report_year}"
    elif report_type == 2:
        month = kwargs.get("report_month")
        time_str = f"trong tháng {month} năm {report_year}"
    elif report_type == 4:
        time_str = f"trong năm {report_year}"
    elif report_type == 3:
        report_quarter = kwargs.get("report_quarter")
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports")
        if isinstance(report_quarter, str):
            report_quarter = int(report_quarter)

        match report_quarter:
            case 6:
                time_str = f"lũy kế 6 tháng đầu năm {report_year}"
            case 9:
                time_str = f"lũy kế 9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_str = f"trong quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")

    # Add industry context if available
    industry_str = f" trong ngành {industry_code}" if industry_code else ""

    # Build the final description
    if norm_value is None:
        value_status = "có giá trị không xác định"
        description = f"{metric_name}{industry_str} {time_str} {value_status}. {cadence_str}"
    else:
        # Format number for Vietnamese locale (e.g., 1.234,56)
        formatted_value = f"{norm_value:,.2f}".replace(
            ",", "TEMP").replace(".", ",").replace("TEMP", ".")
        value_status = f"đạt {formatted_value} {unit_code}"
        description = f"{metric_name}{industry_str} {time_str} {value_status}. {cadence_str}"

    return description


def build_context_109(**kwargs):
    # Hardcoded metric names
    norm_name = "Ô tô"
    norm_type_name = "Nhập khẩu/xuất khẩu"

    # Retrieve values from kwargs
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    industry_code = kwargs.get("industry_code")

    # Handle NULL or unusable cases
    if norm_value is None:
        return f"Giá trị của chỉ số {norm_type_name.lower()} {norm_name.lower()} chưa được xác định."

    if unit_code is None or unit_code == "":
        return "Chỉ số này không thể sử dụng do thiếu đơn vị tính."

    # Determine cadence and time period based on report_type
    cadence_text = ""
    time_period = ""

    if report_type == 1:
        cadence_text = "Dữ liệu được cập nhật hàng ngày."
        report_day = kwargs.get("report_day")
        report_month = kwargs.get("report_month")
        time_period = f"ngày {report_day} tháng {report_month} năm {report_year}"
    elif report_type == 2:
        cadence_text = "Dữ liệu được cập nhật hàng tháng."
        report_month = kwargs.get("report_month")
        time_period = f"tháng {report_month} năm {report_year}"
    elif report_type == 3:
        cadence_text = "Dữ liệu được cập nhật hàng quý."
        report_quarter = kwargs.get("report_quarter")
        if isinstance(report_quarter, str):
            try:
                report_quarter = int(report_quarter)
            except (ValueError, TypeError):
                raise ValueError(f"Invalid report_quarter: {report_quarter}")

        match report_quarter:
            case 6:
                time_period = f"6 tháng đầu năm {report_year}"
            case 9:
                time_period = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_period = f"quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    elif report_type == 4:
        cadence_text = "Dữ liệu được cập nhật hàng năm."
        time_period = f"năm {report_year}"

    # Incorporate industry code if present
    industry_phrase = f" của ngành {industry_code}" if industry_code else ""

    # Format the value with a comma for the decimal separator
    formatted_value = str(norm_value).replace('.', ',')

    # Assemble the final description
    description = (
        f"Giá trị {norm_type_name.lower()} {norm_name.lower()}{industry_phrase} "
        f"trong {time_period} là {formatted_value} {unit_code}. "
        f"{cadence_text}"
    )

    return description


def build_context_11(**kwargs):
    """
    Creates a natural language description for the state budget contingency norm.
    """
    # Baked-in variables
    norm_name = "Dự phòng Ngân sách Nhà Nước (dự toán)"
    norm_type_name = "Cân đối Ngân sách Nhà nước"

    # Retrieve variables from kwargs
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    location_code = kwargs.get("location_code")
    industry_code = kwargs.get("industry_code")

    # Check for unit_code presence
    if not unit_code:
        return "Chỉ số này không thể sử dụng được do thiếu mã đơn vị."

    # Determine cadence and period string
    cadence = ""
    period_str = ""

    if report_type == 1:
        cadence = "hàng ngày"
        base_period = kwargs.get("base_period")
        try:
            # Assumes base_period is in 'YYYY-MM-DD' format
            year, month, day = base_period.split('-')
            period_str = f"cho ngày {day}/{month}/{year}"
        except (AttributeError, ValueError):
            period_str = f"cho năm {report_year}"

    elif report_type == 2:
        cadence = "hàng tháng"
        report_month = kwargs.get("report_month")
        period_str = f"cho tháng {report_month} năm {report_year}"

    elif report_type == 3:
        cadence = "hàng quý"
        report_quarter = kwargs.get("report_quarter")
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports")
        if isinstance(report_quarter, str):
            report_quarter = int(report_quarter)

        match report_quarter:
            case 6:
                period_str = f"cho 6 tháng đầu năm {report_year}"
            case 9:
                period_str = f"cho 9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                period_str = f"cho Quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")

    elif report_type == 4:
        cadence = "hàng năm"
        period_str = f"cho năm {report_year}"

    # Handle value formatting
    value_phrase = ""
    if norm_value is None:
        value_phrase = "có giá trị không xác định"
    else:
        # Specific instruction: convert to Tỷ VNĐ
        value_in_billions = norm_value / 1_000_000_000
        formatted_value = f"{value_in_billions:,.0f}".replace(",", ".")
        value_phrase = f"là {formatted_value} tỷ VNĐ"

    # Assemble the description
    location_str = "của Việt Nam" if location_code == "VN" else ""
    industry_str = f"ngành {industry_code}" if industry_code else ""

    # Use a more natural phrasing for the norm name in the sentence
    display_norm_name = "Dự toán Dự phòng Ngân sách Nhà nước"

    main_parts = [display_norm_name, industry_str, location_str, period_str]
    main_clause = " ".join(part for part in main_parts if part)

    description = (
        f"{main_clause} {value_phrase}. "
        f"Đây là một chỉ số thuộc nhóm {norm_type_name} và được cập nhật {cadence}."
    )

    return description


def build_context_110(**kwargs):
    """
    Generates a natural language description for animal feed import/export metrics.
    """
    # Baked-in variables as per requirements
    norm_name = "Thức ăn gia súc"
    norm_type_name = "Nhập khẩu"

    # Retrieve variables from kwargs
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    report_month = kwargs.get("report_month")
    report_quarter = kwargs.get("report_quarter")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    industry_code = kwargs.get("industry_code")

    # Handle unusable metric case first
    if unit_code is None or unit_code == "":
        return "Chỉ số này không thể sử dụng do thiếu mã đơn vị."

    # Determine cadence
    cadence_map = {
        1: "hàng ngày",
        2: "hàng tháng",
        3: "hàng quý",
        4: "hàng năm"
    }
    cadence = cadence_map.get(report_type, "")

    # Determine timeframe
    timeframe_str = ""
    if report_type == 1:  # Daily
        report_day = kwargs.get("report_day")
        timeframe_str = f"ngày {report_day} tháng {report_month} năm {report_year}"
    elif report_type == 2:  # Monthly
        timeframe_str = f"tháng {report_month} năm {report_year}"
    elif report_type == 3:  # Quarterly
        if isinstance(report_quarter, str):
            try:
                report_quarter = int(report_quarter)
            except (ValueError, TypeError):
                raise ValueError(f"Invalid report_quarter: {report_quarter}")

        match report_quarter:
            case 6:
                timeframe_str = f"6 tháng đầu năm {report_year}"
            case 9:
                timeframe_str = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                timeframe_str = f"quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    elif report_type == 4:  # Yearly
        timeframe_str = f"năm {report_year}"

    # Prepare combined name and industry info
    combined_name = f"{norm_type_name} {norm_name}"
    industry_info = f" cho ngành {industry_code}" if industry_code else ""

    # Handle NULL value case
    if norm_value is None:
        return f"Giá trị {combined_name.lower()}{industry_info} trong {timeframe_str} không xác định. Số liệu được cập nhật {cadence}."

    # Format value and construct final description
    formatted_value = f"{norm_value:,}".replace(
        ",", "X").replace(".", ",").replace("X", ".")

    description = (
        f"Giá trị {combined_name.lower()}{industry_info} trong {timeframe_str} đạt {formatted_value} {unit_code}. "
        f"Số liệu được cập nhật {cadence}."
    )

    return description


def build_context_111(**kwargs):
    """
    Generates a Vietnamese natural language description for export value metrics.
    """
    # Baked-in variables as per requirements
    norm_name = "Tổng trị giá Xuất khẩu"
    norm_type_name = "Nhập khẩu/xuất khẩu"

    # Retrieve variables from kwargs
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    industry_code = kwargs.get("industry_code")

    # Rule: Handle cases where unit_code is missing
    if unit_code is None or unit_code == "":
        return "Chỉ số này không thể sử dụng do thiếu mã đơn vị."

    # Rule: Generate cadence string from report_type
    cadence_map = {
        1: "hàng ngày",
        2: "hàng tháng",
        3: "hàng quý",
        4: "hàng năm"
    }
    cadence_str = cadence_map.get(report_type)
    if not cadence_str:
        raise ValueError(f"Invalid report_type: {report_type}")

    # Dynamically build the time period string
    time_period_str = ""
    if report_type == 1:  # Daily
        day = kwargs.get("report_day")
        month = kwargs.get("report_month")
        time_period_str = f"Ngày {day} tháng {month} năm {report_year}"
    elif report_type == 2:  # Monthly
        month = kwargs.get("report_month")
        time_period_str = f"Tháng {month} năm {report_year}"
    elif report_type == 3:  # Quarterly
        report_quarter = kwargs.get("report_quarter")
        if isinstance(report_quarter, str):
            report_quarter = int(report_quarter)

        match report_quarter:
            case 6:
                time_period_str = f"6 tháng đầu năm {report_year}"
            case 9:
                time_period_str = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_period_str = f"Quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    elif report_type == 4:  # Yearly
        time_period_str = f"Năm {report_year}"

    # Build the industry string if industry_code is present
    industry_str = f" cho ngành {industry_code}" if industry_code else ""

    # Build the main value part of the sentence, handling NULL cases
    if norm_value is None:
        value_part = "chưa có số liệu"
    else:
        # Format number for Vietnamese locale (e.g., 1.234,56)
        formatted_value = f"{norm_value:,.2f}".replace(
            ",", "X").replace(".", ",").replace("X", ".")
        value_part = f"là {formatted_value} {unit_code}"

    # Assemble the final description
    description = (
        f"{time_period_str}, {norm_name}{industry_str} {value_part}. "
        f"Đây là chỉ số thuộc nhóm {norm_type_name}, cập nhật {cadence_str}."
    )

    return description


def build_context_112(**kwargs):
    """
    Generates a natural language description for the "Total Import Value" metric.

    Args:
        **kwargs: A dictionary of metric-related parameters.
            - report_type (int): The frequency of the report (1-4).
            - report_year (int): The report year.
            - report_month (int): The report month (for monthly/daily).
            - report_quarter (int): The report quarter (1-4, or 6, 9 for cumulative).
            - norm_value (float/None): The value of the metric.
            - unit_code (str/None): The unit of the metric.
            - industry_code (str/None): The industry code, if applicable.

    Returns:
        str: A Vietnamese natural language description of the metric.
    """
    # Baked-in norm name as required
    norm_name = "Tổng trị giá Nhập khẩu"

    # Extract variables from kwargs
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    report_month = kwargs.get("report_month")
    report_quarter = kwargs.get("report_quarter")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    industry_code = kwargs.get("industry_code")

    # Explicitly test if unit_code is None or an empty string
    if unit_code is None or unit_code == "":
        return f"{norm_name}: Số liệu này không thể sử dụng được do thiếu mã đơn vị."

    # Determine cadence text from report_type
    cadence_map = {
        1: "hàng ngày",
        2: "hàng tháng",
        3: "hàng quý",
        4: "hàng năm"
    }
    # Default to a generic term if report_type is invalid, though it shouldn't happen
    cadence_str = f"Dữ liệu được cập nhật {cadence_map.get(report_type, 'định kỳ')}."

    # Determine time period string based on report_type
    time_str = ""
    if report_type == 2:  # monthly
        time_str = f"vào tháng {report_month} năm {report_year}"
    elif report_type == 4:  # yearly
        time_str = f"trong năm {report_year}"
    elif report_type == 1:  # daily
        # Assuming a 'report_day' key might be present for daily reports
        report_day = kwargs.get("report_day", report_month)
        time_str = f"vào ngày {report_day} tháng {report_month} năm {report_year}"
    elif report_type == 3:  # quarterly
        if report_quarter is None:
            raise ValueError(
                "report_quarter must be provided for quarterly reports (type 3)")

        if isinstance(report_quarter, str):
            report_quarter = int(report_quarter)

        match report_quarter:
            case 6:
                time_str = f"trong 6 tháng đầu năm {report_year}"
            case 9:
                time_str = f"trong 9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_str = f"vào Quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")

    # Prepare industry prefix
    industry_str = f"Trong ngành {industry_code}, " if industry_code else ""

    # Capitalize the first word of the sentence
    if not industry_str:
        time_str = time_str.capitalize()

    prefix = f"{industry_str}{time_str}"

    # Handle NULL value case
    if norm_value is None:
        return f"{prefix}, chưa có dữ liệu cho {norm_name.lower()}. {cadence_str}"

    # Handle cases with positive, negative, or zero values
    # Use "là" for negative values for more natural phrasing
    verb = "đạt"
    if norm_value < 0:
        verb = "là"

    # Format number with Vietnamese conventions ('.' for thousands, ',' for decimal)
    formatted_value = f"{norm_value:,.2f}".replace(
        ",", "X").replace(".", ",").replace("X", ".")

    return f"{prefix}, {norm_name.lower()} {verb} {formatted_value} {unit_code}. {cadence_str}"


def build_context_113(**kwargs):
    """
    Creates a natural language description in Vietnamese for the industrial 
    production index of the mining sector.
    """
    # Baked-in variables as per instructions
    norm_name = "Khai khoáng"
    norm_type_name = "Sản xuất công nghiệp"

    # Retrieve values from the kwargs dictionary
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    industry_codes = kwargs.get("industry_codes")

    # Handle case where the unit code is missing
    if unit_code is None or unit_code == "":
        return "Số liệu này không thể sử dụng do thiếu mã đơn vị."

    # Handle case where the metric value is NULL
    if norm_value is None:
        return f"Giá trị của chỉ số {norm_type_name.lower()} ngành {norm_name} không xác định."

    # Determine cadence and time period string based on report_type
    try:
        cadence_map = {1: "hàng ngày", 2: "hàng tháng",
                       3: "hàng quý", 4: "hàng năm"}
        cadence_str = cadence_map[report_type]

        time_period_str = ""
        if report_type == 2:  # Monthly
            report_month = kwargs.get("report_month")
            time_period_str = f"Trong tháng {report_month} năm {report_year}"
        elif report_type == 4:  # Yearly
            time_period_str = f"Trong năm {report_year}"
        elif report_type == 3:  # Quarterly
            report_quarter = kwargs.get("report_quarter")
            if isinstance(report_quarter, str):
                report_quarter = int(report_quarter)
            match report_quarter:
                case 6:
                    time_period_str = f"Trong 6 tháng đầu năm {report_year}"
                case 9:
                    time_period_str = f"Trong 9 tháng đầu năm {report_year}"
                case 1 | 2 | 3 | 4:
                    time_period_str = f"Trong quý {report_quarter} năm {report_year}"
                case _:
                    raise ValueError(
                        f"Invalid report_quarter: {report_quarter}")
        elif report_type == 1:  # Daily
            # Assuming day/month would be provided for a daily report
            report_day = kwargs.get("report_day")
            report_month = kwargs.get("report_month")
            time_period_str = f"Vào ngày {report_day} tháng {report_month} năm {report_year}"

    except (KeyError, TypeError):
        raise ValueError(f"Invalid or missing report_type: {report_type}")

    # Format the industry code string if it exists
    industry_str = ""
    if industry_codes:
        industry_names = ", ".join(list(industry_codes))
        industry_str = f" (thuộc nhóm ngành {industry_names})"

    # Format the value string based on its sign
    val = float(norm_value)
    if val > 0:
        value_str = f"tăng {val}{unit_code}"
    elif val < 0:
        value_str = f"giảm {abs(val)}{unit_code}"
    else:
        value_str = "không thay đổi"

    # Assemble the final natural language description
    description = (
        f"{time_period_str}, chỉ số {norm_type_name.lower()} của ngành {norm_name}{industry_str} "
        f"đã {value_str}. Dữ liệu được cập nhật {cadence_str}."
    )

    return description


def build_context_114(**kwargs):
    """
    Generates a natural language description in Vietnamese for an industrial production metric.

    This function describes the change in the "Công nghiệp chế biến, chế tạo" (Processing and 
    manufacturing industry) metric, part of the "Sản xuất công nghiệp" (Industrial production) 
    norm type. It handles different reporting cadences (monthly, quarterly, etc.), 
    handles cumulative quarters (first 6 or 9 months), and formats the output based on 
    the metric's value and unit.

    Args:
        **kwargs: A dictionary of metric attributes including:
            report_type (int): 1-4 for daily, monthly, quarterly, yearly.
            report_year (int): The report year.
            norm_value (float/int/None): The value of the metric.
            unit_code (str): The unit of the metric (e.g., '%').
            industry_code (str, optional): A more specific industry code.
            report_month (int, optional): The report month (for monthly).
            report_quarter (int, optional): The report quarter (1-4, 6, 9 for quarterly).

    Returns:
        A formatted, natural language string in Vietnamese.
    """
    # Baked-in values as per the requirements
    norm_name = "Công nghiệp chế biến, chế tạo"
    norm_type_name = "Sản xuất công nghiệp"

    # Retrieve variables from kwargs
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    industry_code = kwargs.get("industry_code")

    # Rule: Handle cases where unit_code is empty or None
    if not unit_code:
        return "Chỉ số này không thể sử dụng do thiếu mã đơn vị."

    # Build the main subject of the sentence
    subject = f"{norm_type_name} của ngành {norm_name}"

    # Build the value string, handling positive, negative, zero, and None cases
    value_str = ""
    if norm_value is None:
        value_str = "có giá trị chưa xác định"
    else:
        # Format the number to use a comma for the decimal separator in Vietnamese
        formatted_value = str(abs(norm_value)).replace('.', ',')
        # Add a space before the unit, unless it's a percentage sign
        unit_display = f" {unit_code}" if unit_code != '%' else unit_code

        if norm_value > 0:
            value_str = f"tăng {formatted_value}{unit_display}"
        elif norm_value < 0:
            value_str = f"giảm {formatted_value}{unit_display}"
        else:  # norm_value == 0
            value_str = "không thay đổi"

    # Determine cadence and build the time period string
    cadence_map = {1: "hàng ngày", 2: "hàng tháng",
                   3: "hàng quý", 4: "hàng năm"}
    if report_type not in cadence_map:
        return f"Lỗi: Loại báo cáo không hợp lệ."

    cadence_str = f"Đây là chỉ số được cập nhật {cadence_map[report_type]}."
    period_str = ""

    if report_type == 1:  # Daily
        report_day = kwargs.get("report_day")
        report_month = kwargs.get("report_month")
        period_str = f"Vào ngày {report_day}/{report_month}/{report_year}"
    elif report_type == 2:  # Monthly
        report_month = kwargs.get("report_month")
        period_str = f"Tháng {report_month} năm {report_year}"
    elif report_type == 3:  # Quarterly
        report_quarter = kwargs.get("report_quarter")
        if isinstance(report_quarter, str):
            report_quarter = int(report_quarter)

        match report_quarter:
            case 6:
                period_str = f"Trong 6 tháng đầu năm {report_year}"
            case 9:
                period_str = f"Trong 9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                period_str = f"Quý {report_quarter} năm {report_year}"
            case _:
                return f"Lỗi: Quý báo cáo không hợp lệ: {report_quarter}"
    elif report_type == 4:  # Yearly
        period_str = f"Năm {report_year}"

    # Incorporate industry_code if present by adding a prefix
    industry_prefix = ""
    if industry_code:
        industry_prefix = f"Đối với ngành {industry_code}, "

    # Assemble the final description
    final_description = f"{industry_prefix}{period_str}, {subject.lower()} {value_str}. {cadence_str}"

    return final_description


def build_context_115(**kwargs):
    """
    Generates a natural language description in Vietnamese for an industrial production metric.

    Args:
        **kwargs: A dictionary of metric attributes. Expected keys include:
                  - norm_value (float/int): The value of the metric.
                  - unit_code (str): The unit for the metric's value.
                  - report_type (int): The reporting frequency (1:daily, 2:monthly, 3:quarterly, 4:yearly).
                  - report_year (int): The report year.
                  - report_month (int, optional): The report month (for monthly reports).
                  - report_quarter (int, optional): The report quarter (for quarterly reports).
                  - industry_code (str, optional): The specific industry code.

    Returns:
        A formatted string in Vietnamese describing the metric.
    """
    # Baked-in variables
    norm_name = "Sản xuất và Phân phối điện"
    norm_type_name = "Sản xuất công nghiệp"

    # Retrieve values from kwargs
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    industry_code = kwargs.get("industry_code")

    # Handle NULL value case
    if norm_value is None:
        return f"Giá trị của chỉ số {norm_name} chưa được xác định."

    # Handle missing unit_code case
    if unit_code is None or unit_code == "":
        return "Chỉ số này không thể sử dụng do thiếu mã đơn vị."

    # Determine cadence and period string
    try:
        cadence_map = {1: "hàng ngày", 2: "hàng tháng",
                       3: "hàng quý", 4: "hàng năm"}
        cadence_str = cadence_map[report_type]
    except KeyError:
        raise ValueError(f"Invalid report_type: {report_type}")

    period_str = ""
    if report_type == 1:  # Daily
        period_str = f"ngày {kwargs.get('report_day')} tháng {kwargs.get('report_month')} năm {report_year}"
    elif report_type == 2:  # Monthly
        period_str = f"tháng {kwargs.get('report_month')} năm {report_year}"
    elif report_type == 3:  # Quarterly
        report_quarter = kwargs.get("report_quarter")
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports")
        if isinstance(report_quarter, str):
            report_quarter = int(report_quarter)

        match report_quarter:
            case 6:
                period_str = f"6 tháng đầu năm {report_year}"
            case 9:
                period_str = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                period_str = f"Quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    elif report_type == 4:  # Yearly
        period_str = f"năm {report_year}"

    # Determine value description (increase, decrease, no change)
    if norm_value > 0:
        value_str = f"tăng {norm_value}{unit_code}"
    elif norm_value < 0:
        value_str = f"giảm {abs(norm_value)}{unit_code}"
    else:
        value_str = "không thay đổi"

    # Incorporate industry code if present
    industry_str = f" của ngành {industry_code}" if industry_code else ""

    # Assemble the final description
    description = (
        f"Trong {period_str}, chỉ số {norm_name}{industry_str} "
        f"(thuộc nhóm {norm_type_name}) {value_str}. "
        f"Số liệu được cập nhật {cadence_str}."
    )

    return description


def build_context_116(**kwargs):
    """
    Builds a natural language description for the industrial production index
    for the water and waste management sector.
    """
    # Baked-in variables as required
    norm_name = "Cung cấp nước, hoạt động quản lý và xử lý rác thải, nước thải"
    norm_type_name = "Sản xuất công nghiệp"

    # Retrieve variables from kwargs
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    industry_codes = kwargs.get("industry_codes")
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    report_month = kwargs.get("report_month")
    report_quarter = kwargs.get("report_quarter")

    # Check for unit_code presence
    if unit_code is None or unit_code == "":
        return f"Chỉ số '{norm_name}' không thể sử dụng do thiếu đơn vị."

    # Determine cadence and period string
    period_str = ""
    cadence_str = ""
    if report_type == 1:
        cadence_str = "hàng ngày"
        day = kwargs.get("report_day", "[không rõ ngày]")
        period_str = f"vào ngày {day}/{report_month}/{report_year}"
    elif report_type == 2:
        cadence_str = "hàng tháng"
        period_str = f"trong tháng {report_month} năm {report_year}"
    elif report_type == 3:
        cadence_str = "hàng quý"
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports")
        if isinstance(report_quarter, str):
            report_quarter = int(report_quarter)

        match report_quarter:
            case 6:
                period_str = f"trong 6 tháng đầu năm {report_year}"
            case 9:
                period_str = f"trong 9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                period_str = f"trong Quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    elif report_type == 4:
        cadence_str = "hàng năm"
        period_str = f"trong năm {report_year}"
    else:
        raise ValueError(f"Invalid report_type: {report_type}")

    # Handle NULL norm_value
    if norm_value is None:
        return (
            f"Dữ liệu {period_str.lower()} cho chỉ số {norm_type_name.lower()} của ngành {norm_name} "
            f"chưa có. Dữ liệu được cập nhật {cadence_str}."
        ).capitalize()

    # Create value description string
    value_desc = ""
    if norm_value > 0:
        value_desc = f"tăng {norm_value}{unit_code}"
    elif norm_value < 0:
        value_desc = f"giảm {abs(norm_value)}{unit_code}"
    else:  # norm_value == 0
        value_desc = "không thay đổi"

    # Incorporate industry code if present
    industry_str = ""
    if industry_codes and "utilities" in industry_codes:
        industry_str = " (thuộc ngành tiện ích)"

    # Assemble the final description
    description = (
        f"Chỉ số {norm_type_name.lower()} của ngành {norm_name}{industry_str} "
        f"{period_str.lower()} đã {value_desc}. "
        f"Dữ liệu được cập nhật {cadence_str}."
    )

    return description.capitalize()


def build_context_117(**kwargs):
    """
    Creates a natural language description in Vietnamese for an industrial production metric.
    """
    # Baked-in variables as per the instruction
    norm_name = "Toàn ngành công nghiệp"
    norm_type_name = "Sản xuất công nghiệp"

    # Retrieve variables from the kwargs dictionary
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    report_month = kwargs.get("report_month")
    report_quarter = kwargs.get("report_quarter")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    industry_code = kwargs.get("industry_code")

    # Handle cases where unit_code is missing, making the metric unusable
    if unit_code is None or unit_code == "":
        return "Chỉ số này không thể sử dụng được do thiếu mã đơn vị."

    # Determine the update frequency (cadence) based on report_type
    cadence_map = {
        1: "hàng ngày",
        2: "hàng tháng",
        3: "hàng quý",
        4: "hàng năm"
    }
    cadence = cadence_map.get(report_type)
    if not cadence:
        raise ValueError(f"Invalid report_type: {report_type}")

    # Determine the time period string based on the report type and its details
    time_str = ""
    if report_type == 2:  # Monthly
        time_str = f"vào tháng {report_month} năm {report_year}"
    elif report_type == 4:  # Yearly
        time_str = f"vào năm {report_year}"
    elif report_type == 3:  # Quarterly with special cumulative cases
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports.")
        if isinstance(report_quarter, str):
            try:
                report_quarter = int(report_quarter)
            except (ValueError, TypeError):
                raise ValueError(
                    f"Invalid report_quarter format: {report_quarter}")

        match report_quarter:
            case 6:
                time_str = f"trong 6 tháng đầu năm {report_year}"
            case 9:
                time_str = f"trong 9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_str = f"vào quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")

    # Build the industry code string if it is present
    industry_str = f" (mã ngành: {industry_code})" if industry_code else ""

    # Construct the main part of the description
    description_base = f"{time_str.capitalize()}, {norm_type_name.lower()} của {norm_name}{industry_str}"

    # Add the value part, handling NULL cases
    if norm_value is None:
        value_str = "có giá trị không xác định."
    else:
        value_str = f"là {norm_value}{unit_code.strip()}."

    # Assemble the final sentence including the cadence information
    return f"{description_base} {value_str} Dữ liệu được cập nhật {cadence}."


def build_context_118(**kwargs):
    """
    Creates a natural language description for the 'Tín dụng' (Credit) metric.

    This function generates a Vietnamese text description for credit data,
    handling different reporting cadences (monthly, quarterly, etc.),
    cumulative quarterly periods (6 and 9 months), and various value states
    (positive, negative, zero, or NULL). It also includes a disclaimer for
    missing units.
    """
    # Baked-in variables
    norm_name = "Tín dụng"

    # Extract variables from kwargs
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    industry_code = kwargs.get("industry_code")

    # Explicitly test if unit_code is None or an empty string
    if unit_code is None or unit_code == "":
        return "Chỉ số này không dùng được do thiếu mã đơn vị."

    # Determine cadence and create the cadence sentence
    cadence_map = {
        1: "hàng ngày",
        2: "hàng tháng",
        3: "hàng quý",
        4: "hàng năm"
    }
    if report_type not in cadence_map:
        raise ValueError(f"Invalid report_type: {report_type}")
    cadence_text = cadence_map[report_type]
    cadence_sentence = f"Chỉ số này được cập nhật {cadence_text}."

    # Determine the time period string based on report_type
    time_period = ""
    if report_type == 2:  # monthly
        report_month = kwargs.get("report_month")
        time_period = f"tháng {report_month} năm {report_year}"
    elif report_type == 4:  # yearly
        time_period = f"năm {report_year}"
    elif report_type == 3:  # quarterly
        report_quarter = kwargs.get("report_quarter")
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports.")
        if isinstance(report_quarter, str):
            report_quarter = int(report_quarter)

        match report_quarter:
            case 6:
                time_period = f"6 tháng đầu năm {report_year}"
            case 9:
                time_period = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_period = f"quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    else:  # daily or other types
        # Fallback for other report types if they need to be supported later
        # For now, let's assume month and year are always present
        report_month = kwargs.get("report_month")
        time_period = f"tháng {report_month} năm {report_year}"

    # Handle NULL value case
    if norm_value is None:
        return f"Giá trị {norm_name} cho {time_period} không được ghi nhận. {cadence_sentence}"

    # Format value for Vietnamese locale (e.g., 1.234.567,89)
    formatted_value = f"{norm_value:,.2f}".replace(
        ",", "X").replace(".", ",").replace("X", ".")

    # Determine the verb based on the value
    verb = "đạt" if norm_value > 0 else "là"

    # Incorporate industry code if present
    industry_phrase = f" cho ngành {industry_code}" if industry_code else ""

    # Build the final description
    main_sentence = f"{norm_name}{industry_phrase} {time_period} {verb} {formatted_value} {unit_code}."

    return f"{main_sentence} {cadence_sentence}"


def build_context_119(**kwargs):
    """
    Creates a natural language description for the 'Credit Growth (YTD)' metric.
    """
    # Baked-in metric names
    norm_name = "Tăng trưởng tín dụng (YTD)"
    # norm_type_name = "Tín dụng" # Not used as norm_name is self-explanatory

    # Retrieve variables from kwargs
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    industry_code = kwargs.get("industry_code")

    # Rule: Handle cases with no unit code
    if unit_code is None or unit_code == "":
        return "Số liệu này không thể sử dụng được do thiếu mã đơn vị."

    # Rule: Format the metric value, handling NULL
    if norm_value is None:
        value_str = "không xác định"
    else:
        value_str = f"{norm_value}{unit_code}"

    # Rule: Determine cadence and timeframe based on report_type
    timeframe_str = ""
    cadence_str = ""

    if report_type == 1:  # Daily
        report_day = kwargs.get("report_day")
        report_month = kwargs.get("report_month")
        timeframe_str = f"Tính đến ngày {report_day}/{report_month}/{report_year}"
        cadence_str = "hàng ngày"
    elif report_type == 2:  # Monthly
        report_month = kwargs.get("report_month")
        timeframe_str = f"Tính đến tháng {report_month}/{report_year}"
        cadence_str = "hàng tháng"
    elif report_type == 3:  # Quarterly
        report_quarter = kwargs.get("report_quarter")
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports")
        try:
            if isinstance(report_quarter, str):
                report_quarter = int(report_quarter)
        except (ValueError, TypeError):
            raise ValueError(f"Invalid report_quarter: {report_quarter}")

        match report_quarter:
            case 6 | 9:
                timeframe_str = f"Tính đến {report_quarter} tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                timeframe_str = f"Tính đến quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
        cadence_str = "hàng quý"
    elif report_type == 4:  # Yearly
        timeframe_str = f"Tính đến năm {report_year}"
        cadence_str = "hàng năm"
    else:
        raise ValueError(f"Invalid report_type: {report_type}")

    # Rule: Incorporate industry_code if present
    industry_str = f" trong ngành {industry_code}" if industry_code else ""

    # Assemble the final description
    description = (
        f"{timeframe_str}, {norm_name.lower()}{industry_str} là {value_str}. "
        f"Dữ liệu được cập nhật {cadence_str}."
    )

    return description


def build_context_12(**kwargs):
    """
    Creates a natural language description in Vietnamese for state budget revenue estimates.

    Args:
        **kwargs: A dictionary of keyword arguments containing metric data.
            - report_type (int): The report frequency (1: daily, 2: monthly, 3: quarterly, 4: yearly).
            - report_year (int): The year of the report.
            - report_quarter (int, optional): The quarter of the report (1-4, 6, 9).
            - norm_value (float, optional): The value of the metric.
            - unit_code (str, optional): The unit of the metric.
            - location_code (str, optional): The location code (e.g., 'VN').
            - industry_code (str, optional): The industry code.

    Returns:
        str: A formatted, natural language string in Vietnamese.
    """
    # Baked-in variables
    norm_name = "Thu Ngân sách Nhà Nước (dự toán)"
    norm_type_name = "Cân đối Ngân sách Nhà nước"

    # Retrieve variables from kwargs
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    report_quarter = kwargs.get("report_quarter")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    location_code = kwargs.get("location_code")
    industry_code = kwargs.get("industry_code")

    # Handle location
    location_str = "của Việt Nam" if location_code == "VN" else ""

    # Handle industry
    industry_str = f" cho ngành {industry_code}" if industry_code else ""

    # Determine cadence and reporting period
    cadence_map = {
        1: "hàng ngày",
        2: "hàng tháng",
        3: "hàng quý",
        4: "hàng năm"
    }
    cadence_vn = cadence_map.get(report_type)

    if not cadence_vn:
        raise ValueError(f"Invalid report_type: {report_type}")

    cadence_str = f"Dữ liệu được cập nhật {cadence_vn}."
    period_str = f"năm {report_year}"  # Default period

    if report_type == 3:  # Quarterly logic
        if report_quarter is None:
            raise ValueError(
                "report_quarter must be provided for quarterly reports.")

        if isinstance(report_quarter, str):
            try:
                report_quarter = int(report_quarter)
            except (ValueError, TypeError):
                raise ValueError(
                    f"Invalid report_quarter format: {report_quarter}")

        match report_quarter:
            case 6:
                period_str = f"6 tháng đầu năm {report_year}"
            case 9:
                period_str = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                period_str = f"Quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")

    # Handle missing unit code
    if unit_code is None or unit_code == "":
        base_str = f"Dự toán Thu Ngân sách Nhà nước{location_str}{industry_str} {period_str}"
        return f"{base_str.strip()}: Chỉ số này không thể dùng được do thiếu mã đơn vị."

    # Handle value and unit conversion
    if norm_value is None:
        value_str = "có giá trị không xác định"
    else:
        # Specific instruction to convert to Tỷ VNĐ
        if "Tỷ VNĐ" in unit_code:
            converted_value = norm_value / 1_000_000_000
            # Format with dot as thousands separator for Vietnamese style
            formatted_value = f"{converted_value:,.0f}".replace(",", ".")
            value_str = f"là {formatted_value} tỷ VNĐ"
        else:
            # Fallback for other units
            formatted_value = f"{norm_value:,.0f}".replace(",", ".")
            value_str = f"là {formatted_value} {unit_code}"

    # Assemble the final description
    # Natural phrasing for "Thu Ngân sách Nhà Nước (dự toán)" is "Dự toán Thu Ngân sách Nhà nước"
    natural_norm_name = norm_name.replace('(dự toán)', '').strip()

    main_sentence = f"Dự toán {natural_norm_name}{location_str}{industry_str} {period_str} {value_str}."
    final_description = f"{main_sentence} {cadence_str}"

    return " ".join(final_description.split())


def build_context_120(**kwargs):
    """
    Creates a natural language description for the M2 Money Supply Growth metric.
    """
    # Baked-in variables as required
    norm_name = "Tăng trưởng Cung tiền M2 (YTD)"
    # This variable is baked in but not used in the description
    norm_type_name = "Tín dụng"

    # Retrieve variables from the keyword arguments
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    report_month = kwargs.get("report_month")
    report_quarter = kwargs.get("report_quarter")
    industry_code = kwargs.get("industry_code")

    # Explicitly check for an empty or NULL unit_code
    if unit_code is None or unit_code == "":
        return "Chỉ số này không thể sử dụng được do thiếu mã đơn vị."

    # Determine the update frequency (cadence) from report_type
    cadence_map = {1: "hàng ngày", 2: "hàng tháng",
                   3: "hàng quý", 4: "hàng năm"}
    cadence = cadence_map.get(report_type, "")

    # Build the time period string based on the report type and its specifics
    time_period = ""
    if report_type == 2:  # Monthly
        time_period = f"Tính đến tháng {report_month} năm {report_year}"
    elif report_type == 3:  # Quarterly
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports")
        if isinstance(report_quarter, str):
            report_quarter = int(report_quarter)

        match report_quarter:
            case 6:
                time_period = f"Tính đến 6 tháng đầu năm {report_year}"
            case 9:
                time_period = f"Tính đến 9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_period = f"Tính đến Quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    elif report_type == 4:  # Yearly
        time_period = f"Tính đến năm {report_year}"

    # Build the main clause describing the metric's value
    if norm_value is None:
        main_clause = f"{norm_name} có giá trị không xác định"
    else:
        # Use math.isclose for robust floating-point comparisons to zero
        if math.isclose(norm_value, 0):
            main_clause = f"{norm_name} là {norm_value}{unit_code}"
        elif norm_value > 0:
            main_clause = f"{norm_name} tăng {norm_value}{unit_code}"
        else:  # norm_value < 0
            main_clause = f"{norm_name} giảm {abs(norm_value)}{unit_code}"

    # Assemble the final natural language description
    industry_prefix = f"Đối với ngành {industry_code}, " if industry_code else ""
    description = f"{industry_prefix}{time_period}, {main_clause}. Dữ liệu được cập nhật {cadence}."

    return description


def build_context_121(**kwargs):
    """
    Creates a natural language description in Vietnamese for M2 Money Supply metrics.
    """
    # Baked-in variables as required
    norm_name = "Cung tiền M2"
    norm_type_name = "Tín dụng"

    # Retrieve variables from kwargs
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    industry_code = kwargs.get("industry_code")

    # Handle cases with no unit_code first
    if unit_code is None or unit_code == "":
        return "Chỉ số này không thể sử dụng do thiếu mã đơn vị (unit_code)."

    # Determine cadence and time period based on report_type
    cadence_text = ""
    period_text = ""

    if report_type == 1:  # daily
        cadence_text = "hàng ngày"
        day = kwargs.get("report_day")
        month = kwargs.get("report_month")
        period_text = f"ngày {day} tháng {month} năm {report_year}"
    elif report_type == 2:  # monthly
        cadence_text = "hàng tháng"
        month = kwargs.get("report_month")
        period_text = f"tháng {month} năm {report_year}"
    elif report_type == 3:  # quarterly
        cadence_text = "hàng quý"
        report_quarter = kwargs.get("report_quarter")
        if isinstance(report_quarter, str):
            try:
                report_quarter = int(report_quarter)
            except (ValueError, TypeError):
                raise ValueError(
                    f"Invalid report_quarter format: {report_quarter}")

        match report_quarter:
            case 6:
                period_text = f"6 tháng đầu năm {report_year}"
            case 9:
                period_text = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                period_text = f"quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    elif report_type == 4:  # yearly
        cadence_text = "hàng năm"
        period_text = f"năm {report_year}"

    # Incorporate industry code if present
    industry_clause = f" cho ngành {industry_code}" if industry_code else ""

    # Handle the metric value (NULL, positive, negative, zero)
    if norm_value is None:
        value_clause = "có giá trị không xác định"
    else:
        # Format number with dot as thousand separator for Vietnamese
        formatted_value = f"{norm_value:,.0f}".replace(",", ".")
        value_clause = f"là {formatted_value} {unit_code}"

    # Assemble the final description
    full_norm_name = f"{norm_name} ({norm_type_name})"
    description = f"{full_norm_name}{industry_clause} vào {period_text} {value_clause}."
    cadence_info = f"Dữ liệu được cập nhật {cadence_text}."

    return f"{description} {cadence_info}"


def build_context_122(**kwargs):
    """
    Creates a natural language description in Vietnamese for population metrics.
    """
    # Baked-in variables as per the instructions
    norm_name = "Dân số"
    # This is available but not used as it doesn't add clarity
    norm_type_name = "Tổng quan"

    # Retrieve variables from kwargs
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    industry_code = kwargs.get("industry_code")
    report_quarter = kwargs.get("report_quarter")

    # Explicitly test if unit_code is None or an empty string
    if unit_code is None or unit_code == "":
        return "Số liệu này không thể sử dụng do thiếu đơn vị tính."

    # Determine cadence string based on report_type
    cadence_map = {1: "hàng ngày", 2: "hàng tháng",
                   3: "hàng quý", 4: "hàng năm"}
    cadence_str = cadence_map.get(report_type, "với tần suất không xác định")

    # Build the time string based on report type, year, and quarter
    if not report_year:
        time_str = "giai đoạn báo cáo"  # Fallback if year is missing
    elif report_type == 3 and report_quarter is not None:
        if isinstance(report_quarter, str):
            try:
                report_quarter = int(report_quarter)
            except (ValueError, TypeError):
                raise ValueError(
                    f"Invalid string for report_quarter: {report_quarter}")

        match report_quarter:
            case 6:
                time_str = f"6 tháng đầu năm {report_year}"
            case 9:
                time_str = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_str = f"quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    else:
        # Default for yearly, daily, or monthly reports without a specific sub-period
        time_str = f"năm {report_year}"

    # Incorporate industry code if present
    industry_str = f" cho ngành {industry_code}" if industry_code else ""

    # Handle NULL value case
    if norm_value is None:
        return (
            f"Giá trị cho {norm_name.lower()}{industry_str} trong {time_str} không được ghi nhận. "
            f"Số liệu này được cập nhật {cadence_str}."
        )

    # Handle cases with a value (positive, negative, or zero)
    value_f = f"{norm_value}".replace('.', ',')

    return (
        f"Trong {time_str}, {norm_name}{industry_str} là {value_f} {unit_code}. "
        f"Số liệu này được cập nhật {cadence_str}."
    )


def build_context_123(**kwargs):
    """
    Creates a natural language description in Vietnamese for a given metric.
    """
    # Baked-in variables as per instructions
    norm_name = "Tỷ lệ thất nghiệp thành thị"

    # Retrieve variables from kwargs
    norm_value = kwargs.get("norm_value")
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    report_quarter = kwargs.get("report_quarter")
    industry_code = kwargs.get("industry_code")
    unit_code = kwargs.get("unit_code")

    # Handle cases with no unit_code
    if unit_code is None or unit_code == "":
        return "Chỉ số này không thể sử dụng do thiếu mã đơn vị (unit_code)."

    # Determine cadence string based on report_type
    cadence_map = {
        1: "hàng ngày",
        2: "hàng tháng",
        3: "hàng quý",
        4: "hàng năm"
    }
    cadence_str = cadence_map.get(report_type, "định kỳ không xác định")

    # Construct time period string
    time_period_str = ""
    if report_year:
        if report_type == 3 and report_quarter is not None:
            # This block implements the required quarterly logic
            if isinstance(report_quarter, str):
                try:
                    report_quarter = int(report_quarter)
                except (ValueError, TypeError):
                    raise ValueError(
                        f"Invalid report_quarter: {report_quarter}")

            match report_quarter:
                case 6:
                    time_period_str = f"6 tháng đầu năm {report_year}"
                case 9:
                    time_period_str = f"9 tháng đầu năm {report_year}"
                case 1 | 2 | 3 | 4:
                    time_period_str = f"Quý {report_quarter} năm {report_year}"
                case _:
                    raise ValueError(
                        f"Invalid report_quarter: {report_quarter}")
        else:
            time_period_str = f"Năm {report_year}"

    # Format the metric value
    if norm_value is None:
        value_str = "không xác định"
    else:
        value_str = f"{norm_value}{unit_code}"

    # Incorporate industry code if present
    industry_str = f" cho ngành {industry_code}" if industry_code else ""

    # Assemble the final description
    main_part = f"{norm_name}{industry_str} là {value_str}"
    cadence_part = f"Dữ liệu được cập nhật {cadence_str}."

    if time_period_str:
        description = f"{time_period_str}: {main_part}. {cadence_part}"
    else:
        # Fallback if no time period is specified
        description = f"{main_part.capitalize()}. {cadence_part}"

    return description


def build_context_124(**kwargs):
    """
    Creates a natural language description in Vietnamese for FDI disbursement metrics.
    """
    # --- 1. Baked-in variables ---
    norm_name = "Giải ngân"
    norm_type_name = "Đầu tư trực tiếp nước ngoài"
    full_norm_name = f"{norm_name} vốn {norm_type_name.lower()}"

    # --- 2. Retrieve variables from kwargs ---
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    industry_code = kwargs.get("industry_code")

    # --- 3. Handle edge cases: NULL value and missing unit ---
    if norm_value is None:
        return f"Giá trị của chỉ số {full_norm_name} chưa được xác định."

    if unit_code is None or unit_code == "":
        return f"Số liệu {full_norm_name} không thể sử dụng do thiếu mã đơn vị."

    # --- 4. Determine cadence and time period ---
    cadence = ""
    time_period_str = ""

    if report_type == 1:
        cadence = "hàng ngày"
        report_day = kwargs.get("report_day")
        report_month = kwargs.get("report_month")
        time_period_str = f"Vào ngày {report_day} tháng {report_month} năm {report_year}"
    elif report_type == 2:
        cadence = "hàng tháng"
        report_month = kwargs.get("report_month")
        time_period_str = f"Tính đến tháng {report_month} năm {report_year}"
    elif report_type == 3:
        cadence = "hàng quý"
        report_quarter = kwargs.get("report_quarter")
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports")
        if isinstance(report_quarter, str):
            try:
                report_quarter = int(report_quarter)
            except (ValueError, TypeError):
                raise ValueError(
                    f"Invalid report_quarter format: {report_quarter}")

        match report_quarter:
            case 6:
                time_period_str = f"Lũy kế 6 tháng đầu năm {report_year}"
            case 9:
                time_period_str = f"Lũy kế 9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_period_str = f"Trong quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    elif report_type == 4:
        cadence = "hàng năm"
        time_period_str = f"Trong năm {report_year}"

    # --- 5. Handle optional industry code ---
    industry_str = f" trong ngành {industry_code}" if industry_code else ""

    # --- 6. Assemble the final description ---
    # Using "là" (is/was) for neutrality across positive, negative, and zero values.
    description = (
        f"{time_period_str}, {full_norm_name}{industry_str} "
        f"là {norm_value} {unit_code}. "
        f"Dữ liệu được cập nhật {cadence}."
    )

    return description


def build_context_125(**kwargs):
    """
    Creates a natural language description in Vietnamese for the metric "Tổng tăng trưởng thực GDP".

    Args:
        **kwargs: A dictionary of metric-related key-value pairs.
            report_type (int): 1 (daily), 2 (monthly), 3 (quarterly), 4 (yearly).
            report_year (int): The report year.
            norm_value (float, optional): The value of the metric.
            unit_code (str): The unit of the metric (e.g., '%').
            industry_code (str, optional): The industry code.
            report_quarter (int, optional): The report quarter (1, 2, 3, 4, 6, 9), required if report_type is 3.

    Returns:
        str: A formatted, natural language string in Vietnamese.
    """
    # Baked-in variables
    norm_name = "Tổng tăng trưởng thực GDP"
    norm_type_name = "Tổng sản phẩm quốc nội"

    # Retrieve variables from kwargs
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    report_quarter = kwargs.get("report_quarter")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    industry_code = kwargs.get("industry_code")

    # Handle cases with no unit code
    if unit_code is None or unit_code == "":
        return "Chỉ số này không thể sử dụng do thiếu mã đơn vị."

    # Determine cadence string based on report_type
    cadence_map = {
        1: "hàng ngày",
        2: "hàng tháng",
        3: "hàng quý",
        4: "hàng năm"
    }
    if report_type not in cadence_map:
        raise ValueError(f"Invalid report_type: {report_type}")
    cadence_str = f"Số liệu được cập nhật {cadence_map[report_type]}."

    # Determine the time period string
    time_period_str = ""
    if report_type == 3:  # Quarterly reports
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports")

        if isinstance(report_quarter, str):
            report_quarter = int(report_quarter)

        match report_quarter:
            case 6:
                time_period_str = f"6 tháng đầu năm {report_year}"
            case 9:
                time_period_str = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_period_str = f"quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    else:  # Daily, Monthly, Yearly reports
        time_period_str = f"năm {report_year}"

    # Incorporate industry code if available
    industry_str = f"cho ngành {industry_code} " if industry_code else ""

    # Handle cases where norm_value is NULL
    if norm_value is None:
        return f"{norm_name} {industry_str}cho {time_period_str} chưa có số liệu. {cadence_str}"

    # Assemble the final description
    description = (
        f"{norm_name} {industry_str}cho {time_period_str} "
        f"là {norm_value}{unit_code}. {cadence_str}"
    )

    return description.replace("  ", " ").strip()


def build_context_126(**kwargs):
    """
    Creates a natural language description for GDP at current prices based on provided metrics.
    """
    # Baked-in values as required
    norm_name = "GDP theo giá hiện hành"
    norm_type_name = "Tổng sản phẩm quốc nội"

    # Retrieve variables from kwargs
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    report_quarter = kwargs.get("report_quarter")
    report_month = kwargs.get("report_month")
    industry_code = kwargs.get("industry_code")

    # Early exit if unit_code is missing, as the metric is unusable
    if unit_code is None or unit_code == "":
        return "Chỉ số này không dùng được do thiếu mã đơn vị."

    # Determine cadence string
    if report_type not in [1, 2, 3, 4]:
        raise ValueError(f"Invalid report_type: {report_type}")

    cadence_map = {1: "hàng ngày", 2: "hàng tháng",
                   3: "hàng quý", 4: "hàng năm"}
    cadence_str = cadence_map[report_type]

    # Construct the time period string
    time_period_str = f"của năm {report_year}"  # Default/fallback
    if report_type == 3:  # Quarterly
        if report_quarter is not None:
            if isinstance(report_quarter, str):
                report_quarter = int(report_quarter)
            match report_quarter:
                case 6:
                    time_period_str = f"trong 6 tháng đầu năm {report_year}"
                case 9:
                    time_period_str = f"trong 9 tháng đầu năm {report_year}"
                case 1 | 2 | 3 | 4:
                    time_period_str = f"trong Quý {report_quarter} năm {report_year}"
                case _:
                    raise ValueError(
                        f"Invalid report_quarter: {report_quarter}")
    elif report_type == 2 and report_month:  # Monthly with specific month
        time_period_str = f"trong tháng {report_month} năm {report_year}"

    # Construct industry string if available
    industry_str = f" cho ngành {industry_code}" if industry_code else ""

    # Handle NULL value case
    if norm_value is None:
        return f"Giá trị {norm_name.lower()}{industry_str} {time_period_str} chưa được xác định. Dữ liệu được cập nhật {cadence_str}."

    # Format value for Vietnamese locale (using . as thousand separator)
    if norm_value == int(norm_value):
        formatted_value = f"{int(norm_value):,}".replace(",", ".")
    else:
        formatted_value = f"{norm_value:,.1f}".replace(",", ".")

    value_str = f"{formatted_value} {unit_code}"

    # Final description assembly
    description = f"{norm_name}{industry_str} {time_period_str} là {value_str}. Dữ liệu được cập nhật {cadence_str}."

    return description


def build_context_127(**kwargs):
    """
    Creates a natural language description for the GDP metric.
    """
    norm_name = "GDP theo giá cố định (2010)"
    norm_type_name = "Tổng sản phẩm quốc nội"

    # Retrieve variables from kwargs
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    industry_code = kwargs.get("industry_code")
    report_quarter = kwargs.get("report_quarter")

    # Rule: Handle cases where unit_code is missing
    if not unit_code:
        return "Số liệu này không thể sử dụng do thiếu mã đơn vị."

    # Rule: Map report_type to cadence
    cadence_map = {
        1: "hàng ngày",
        2: "hàng tháng",
        3: "hàng quý",
        4: "hàng năm",
    }
    cadence = cadence_map.get(report_type, "")

    # Build the time period string
    period_str = f"năm {report_year}"
    if report_type == 3 and report_quarter is not None:
        if isinstance(report_quarter, str):
            try:
                report_quarter = int(report_quarter)
            except (ValueError, TypeError):
                raise ValueError(
                    f"Invalid report_quarter format: {report_quarter}")

        # Rule: Dynamically handle special quarterly cases (6 and 9 months)
        match report_quarter:
            case 6:
                period_str = f"6 tháng đầu năm {report_year}"
            case 9:
                period_str = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                period_str = f"quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")

    # Rule: Incorporate industry_code if present
    industry_str = f" của ngành {industry_code}" if industry_code else ""

    # Rule: Handle NULL, positive, negative, or zero values
    if norm_value is None:
        value_str = "là không xác định"
    else:
        value_str = f"là {norm_value} {unit_code}"

    # Assemble the final description
    description = f"{norm_name}{industry_str} {period_str} {value_str}. Dữ liệu được cập nhật {cadence}."

    return description


def build_context_128(**kwargs):
    """
    Generates a Vietnamese natural language description for the GDP structure metric.
    """
    # Baked-in variables as per instructions
    norm_name = "Cơ cấu GDP theo giá hiện tại - Nông nghiệp"
    # norm_type_name 'Tổng sản phẩm quốc nội' is redundant and not used.

    # Retrieve variables from the kwargs dictionary
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    industry_code = kwargs.get("industry_code")
    report_quarter = kwargs.get("report_quarter")

    # Handle cases where unit_code is missing, making the metric unusable
    if unit_code is None or unit_code == "":
        return "Chỉ số này không thể sử dụng do thiếu mã đơn vị."

    # Map report_type to a human-readable cadence string
    cadence_map = {
        1: "hàng ngày",
        2: "hàng tháng",
        3: "hàng quý",
        4: "hàng năm"
    }
    cadence_text = cadence_map.get(report_type, "")

    # Build the time string, handling special quarterly cases
    time_str = ""
    if report_type == 3:  # Quarterly reports
        if report_quarter is None:
            raise ValueError("Missing report_quarter for a quarterly report.")

        if isinstance(report_quarter, str):
            try:
                report_quarter = int(report_quarter)
            except (ValueError, TypeError):
                raise ValueError(
                    f"Invalid report_quarter format: {report_quarter}")

        match report_quarter:
            case 6:
                time_str = f"6 tháng đầu năm {report_year}"
            case 9:
                time_str = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_str = f"quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    elif report_type == 4:  # Yearly reports
        time_str = f"năm {report_year}"
    # Other report types could be handled here if needed

    # Handle cases where the metric value is NULL (None)
    if norm_value is None:
        return f"Giá trị của chỉ số {norm_name} trong {time_str} không có sẵn. Số liệu được cập nhật {cadence_text}."

    # Format the numeric value for Vietnamese locale (using comma as decimal separator)
    value_str = str(norm_value).replace('.', ',')

    # Construct the main sentence and the cadence information
    description = f"{norm_name} trong {time_str} là {value_str}{unit_code}."
    cadence_info = f"Số liệu được cập nhật {cadence_text}."
    full_description = f"{description} {cadence_info}"

    # Prepend industry information if available
    if industry_code:
        # Make the first letter of the original description lowercase for better grammar
        full_description = f"Đối với ngành {industry_code}, {full_description[0].lower()}{full_description[1:]}"

    return full_description


def build_context_129(**kwargs):
    """
    Creates a natural language description for the GDP structure by industry metric.
    """
    # Baked-in variables
    norm_name = "Cơ cấu GDP theo giá hiện tại - Công nghiệp"
    norm_type_name = "Tổng sản phẩm quốc nội"

    # Retrieve variables from kwargs
    norm_value = kwargs.get("norm_value")
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    report_quarter = kwargs.get("report_quarter")
    unit_code = kwargs.get("unit_code")
    industry_code = kwargs.get("industry_code")

    # Handle unusable metric due to missing unit_code
    if unit_code is None or unit_code == "":
        return "Chỉ số này không thể sử dụng do thiếu mã đơn vị."

    # Determine cadence for updates
    cadence_map = {
        1: "hàng ngày",
        2: "hàng tháng",
        3: "hàng quý",
        4: "hàng năm"
    }
    cadence_str = cadence_map.get(report_type)
    if not cadence_str:
        raise ValueError(f"Invalid report_type: {report_type}")
    cadence_sentence = f"Số liệu được cập nhật {cadence_str}."

    # Determine the time period string
    if not report_year:
        raise ValueError("report_year must be provided.")

    time_period_str = ""
    if report_type == 3:  # Quarterly report
        if report_quarter is None:
            raise ValueError(
                "report_quarter must be provided for quarterly reports.")

        if isinstance(report_quarter, str):
            try:
                report_quarter = int(report_quarter)
            except (ValueError, TypeError):
                raise ValueError(
                    f"Invalid report_quarter format: {report_quarter}")

        match report_quarter:
            case 6:
                time_period_str = f"6 tháng đầu năm {report_year}"
            case 9:
                time_period_str = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_period_str = f"Quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    elif report_type == 4:  # Yearly report
        time_period_str = f"năm {report_year}"
    else:  # Daily/Monthly reports (assuming year is sufficient context)
        time_period_str = f"năm {report_year}"

    # Handle NULL norm_value
    if norm_value is None:
        return f"Giá trị cho chỉ số '{norm_name}' trong {time_period_str} không xác định. {cadence_sentence}"

    # Format the value for Vietnamese locale
    value_str = f"{norm_value:,.2f}".replace(
        ",", "X").replace(".", ",").replace("X", ".")

    # Construct the main part of the description by parsing the norm_name
    try:
        base, subject = norm_name.split(" - ", 1)
        main_part = f"{base.lower()} của ngành {subject}"
    except ValueError:
        main_part = f"chỉ số '{norm_name}'"

    # Assemble the final description
    description = f"Trong {time_period_str}, {main_part} là {value_str}{unit_code} trong {norm_type_name}. {cadence_sentence}"

    # Append industry code if available
    if industry_code:
        description += f" Mã ngành: {industry_code}."

    return description


def build_context_13(**kwargs):
    """
    Creates a natural language description in Vietnamese for the given metric.
    """
    # Baked-in variables as per instructions
    norm_name = "Chi chuyển nguồn sang năm sau (dự toán)"
    norm_type_name = "Cân đối Ngân sách Nhà nước"

    # Retrieve variables from kwargs
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    report_quarter = kwargs.get("report_quarter")
    location_code = kwargs.get("location_code")
    industry_code = kwargs.get("industry_code")

    # Handle cases with no unit code
    if unit_code is None or unit_code == "":
        return "Chỉ số này không thể sử dụng được do thiếu mã đơn vị."

    # Determine cadence from report_type
    cadence_map = {
        1: "hàng ngày",
        2: "hàng tháng",
        3: "hàng quý",
        4: "hàng năm"
    }
    if report_type not in cadence_map:
        raise ValueError(f"Invalid report_type: {report_type}")
    cadence_text = f"Dữ liệu được cập nhật {cadence_map[report_type]}."

    # Determine the time period
    time_text = ""
    if report_type == 4:  # Yearly
        time_text = f"năm {report_year}"
    elif report_type == 3:  # Quarterly
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports.")

        if isinstance(report_quarter, str):
            try:
                report_quarter = int(report_quarter)
            except (ValueError, TypeError):
                raise ValueError(
                    f"Invalid report_quarter format: {report_quarter}")

        match report_quarter:
            case 6:
                time_text = f"6 tháng đầu năm {report_year}"
            case 9:
                time_text = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_text = f"quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    # Other report_types can be added here if needed

    # Handle value and unit
    if norm_value is None:
        value_text = "chưa xác định"
    else:
        # Convert VNĐ to Tỷ VNĐ as per instruction
        converted_value = norm_value / 1_000_000_000
        value_text = f"{converted_value:g} Tỷ VNĐ"

    # Build location and industry context
    context_parts = []
    if location_code == "VN":
        context_parts.append("của Việt Nam")
    if industry_code:
        context_parts.append(f"cho ngành {industry_code}")

    context_text = " ".join(context_parts)

    # Assemble the final description
    description = (
        f"Theo chỉ số {norm_type_name}{f' {context_text}' if context_text else ''}, "
        f"{norm_name} cho {time_text} là {value_text}. "
        f"{cadence_text}"
    )

    return description


def build_context_130(**kwargs):
    """
    Creates a natural language description in Vietnamese for the metric
    'Cơ cấu GDP theo giá hiện tại - Dịch vụ'.
    """
    # Hardcoded norm information as per instructions
    norm_name = "Cơ cấu GDP theo giá hiện tại - Dịch vụ"
    norm_type_name = "Tổng sản phẩm quốc nội"

    # Retrieve values from kwargs
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    # The industry_code variable is acknowledged but not explicitly used in the final
    # sentence, as the specific service sector ('Dịch vụ') is already part of the norm_name.
    industry_code = kwargs.get("industry_code")

    # Handle cases where the metric value is NULL
    if norm_value is None:
        return "Giá trị của chỉ số không xác định."

    # Handle cases where the unit code is missing, making the metric unusable
    if unit_code is None or unit_code == "":
        return "Chỉ số này không dùng được do thiếu mã đơn vị."

    # Determine the metric update frequency (cadence) based on report_type
    if report_type == 1:
        cadence = "hàng ngày"
    elif report_type == 2:
        cadence = "hàng tháng"
    elif report_type == 3:
        cadence = "hàng quý"
    elif report_type == 4:
        cadence = "hàng năm"
    else:
        raise ValueError(f"Invalid report_type: {report_type}")

    # Determine the reporting period string, with special logic for quarterly reports
    period_str = ""
    if report_type == 3:  # Logic for quarterly reports
        report_quarter = kwargs.get("report_quarter")
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports.")

        # Ensure report_quarter is an integer for the match statement
        if isinstance(report_quarter, str):
            try:
                report_quarter = int(report_quarter)
            except (ValueError, TypeError):
                raise ValueError(
                    f"Invalid report_quarter format: {report_quarter}")

        match report_quarter:
            case 6:
                period_str = f"6 tháng đầu năm {report_year}"
            case 9:
                period_str = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                period_str = f"Quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")

    elif report_type == 4:  # Logic for yearly reports
        period_str = f"năm {report_year}"
    else:
        # Period generation for other report types is not implemented as it would
        # require additional arguments (e.g., report_month) not specified in the prompt.
        raise NotImplementedError(
            f"Period string generation for report_type '{report_type}' is not implemented.")

    # Format the numeric value for Vietnamese locale (using comma as decimal separator)
    value_str = f"{str(norm_value).replace('.', ',')}{unit_code}"

    # Construct the final, succinct description
    description = f"Vào {period_str}, {norm_name} là {value_str}. Dữ liệu được cập nhật {cadence}."

    return description


def build_context_131(**kwargs):
    """
    Creates a natural language description in Vietnamese for GDP growth in Agriculture.
    """
    # Baked-in variables as required
    norm_name = "Tăng trưởng thực của GDP - Nông nghiệp"
    norm_type_name = "Tổng sản phẩm quốc nội"

    # Retrieve variables from kwargs
    report_type = kwargs.get("report_type")
    report_quarter = kwargs.get("report_quarter")
    report_year = kwargs.get("report_year")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    industry_code = kwargs.get("industry_code")

    # Handle unusable metric case
    if unit_code is None or unit_code == "":
        return "Chỉ số này không sử dụng được do thiếu mã đơn vị."

    # Determine cadence
    cadence_map = {1: "hàng ngày", 2: "hàng tháng",
                   3: "hàng quý", 4: "hàng năm"}
    cadence_text = cadence_map.get(report_type)
    if not cadence_text:
        raise ValueError(f"Invalid report_type: {report_type}")
    cadence_sentence = f"Số liệu được cập nhật {cadence_text}."

    # Determine the time period
    period = ""
    if report_type == 3:  # Quarterly reports have special logic
        if report_quarter is None or report_year is None:
            raise ValueError(
                "report_quarter and report_year are required for quarterly reports.")

        if isinstance(report_quarter, str):
            report_quarter = int(report_quarter)

        match report_quarter:
            case 6:
                period = f"6 tháng đầu năm {report_year}"
            case 9:
                period = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                period = f"Quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    elif report_year:  # For other report types, just use the year
        period = f"năm {report_year}"

    # Format the value text
    if norm_value is None:
        value_text = "có giá trị không xác định"
    else:
        # Format number with comma as decimal separator for Vietnamese
        formatted_value = str(norm_value).replace('.', ',')
        value_text = f"là {formatted_value}{unit_code}"

    # Add industry text if available
    industry_text = f" cho ngành {industry_code}" if industry_code else ""

    # Assemble the final description
    main_sentence = f"{norm_name}{industry_text} {period} {value_text}.".strip()

    return f"{main_sentence} {cadence_sentence}"


def build_context_132(**kwargs):
    """
    Creates a natural language description for the real GDP growth of the industry sector.
    """
    # Baked-in variables as required
    norm_name = "Tăng trưởng thực của GDP - Công nghiệp"
    norm_type_name = "Tổng sản phẩm quốc nội"

    # Retrieve variables from kwargs
    report_type = kwargs.get("report_type")
    report_quarter = kwargs.get("report_quarter")
    report_year = kwargs.get("report_year")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    industry_code = kwargs.get("industry_code")

    # Rule: Handle cases where unit_code is missing
    if unit_code is None or unit_code == "":
        return "Số liệu này không thể sử dụng được do thiếu mã đơn vị."

    # Rule: Determine cadence from report_type
    try:
        report_type_int = int(report_type)
        cadence_map = {1: "hàng ngày", 2: "hàng tháng",
                       3: "hàng quý", 4: "hàng năm"}
        cadence_str = cadence_map[report_type_int]
        cadence_sentence = f"Số liệu được cập nhật {cadence_str}."
    except (ValueError, TypeError, KeyError):
        raise ValueError(f"Invalid or missing report_type: {report_type}")

    # Rule: Build the time period string, handling special quarterly cases
    time_str = ""
    if report_type_int == 3:  # Quarterly report
        if report_quarter is None or report_year is None:
            raise ValueError(
                "report_quarter and report_year must be provided for quarterly reports")

        if isinstance(report_quarter, str):
            try:
                report_quarter = int(report_quarter)
            except ValueError:
                raise ValueError(
                    f"Invalid report_quarter format: {report_quarter}")

        match report_quarter:
            case 6:
                time_str = f"Trong 6 tháng đầu năm {report_year}"
            case 9:
                time_str = f"Trong 9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_str = f"Trong quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    elif report_year:
        # Fallback for other cadences like yearly
        time_str = f"Trong năm {report_year}"
    else:
        raise ValueError("report_year must be provided.")

    # Rule: Handle NULL, positive, negative, or zero values
    if norm_value is None:
        value_str = "có giá trị không xác định"
    else:
        value_abs = abs(norm_value)
        # Format number for Vietnamese locale (e.g., 1.234,56)
        formatted_value = f"{value_abs:,.2f}".replace(
            ",", "X").replace(".", ",").replace("X", ".")

        if norm_value >= 0:
            verb = "đạt"
        else:
            verb = "giảm"  # More natural for negative growth

        value_str = f"{verb} {formatted_value}{unit_code}"

    # Rule: Incorporate industry_code if present
    industry_str = f" (mã ngành {industry_code})" if industry_code else ""

    # Assemble the final description
    description = f"{time_str}, {norm_name}{industry_str} {value_str}. {cadence_sentence}"

    return description


def build_context_133(**kwargs):
    """
    Generates a natural language description in Vietnamese for the real GDP growth metric.
    """
    # Baked-in variables
    norm_name = "Tăng trưởng thực của GDP - Dịch vụ"
    norm_type_name = "Tổng sản phẩm quốc nội"

    # Extract variables from kwargs
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    report_quarter = kwargs.get("report_quarter")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    industry_code = kwargs.get("industry_code")

    # Handle unusable metric due to missing unit
    if unit_code is None or unit_code == "":
        return "Chỉ số này không thể sử dụng được do thiếu mã đơn vị."

    # Determine the update cadence
    cadence_map = {1: "hàng ngày", 2: "hàng tháng",
                   3: "hàng quý", 4: "hàng năm"}
    cadence = cadence_map.get(report_type, "không xác định")

    # Build the timeframe string based on report type
    timeframe = f"năm {report_year}"  # Default timeframe
    if report_type == 3 and report_quarter is not None:
        if isinstance(report_quarter, str):
            try:
                report_quarter = int(report_quarter)
            except (ValueError, TypeError):
                raise ValueError(
                    f"Invalid report_quarter format: {report_quarter}")

        match report_quarter:
            case 6:
                timeframe = f"6 tháng đầu năm {report_year}"
            case 9:
                timeframe = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                timeframe = f"quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")

    industry_modifier = f" cho ngành {industry_code}" if industry_code else ""

    # Handle NULL (None) value case
    if norm_value is None:
        return f"Vào {timeframe}, giá trị cho chỉ số {norm_name}{industry_modifier} chưa được ghi nhận."

    # Process the metric value and create the main clause
    try:
        value = float(norm_value)
    except (ValueError, TypeError):
        return f"Giá trị '{norm_value}' của chỉ số không hợp lệ."

    value_str = f"{abs(value):g}{unit_code}"

    if value > 0:
        main_clause = f"chỉ số {norm_name}{industry_modifier} đạt {value_str}"
    elif value < 0:
        main_clause = f"chỉ số {norm_name}{industry_modifier} giảm {value_str}"
    else:  # value is 0
        main_clause = f"chỉ số {norm_name}{industry_modifier} không thay đổi"

    # Assemble the final description
    description = (
        f"Vào {timeframe}, {main_clause}. "
        f"Đây là một chỉ số của {norm_type_name} và được cập nhật {cadence}."
    )

    return description


def build_context_134(**kwargs):
    """
    Creates a natural language description for the current GDP of the Agriculture sector.
    """
    # Baked-in constant values
    norm_name = "Giá trị GDP hiện hành - Nông nghiệp"
    norm_type_name = "Tổng sản phẩm quốc nội"

    # Retrieve variables from kwargs
    report_type = kwargs.get("report_type")
    report_quarter = kwargs.get("report_quarter")
    report_year = kwargs.get("report_year")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    industry_code = kwargs.get("industry_code")

    # Handle cases with no unit code
    if unit_code is None or unit_code == "":
        return "Chỉ số này không thể sử dụng được do thiếu mã đơn vị."

    # Determine the update frequency (cadence)
    cadence_map = {1: "hàng ngày", 2: "hàng tháng",
                   3: "hàng quý", 4: "hàng năm"}
    cadence = cadence_map.get(report_type, "định kỳ")
    update_frequency_text = f"Dữ liệu được cập nhật {cadence}."

    # Dynamically build the time period string based on the report quarter
    if report_quarter is None or report_year is None:
        raise ValueError(
            "report_quarter and report_year are required for this context.")

    if isinstance(report_quarter, str):
        try:
            report_quarter = int(report_quarter)
        except (ValueError, TypeError):
            raise ValueError(
                f"Invalid report_quarter format: {report_quarter}")

    time_period = ""
    match report_quarter:
        case 6:
            time_period = f"6 tháng đầu năm {report_year}"
        case 9:
            time_period = f"9 tháng đầu năm {report_year}"
        case 1 | 2 | 3 | 4:
            time_period = f"quý {report_quarter} năm {report_year}"
        case _:
            raise ValueError(f"Invalid report_quarter: {report_quarter}")

    # Handle cases where the value is unknown (NULL)
    if norm_value is None:
        return f"{norm_name} trong {time_period} có giá trị không xác định. {update_frequency_text}"

    # Incorporate industry code if present
    name_part = f"{norm_name} (mã ngành {industry_code})" if industry_code else norm_name

    # Format the number for Vietnamese locale (e.g., 1.234,5)
    is_negative = norm_value < 0
    temp_val = abs(norm_value)

    rounded_val = round(temp_val, 1)

    if rounded_val == int(rounded_val):
        formatted_value = f"{int(rounded_val):,}".replace(",", ".")
    else:
        parts = str(rounded_val).split('.')
        int_part = int(parts[0])
        frac_part = parts[1]
        formatted_value = f"{int_part:,}".replace(",", ".") + f",{frac_part}"

    if is_negative:
        formatted_value = "-" + formatted_value

    # Assemble the final natural language description
    return f"{name_part} trong {time_period} đạt {formatted_value} {unit_code}. {update_frequency_text}"


def build_context_135(**kwargs):
    """
    Creates a natural language description in Vietnamese for the current GDP of the industry sector.
    """
    # Baked-in norm name and type name as required
    norm_name = "Giá trị GDP hiện hành - Công nghiệp"
    norm_type_name = "Tổng sản phẩm quốc nội"

    # Extract variables from kwargs
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")

    # Handle cases where unit_code is missing, making the metric unusable
    if not unit_code:  # handles None or ""
        return "Số liệu này không thể sử dụng do thiếu mã đơn vị."

    # Determine cadence based on report_type
    cadence_map = {1: "hàng ngày", 2: "hàng tháng",
                   3: "hàng quý", 4: "hàng năm"}
    cadence = cadence_map.get(report_type)
    if not cadence:
        raise ValueError(f"Invalid report_type: {report_type}")

    # Determine the time period string, with special handling for quarterly reports
    period_str = f"Trong năm {report_year}"  # Default period string
    if report_type == 3:
        report_quarter = kwargs.get("report_quarter")
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports.")
        if isinstance(report_quarter, str):
            report_quarter = int(report_quarter)

        match report_quarter:
            case 6:
                period_str = f"Trong 6 tháng đầu năm {report_year}"
            case 9:
                period_str = f"Trong 9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                period_str = f"Trong quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")

    # Define the subject of the sentence
    subject = f"giá trị {norm_type_name} (GDP) hiện hành của ngành công nghiệp"

    # Handle NULL (None) values for the metric
    if norm_value is None:
        return f"{period_str}, {subject} chưa được ghi nhận. Số liệu được cập nhật {cadence}."

    # Format the numeric value for Vietnamese locale (e.g., 1.234.567,8)
    formatted_value = "{:,.1f}".format(norm_value).replace(
        ",", "X").replace(".", ",").replace("X", ".")

    # Choose the appropriate verb based on the value
    verb = "đạt" if norm_value >= 0 else "là"

    # Construct the final description
    description = f"{period_str}, {subject} {verb} {formatted_value} {unit_code}. Số liệu được cập nhật {cadence}."

    return description


def build_context_136(**kwargs):
    """
    Generates a Vietnamese natural language description for the GDP Services metric.
    """
    # Baked-in variables
    norm_name = "Giá trị GDP hiện hành - Dịch vụ"
    # norm_type_name is not used for succinctness as "GDP" is in norm_name.

    # Retrieve variables from kwargs
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    industry_code = kwargs.get("industry_code")

    # Handle cases with no unit_code
    if not unit_code:
        return "Chỉ số này không thể sử dụng được do thiếu mã đơn vị."

    # Determine cadence based on report_type
    cadence_map = {
        1: "hàng ngày",
        2: "hàng tháng",
        3: "hàng quý",
        4: "hàng năm"
    }
    cadence = cadence_map.get(report_type)
    cadence_str = f"Số liệu được cập nhật {cadence}." if cadence else ""

    # Build the time period string
    time_period_str = ""
    if report_type == 3:  # Quarterly
        report_quarter = kwargs.get("report_quarter")
        if report_quarter is None:
            raise ValueError(
                "Quarterly report_type (3) requires a report_quarter.")
        if isinstance(report_quarter, str):
            report_quarter = int(report_quarter)

        match report_quarter:
            case 6:
                time_period_str = f"6 tháng đầu năm {report_year}"
            case 9:
                time_period_str = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_period_str = f"quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")

    elif report_type == 4:  # Yearly
        time_period_str = f"năm {report_year}"
    elif report_type == 2:  # Monthly
        report_month = kwargs.get("report_month")
        time_period_str = f"tháng {report_month} năm {report_year}"

    # Build the value clause
    if norm_value is None:
        value_clause = "có giá trị chưa xác định"
    else:
        # Format number for Vietnamese locale (e.g., 1.234,5)
        formatted_value = f"{norm_value:,.1f}".replace(
            ",", "X").replace(".", ",").replace("X", ".")
        if formatted_value.endswith(",0"):
            formatted_value = formatted_value[:-2]
        value_clause = f"đạt {formatted_value} {unit_code}"

    # Incorporate industry code if present
    industry_str = f" cho ngành {industry_code}" if industry_code else ""

    # Assemble the final description
    prefix = "Trong"
    main_clause = f"{prefix} {time_period_str}, {norm_name.lower()}{industry_str} {value_clause}."

    return f"{main_clause} {cadence_str}".strip()


def build_context_137(**kwargs):
    """
    Creates a natural language description in Vietnamese for a specific economic norm.

    This function generates a description for the metric 'GDP theo giá cố định (2010) - Nông nghiệp'
    based on the provided time-series data.
    """
    # Baked-in variables as per the requirements
    norm_name = "GDP theo giá cố định (2010) - Nông nghiệp"
    # norm_type_name = "Tổng sản phẩm quốc nội" # Not used as it doesn't add illustration

    # Retrieve variables from the kwargs dictionary
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    report_quarter = kwargs.get("report_quarter")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    industry_code = kwargs.get("industry_code")

    # Handle cases with no unit code
    if unit_code is None or unit_code == "":
        return "Chỉ số này không thể sử dụng do thiếu mã đơn vị."

    # Determine the reporting cadence
    cadence_map = {
        1: "hàng ngày",
        2: "hàng tháng",
        3: "hàng quý",
        4: "hàng năm"
    }
    if report_type not in cadence_map:
        raise ValueError(f"Invalid report_type: {report_type}")
    cadence_str = cadence_map[report_type]

    # Determine the time period string based on the report type and quarter
    time_period_str = ""
    if report_type == 3:  # Quarterly reports
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports")

        # Ensure report_quarter is an integer for the match-case
        try:
            report_quarter = int(report_quarter)
        except (ValueError, TypeError):
            raise ValueError(
                f"Invalid report_quarter format: {kwargs.get('report_quarter')}")

        match report_quarter:
            case 6:
                time_period_str = f"6 tháng đầu năm {report_year}"
            case 9:
                time_period_str = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_period_str = f"Quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    elif report_type == 4:  # Yearly reports
        time_period_str = f"năm {report_year}"
    # Other report types can be added here if needed

    # Handle cases where the metric value is unknown (NULL)
    if norm_value is None:
        return f"Giá trị cho {norm_name} trong {time_period_str} chưa có. Số liệu được cập nhật {cadence_str}."

    # Format the numeric value for Vietnamese locale (e.g., 192.991,0)
    formatted_value = f"{norm_value:,.1f}".replace(
        ",", "X").replace(".", ",").replace("X", ".")

    # Incorporate industry code if available
    industry_str = f" cho ngành {industry_code}" if industry_code else ""

    # Assemble the final natural language description
    description = (
        f"{norm_name}{industry_str} trong {time_period_str} đạt {formatted_value} {unit_code}. "
        f"Số liệu được cập nhật {cadence_str}."
    )

    return description


def build_context_138(**kwargs):
    """
    Generates a Vietnamese natural language description for the GDP - Industry metric.

    Args:
        **kwargs: A dictionary of metric-related parameters.
            - report_type (int): The frequency of the report (1: daily, 2: monthly, 3: quarterly, 4: yearly).
            - report_year (int): The report year.
            - report_quarter (int): The report quarter (1-4, or 6 for first 6 months, 9 for first 9 months).
            - norm_value (float/None): The value of the metric.
            - unit_code (str/None): The unit of the metric.
            - industry_code (str/None): The industry code (optional).

    Returns:
        A formatted string in Vietnamese describing the metric.
    """
    # Baked-in variables
    norm_name = "GDP theo giá cố định (2010) - Công nghiệp"

    # Retrieve variables from kwargs
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    report_quarter = kwargs.get("report_quarter")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    industry_code = kwargs.get("industry_code")

    # Check for unusable metric due to missing unit_code
    if unit_code is None or unit_code == "":
        return "Chỉ số này không thể sử dụng được do thiếu mã đơn vị."

    # Determine cadence
    if report_type == 1:
        cadence_string = "hàng ngày"
    elif report_type == 2:
        cadence_string = "hàng tháng"
    elif report_type == 3:
        cadence_string = "hàng quý"
    elif report_type == 4:
        cadence_string = "hàng năm"
    else:
        # Assuming report_type is always valid as per instructions.
        cadence_string = ""

    # Build time phrase, handling special quarterly cases
    time_phrase = ""
    if report_type == 3:
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports")

        if isinstance(report_quarter, str):
            try:
                report_quarter = int(report_quarter)
            except (ValueError, TypeError):
                raise ValueError(
                    f"Invalid non-integer report_quarter: {report_quarter}")

        match report_quarter:
            case 6:
                time_phrase = f"6 tháng đầu năm {report_year}"
            case 9:
                time_phrase = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_phrase = f"quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    else:
        # Basic time phrase for non-quarterly reports (can be expanded if needed)
        time_phrase = f"năm {report_year}"

    # Handle optional industry code
    industry_phrase = f" cho ngành {industry_code}" if industry_code else ""

    # Handle norm_value (NULL or numeric)
    if norm_value is None:
        value_phrase = "có giá trị chưa xác định"
    else:
        # Format number with '.' as thousand separator for Vietnamese locale
        formatted_value = f"{norm_value:,.0f}".replace(",", ".")
        value_phrase = f"đạt {formatted_value} {unit_code}"

    # Assemble the final description
    description = (
        f"{norm_name}{industry_phrase} trong {time_phrase} {value_phrase}. "
        f"Số liệu được cập nhật {cadence_string}."
    )

    return description


def build_context_139(**kwargs):
    """
    Generates a Vietnamese natural language description for the GDP (services) norm.

    This function creates a succinct description of the Gross Domestic Product
    for the services sector at constant 2010 prices, handling different reporting
    periods, values, and units.
    """
    # Baked-in metadata for the specific norm
    norm_name = "GDP theo giá cố định (2010) - Dịch vụ"
    norm_type_name = "Tổng sản phẩm quốc nội"

    # Retrieve data from keyword arguments
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    report_quarter = kwargs.get("report_quarter")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    industry_code = kwargs.get("industry_code")

    # Handle cases where the unit is missing, making the metric unusable
    if unit_code is None or unit_code == "":
        return "Số liệu này không thể sử dụng do thiếu mã đơn vị."

    # Determine the time period string based on report type and quarter
    period_str = ""
    if report_type == 3 and report_year and report_quarter is not None:
        if isinstance(report_quarter, str):
            try:
                report_quarter = int(report_quarter)
            except (ValueError, TypeError):
                raise ValueError(f"Invalid report_quarter: {report_quarter}")

        # Dynamically handle single vs. cumulative quarters (6 & 9 months)
        match report_quarter:
            case 6:
                period_str = f"6 tháng đầu năm {report_year}"
            case 9:
                period_str = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                period_str = f"Quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    elif report_year:
        period_str = f"Năm {report_year}"  # Fallback for other types
    else:
        period_str = "Trong kỳ"  # Generic fallback

    # Format the value string, handling NULL, positive, negative, and zero cases
    if norm_value is None:
        value_str = "có giá trị không xác định"
    else:
        formatted_value = f"{norm_value:,.0f}".replace(",", ".")
        value_str = f"đạt {formatted_value} {unit_code}"

    # Construct the metric name, incorporating industry if available
    metric_str = f"{norm_type_name}: {norm_name}"
    if industry_code:
        metric_str += f" cho ngành {industry_code}"

    # Determine the update frequency (cadence) string
    cadence_map = {1: "hàng ngày", 2: "hàng tháng",
                   3: "theo quý", 4: "hàng năm"}
    cadence_str = f"Số liệu được cập nhật {cadence_map.get(report_type, 'định kỳ')}."

    # Assemble the final, natural language description
    description = f"{period_str}, {metric_str} {value_str}. {cadence_str}"

    return description


def build_context_14(**kwargs):
    """
    Generates a natural language description for the state budget balance metric.
    """
    # Baked-in variables
    norm_name = "Chi bổ sung từ Ngân sách Trung Ương cho Ngân sách Địa Phương (dự toán)"
    norm_type_name = "Cân đối Ngân sách Nhà nước"

    # Retrieve variables from kwargs
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    location_code = kwargs.get("location_code")
    industry_code = kwargs.get("industry_code")
    report_quarter = kwargs.get("report_quarter")

    # Rule: Handle cases where unit_code is missing
    if unit_code is None or unit_code == "":
        return "Chỉ số này không thể sử dụng do thiếu mã đơn vị."

    # Rule: Convert unit to "Tỷ VNĐ" based on instruction
    unit_str = "Tỷ VNĐ"

    # Rule: Generate "cadence" from "report_type"
    cadence_map = {
        1: "hàng ngày",
        2: "hàng tháng",
        3: "hàng quý",
        4: "hàng năm"
    }
    cadence = cadence_map.get(report_type, "")

    # Build the time period string
    time_str = ""
    if report_type == 4:  # Yearly
        time_str = f"Năm {report_year}"
    elif report_type == 3:  # Quarterly
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports")

        if isinstance(report_quarter, str):
            try:
                report_quarter = int(report_quarter)
            except (ValueError, TypeError):
                raise ValueError(
                    f"Invalid report_quarter format: {report_quarter}")

        match report_quarter:
            case 6:
                quarter_str = "6 tháng đầu năm"
            case 9:
                quarter_str = "9 tháng đầu năm"
            case 1 | 2 | 3 | 4:
                quarter_str = f"Quý {report_quarter}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
        time_str = f"{quarter_str} {report_year}"
    elif report_type == 2:  # Monthly
        report_month = kwargs.get("report_month", "[chưa xác định]")
        time_str = f"Tháng {report_month} năm {report_year}"
    elif report_type == 1:  # Daily
        report_date = kwargs.get("report_date", "[chưa xác định]")
        time_str = f"Ngày {report_date}"

    # Build optional components
    location_str = " tại Việt Nam" if location_code == "VN" else ""
    industry_str = f" cho ngành {industry_code}" if industry_code else ""

    # Build the main sentence based on norm_value
    if norm_value is None:
        main_sentence = f"{time_str}, {norm_name}{industry_str}{location_str} có giá trị chưa xác định."
    else:
        # Format numbers to be more readable in Vietnamese style (dots as separators)
        formatted_value = f"{norm_value:,.0f}".replace(
            ",", ".") if isinstance(norm_value, (int, float)) else norm_value
        main_sentence = f"{time_str}, {norm_name}{industry_str}{location_str} là {formatted_value} {unit_str}."

    # Build the second, contextual sentence
    second_sentence = f"Chỉ tiêu này thuộc nhóm {norm_type_name} và được cập nhật {cadence}."

    return f"{main_sentence} {second_sentence}"


def build_context_15(**kwargs):
    """
    Creates a natural language description for the metric 'Chi nộp trả Ngân sách Trung Ương (dự toán)'.
    """
    # Baked-in variables as required by the prompt
    norm_name = "Chi nộp trả Ngân sách Trung Ương (dự toán)"
    norm_type_name = "Cân đối Ngân sách Nhà nước"

    # Retrieve variables from kwargs
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    location_code = kwargs.get("location_code")
    industry_code = kwargs.get("industry_code")

    # Explicitly check for an empty or NULL unit_code
    if unit_code is None or unit_code == "":
        return "Chỉ số này không thể sử dụng do thiếu mã đơn vị."

    # Determine cadence and time period phrases
    time_phrase = ""
    cadence_phrase = ""

    if report_type == 1:
        cadence_phrase = "hàng ngày"
        day = kwargs.get("report_day")
        month = kwargs.get("report_month")
        time_phrase = f"cho ngày {day}/{month}/{report_year}"
    elif report_type == 2:
        cadence_phrase = "hàng tháng"
        month = kwargs.get("report_month")
        time_phrase = f"cho tháng {month}/{report_year}"
    elif report_type == 3:
        cadence_phrase = "hàng quý"
        report_quarter = kwargs.get("report_quarter")
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports.")
        if isinstance(report_quarter, str):
            report_quarter = int(report_quarter)

        match report_quarter:
            case 6:
                time_phrase = f"cho 6 tháng đầu năm {report_year}"
            case 9:
                time_phrase = f"cho 9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_phrase = f"cho quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    elif report_type == 4:
        cadence_phrase = "hàng năm"
        time_phrase = f"cho năm {report_year}"

    # Assemble the main sentence components
    components = [f"Dự toán {norm_name}"]

    if industry_code:
        components.append(f"trong ngành {industry_code}")

    location_map = {"VN": "Việt Nam"}
    if location_code:
        components.append(
            f"tại {location_map.get(location_code, location_code)}")

    components.append(time_phrase)

    # Handle value, including NULL case and unit conversion
    if norm_value is None:
        components.append("có giá trị chưa xác định.")
    else:
        # Convert from VNĐ to Tỷ VNĐ as per instruction
        value_in_billions = norm_value / 1_000_000_000
        # Use 'g' format to be concise for both integers and floats
        formatted_value = f"{value_in_billions:g}"
        components.append(f"là {formatted_value} Tỷ VNĐ.")

    main_sentence = " ".join(components)

    # Add the final context sentence with norm_type_name and cadence
    context_sentence = f"Chỉ số này thuộc nhóm {norm_type_name} và được cập nhật {cadence_phrase}."

    return f"{main_sentence} {context_sentence}"


def build_context_16(**kwargs):
    """
    Creates a natural language description for the state budget deficit/surplus metric.
    """
    # Static values baked into the code
    norm_name = "Bội chi ngân sách nhà nước/ kết dư ngân sách nhà nước (dự toán)"
    norm_type_name = "Cân đối Ngân sách Nhà nước"

    # Retrieve variables from kwargs
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    report_quarter = kwargs.get("report_quarter")
    location_code = kwargs.get("location_code")
    industry_code = kwargs.get("industry_code")

    # Handle unusable metric due to missing unit_code
    if unit_code is None or unit_code == "":
        return "Số liệu này không thể sử dụng do thiếu mã đơn vị."

    # Handle NULL norm_value
    if norm_value is None:
        return f"Giá trị của chỉ số '{norm_name}' không xác định."

    # Unit conversion and value formatting
    value = norm_value / 1_000_000_000_000
    unit = "Tỷ VNĐ"

    if value < 0:
        formatted_value = "-" + "{:,.0f}".format(abs(value)).replace(",", ".")
    else:
        formatted_value = "{:,.0f}".format(value).replace(",", ".")

    # Determine cadence (update frequency)
    cadence_map = {1: "hàng ngày", 2: "hàng tháng",
                   3: "hàng quý", 4: "hàng năm"}
    cadence = cadence_map.get(report_type)
    if not cadence:
        raise ValueError(f"Invalid report_type: {report_type}")

    # Determine the time period string
    period_str = ""
    if report_type == 4:  # Yearly
        period_str = f"cho năm {report_year}"
    elif report_type == 3:  # Quarterly
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports")

        if isinstance(report_quarter, str):
            try:
                report_quarter = int(report_quarter)
            except (ValueError, TypeError):
                raise ValueError(
                    f"Invalid report_quarter format: {report_quarter}")

        match report_quarter:
            case 6:
                period_str = f"lũy kế 6 tháng đầu năm {report_year}"
            case 9:
                period_str = f"lũy kế 9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                period_str = f"cho quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")

    # Determine location and industry strings
    location_map = {"VN": "của Việt Nam"}
    location_str = location_map.get(location_code, "")
    industry_str = f"cho ngành {industry_code}" if industry_code else ""

    # Assemble the final description
    parts = [
        f"{norm_name}, thuộc {norm_type_name},",
        location_str,
        industry_str,
        period_str,
        f"là {formatted_value} {unit}"
    ]

    main_sentence = " ".join(filter(None, parts))
    cadence_sentence = f"Dữ liệu được cập nhật {cadence}."

    return f"{main_sentence}. {cadence_sentence}"


def build_context_17(**kwargs):
    """
    Creates a natural language description for the budget deficit to GDP ratio metric.
    """
    # Baked-in variables specific to this context
    norm_name = "Tỷ lệ bội chi so GDP (dự toán)"
    norm_type_name = "Cân đối Ngân sách Nhà nước"

    # Retrieve variables from keyword arguments
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    report_quarter = kwargs.get("report_quarter")
    location_code = kwargs.get("location_code")
    industry_code = kwargs.get("industry_code")

    # Check for unit_code, which is essential for usability
    if unit_code is None or unit_code == "":
        return "This metric is unusable due to a lack of unit_code."

    # Format the metric value
    if norm_value is None:
        value_str = "không xác định"
    else:
        # This metric is a ratio ("Tỷ lệ"), so it should be formatted as a percentage
        # for a natural language description.
        value_str = f"{float(norm_value) * 100:g}%".replace('.', ',')

    # Determine the reporting cadence and time period string
    if not report_type:
        raise ValueError("report_type is required to determine cadence.")

    cadence_map = {1: "hàng ngày", 2: "hàng tháng",
                   3: "hàng quý", 4: "hàng năm"}
    cadence = cadence_map.get(report_type)
    if not cadence:
        raise ValueError(f"Invalid report_type: {report_type}")

    time_str = f"năm {report_year}"  # Default time string
    if report_type == 3:  # Handle special quarterly logic
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports.")

        # Ensure report_quarter is an integer for the match statement
        if isinstance(report_quarter, str):
            try:
                report_quarter = int(report_quarter)
            except (ValueError, TypeError):
                raise ValueError(
                    f"Invalid report_quarter format: {report_quarter}")

        match report_quarter:
            case 6:
                time_str = f"6 tháng đầu năm {report_year}"
            case 9:
                time_str = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_str = f"quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(
                    f"Invalid report_quarter value: {report_quarter}")

    # Build the location and industry strings if they exist
    location_str = f"của {location_code}" if location_code == "VN" else ""
    industry_str = f"thuộc ngành {industry_code}" if industry_code else ""

    # Assemble the final description
    parts = [norm_name, location_str, industry_str, time_str]
    description = " ".join(filter(None, parts))
    description += f" là {value_str}."
    description += f" Dữ liệu được cập nhật {cadence}."

    return description


def build_context_18(**kwargs):
    # Baked-in variables
    norm_name = "Bội chi Ngân sách Trung Ương/Kết dư Ngân sách Trung Ương (dự toán)"
    norm_type_name = "Cân đối Ngân sách Nhà nước"

    # Retrieve variables from kwargs
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    report_quarter = kwargs.get("report_quarter")
    report_month = kwargs.get("report_month")
    location_code = kwargs.get("location_code")
    industry_code = kwargs.get("industry_code")

    # Rule: Check for unusable metric
    if unit_code is None or unit_code == "":
        return "Số liệu này không thể sử dụng do thiếu mã đơn vị."

    # Rule: Determine cadence
    cadence_map = {1: "hàng ngày", 2: "hàng tháng",
                   3: "hàng quý", 4: "hàng năm"}
    cadence_str = cadence_map.get(report_type)
    if not cadence_str:
        raise ValueError(f"Invalid report_type: {report_type}")
    cadence_sentence = f"Số liệu được cập nhật {cadence_str}."

    # Build time context string
    time_context = ""
    if cadence_str == "hàng năm":
        time_context = f"cho năm {report_year}"
    elif cadence_str == "hàng tháng":
        time_context = f"cho tháng {report_month}/{report_year}"
    elif cadence_str == "hàng quý":
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports")
        if isinstance(report_quarter, str):
            report_quarter = int(report_quarter)

        match report_quarter:
            case 6:
                time_context = f"cho 6 tháng đầu năm {report_year}"
            case 9:
                time_context = f"cho 9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_context = f"cho quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")

    # Build location and industry context
    location_context = " của Việt Nam" if location_code == "VN" else ""
    industry_context = f" trong ngành {industry_code}" if industry_code else ""

    # Handle NULL value case
    if norm_value is None:
        metric_name = "Bội chi/kết dư Ngân sách Trung ương (dự toán)"
        value_phrase = "có giá trị không xác định"
        return f"Dự toán {metric_name}{location_context}{industry_context} {time_context} {value_phrase}. {cadence_sentence}"

    # Handle numeric values
    value = float(norm_value)
    value_in_billions = value / 1_000_000_000
    # Use dot as a thousands separator for Vietnamese
    formatted_value = f"{abs(value_in_billions):,.0f}".replace(",", ".")

    if value > 0:
        metric_name = "bội chi Ngân sách Trung ương"
        value_phrase = f"là {formatted_value} tỷ VNĐ"
    elif value < 0:
        metric_name = "kết dư Ngân sách Trung ương"
        value_phrase = f"là {formatted_value} tỷ VNĐ"
    else:
        metric_name = "cân bằng Ngân sách Trung ương"
        value_phrase = "là 0 tỷ VNĐ"

    # Assemble the final description
    description = (
        f"Dự toán {metric_name}{location_context}{industry_context} "
        f"{time_context} {value_phrase}. {cadence_sentence}"
    )

    return description


def build_context_19(**kwargs):
    """
    Creates a natural language description in Vietnamese for local budget metrics.
    """
    # Retrieve variables from kwargs
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    report_quarter = kwargs.get("report_quarter")
    location_code = kwargs.get("location_code")
    industry_code = kwargs.get("industry_code")

    # Baked-in norm names
    norm_name = "Bội chi Ngân sách Địa Phương/Kết dư Ngân sách Địa Phương (dự toán)"
    norm_type_name = "Cân đối Ngân sách Nhà nước"

    # Handle NULL value case
    if norm_value is None:
        return f"Giá trị cho chỉ số '{norm_name}' chưa được xác định."

    # Handle unit code; add disclaimer if empty
    if unit_code is None or unit_code == "":
        return "Chỉ số này không thể sử dụng do thiếu mã đơn vị."

    # Process value and unit
    value_str = ""
    if "Tỷ VNĐ" in unit_code:
        converted_value = norm_value / 1_000_000_000
        # Format for Vietnamese locale (dots for thousand separators)
        value_str = f"{converted_value:,.0f} tỷ VNĐ".replace(",", ".")
    else:
        # Fallback for any other unit
        value_str = f"{norm_value:,.0f} {unit_code}".replace(",", ".")

    # Determine cadence and time period based on report_type
    period_str = ""
    cadence_str = ""

    if isinstance(report_type, str):
        report_type = int(report_type)

    if report_type == 1:
        cadence_str = "cập nhật hàng ngày"
        period_str = f"ngày {kwargs.get('base_period')}" if kwargs.get(
            'base_period') else f"năm {report_year}"
    elif report_type == 2:
        cadence_str = "cập nhật hàng tháng"
        period_str = f"tháng {kwargs.get('report_month', 'N/A')}/{report_year}"
    elif report_type == 3:  # Quarterly
        cadence_str = "cập nhật hàng quý"
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports.")

        if isinstance(report_quarter, str):
            report_quarter = int(report_quarter)

        # Dynamically handle different quarter representations
        match report_quarter:
            case 6:
                period_str = f"6 tháng đầu năm {report_year}"
            case 9:
                period_str = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                period_str = f"quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    elif report_type == 4:
        cadence_str = "cập nhật hàng năm"
        period_str = f"năm {report_year}"
    else:
        raise ValueError(f"Invalid report_type: {report_type}")

    # Incorporate location and industry if available
    location_str = ""
    if location_code == "VN":
        location_str = " của Việt Nam"
    elif location_code:
        location_str = f" của {location_code}"

    industry_str = ""
    if industry_code:
        industry_str = f" cho ngành {industry_code}"

    # Assemble the final description
    description = (
        f"{norm_name}{location_str}{industry_str} cho {period_str} "
        f"là {value_str}. "
        f"Chỉ số này thuộc nhóm {norm_type_name} và được {cadence_str}."
    )

    return description


def build_context_2(**kwargs):
    """
    Generates a natural language description for a specific economic norm.
    """
    # Baked-in variables as per instructions
    norm_name = "Thu bổ sung từ Ngân sách Trung Ương (dự toán)"
    norm_type_name = "Cân đối Ngân sách Nhà nước"
    unit = "Tỷ VNĐ"

    # Retrieve variables from kwargs
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    location_code = kwargs.get("location_code")
    industry_code = kwargs.get("industry_code")
    report_quarter = kwargs.get("report_quarter")

    # Handle cases with no unit code
    if unit_code is None or unit_code == "":
        return "Chỉ số này không thể sử dụng được do thiếu mã đơn vị."

    # Determine cadence and time period string
    cadence_map = {1: "hàng ngày", 2: "hàng tháng",
                   3: "hàng quý", 4: "hàng năm"}
    cadence_str = cadence_map.get(report_type)
    if not cadence_str:
        raise ValueError(f"Invalid report_type: {report_type}")

    time_part = ""
    if report_type == 4:  # Yearly
        time_part = f"năm {report_year}"
    elif report_type == 2:  # Monthly
        report_month = kwargs.get("report_month")
        time_part = f"tháng {report_month}/{report_year}"
    elif report_type == 3:  # Quarterly
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports")

        # Convert report_quarter to int if it's a string
        if isinstance(report_quarter, str):
            try:
                report_quarter = int(report_quarter)
            except (ValueError, TypeError):
                raise ValueError(
                    f"Invalid report_quarter format: {report_quarter}")

        match report_quarter:
            case 6:
                time_part = f"6 tháng đầu năm {report_year}"
            case 9:
                time_part = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_part = f"Quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    elif report_type == 1:  # Daily
        base_period = kwargs.get("base_period")
        time_part = f"ngày {base_period}"

    # Build location and industry parts
    location_str = "Việt Nam" if location_code == "VN" else location_code
    industry_str = f" trong ngành {industry_code}" if industry_code else ""

    # Create a more natural phrasing for this specific norm_name
    modified_norm_name = "Dự toán " + norm_name.replace(" (dự toán)", "")

    # Construct the final description based on whether norm_value is known
    if norm_value is None:
        return (f"Giá trị cho {modified_norm_name} cho {time_part}{industry_str} tại {location_str} chưa được xác định. "
                f"Chỉ số này thuộc nhóm {norm_type_name} và được cập nhật {cadence_str}.")
    else:
        # Format number with Vietnamese standard (dots for thousands separators)
        value_str = f"{norm_value:,.0f}".replace(",", ".") + f" {unit}"
        return (f"{modified_norm_name} cho {time_part}{industry_str} tại {location_str} là {value_str}. "
                f"Chỉ số này thuộc nhóm {norm_type_name} và được cập nhật {cadence_str}.")


def build_context_20(**kwargs):
    """
    Creates a natural language description for the local budget surplus norm.
    """
    # Baked-in variables
    norm_name = "Kết dư ngân sách địa phương (dự toán)"
    norm_type_name = "Cân đối Ngân sách Nhà nước"
    unit = "Tỷ VNĐ"

    # Retrieve variables from kwargs
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    report_quarter = kwargs.get("report_quarter")
    location_code = kwargs.get("location_code")
    industry_code = kwargs.get("industry_code")

    # Rule: Handle missing unit_code
    if unit_code is None or unit_code == "":
        return "Chỉ số này không thể sử dụng do thiếu mã đơn vị."

    # Format the value string
    if norm_value is None:
        value_string = "không xác định"
    else:
        value_string = f"{norm_value:,.0f} {unit}"

    # Determine cadence and time period string
    if not report_type or not report_year:
        raise ValueError("report_type and report_year are required.")

    cadence_map = {1: "hàng ngày", 2: "hàng tháng",
                   3: "hàng quý", 4: "hàng năm"}
    cadence_string = cadence_map.get(report_type)
    period_string = ""

    if report_type == 4:  # Yearly
        period_string = f"năm {report_year}"
    elif report_type == 2:  # Monthly
        period_string = f"tháng {report_quarter} năm {report_year}"
    elif report_type == 1:  # Daily
        # Assuming day is passed in report_quarter
        period_string = f"ngày {report_quarter} năm {report_year}"
    elif report_type == 3:  # Quarterly
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports.")

        if isinstance(report_quarter, str):
            try:
                report_quarter = int(report_quarter)
            except (ValueError, TypeError):
                raise ValueError(
                    f"Invalid report_quarter format: {report_quarter}")

        match report_quarter:
            case 6:
                period_string = f"6 tháng đầu năm {report_year}"
            case 9:
                period_string = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                period_string = f"quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")

    # Handle location
    location_map = {"VN": "Việt Nam"}
    location_string = location_map.get(location_code, location_code or "")

    # Assemble the description
    main_part = f"{norm_name}"
    if industry_code:
        main_part += f" trong ngành {industry_code}"
    if location_string:
        main_part += f" của {location_string}"

    description = f"{main_part} cho {period_string} là {value_string}, thuộc chỉ tiêu {norm_type_name}."
    cadence_sentence = f"Số liệu được cập nhật {cadence_string}."

    return f"{description} {cadence_sentence}"


def build_context_21(**kwargs):
    # Baked-in variables
    norm_name = "Chi trả nợ gốc (dự toán)"
    # norm_type_name is not used as norm_name is self-explanatory

    # Retrieve variables from kwargs
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    location_code = kwargs.get("location_code")
    industry_code = kwargs.get("industry_code")
    report_quarter = kwargs.get("report_quarter")

    # --- Pre-computation and validation ---

    # 1. Validate unit_code
    if unit_code is None or unit_code == "":
        return "Chỉ số này không thể sử dụng do thiếu mã đơn vị."

    # 2. Determine cadence and time period
    time_period = ""
    cadence = ""
    if report_type == 1:
        cadence = "hàng ngày"
        # Assuming day and month are passed for daily reports
        report_day = kwargs.get("report_day", "??")
        report_month = kwargs.get("report_month", "??")
        time_period = f"ngày {report_day}/{report_month}/{report_year}"
    elif report_type == 2:
        cadence = "hàng tháng"
        # Assuming month is passed for monthly reports
        report_month = kwargs.get("report_month", "??")
        time_period = f"tháng {report_month}/{report_year}"
    elif report_type == 3:
        cadence = "hàng quý"
        if isinstance(report_quarter, str):
            try:
                report_quarter = int(report_quarter)
            except (ValueError, TypeError):
                raise ValueError(f"Invalid report_quarter: {report_quarter}")

        match report_quarter:
            case 6:
                time_period = f"6 tháng đầu năm {report_year}"
            case 9:
                time_period = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_period = f"quý {report_quarter} năm {report_year}"
            case _:
                # Handle cases where report_quarter is None or invalid for a quarterly report
                time_period = f"quý không xác định năm {report_year}"
    elif report_type == 4:
        cadence = "hàng năm"
        time_period = f"năm {report_year}"

    # 3. Process norm_value
    if norm_value is None:
        value_string = "không xác định"
    else:
        # Convert to Tỷ VNĐ as per instruction
        value_in_ty_vnd = norm_value / 1_000_000_000
        value_string = f"{value_in_ty_vnd:,.0f} tỷ VNĐ"

    # 4. Process location_code
    location_map = {"VN": "Việt Nam"}
    location_name = location_map.get(location_code, location_code)

    # --- Sentence construction ---

    parts = [norm_name]
    if industry_code:
        parts.append(f"cho ngành {industry_code}")
    if location_name:
        parts.append(f"của {location_name}")

    parts.append(f"cho {time_period}")
    parts.append(f"là {value_string},")
    parts.append(f"cập nhật {cadence}.")

    # Join all parts with spaces and capitalize the first letter.
    description = " ".join(parts)
    return description[0].upper() + description[1:]


def build_context_22(**kwargs):
    """
    Creates a natural language description in Vietnamese for state budget borrowing.
    """
    # Baked-in variables as required
    norm_name = "Tổng mức vay của ngân sách nhà nước (dự toán)"
    norm_type_name = "Cân đối Ngân sách Nhà nước"

    # Retrieve variables from the kwargs dictionary
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    location_code = kwargs.get("location_code")
    industry_code = kwargs.get("industry_code")

    # Handle unusable metric if unit_code is missing
    if unit_code is None or unit_code == "":
        return "Chỉ số này không thể sử dụng được do thiếu mã đơn vị."

    # Determine cadence (update frequency) from report_type
    cadence_map = {1: "hàng ngày", 2: "hàng tháng",
                   3: "hàng quý", 4: "hàng năm"}
    cadence_vi = cadence_map.get(report_type, "định kỳ")

    # Construct the time period string based on report type
    time_str = ""
    if report_type == 4:  # Yearly
        time_str = f"cho năm {report_year}"
    elif report_type == 3:  # Quarterly with special cumulative cases
        report_quarter = kwargs.get("report_quarter")
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports")

        if isinstance(report_quarter, str):
            try:
                report_quarter = int(report_quarter)
            except (ValueError, TypeError):
                raise ValueError(
                    f"Invalid report_quarter format: {report_quarter}")

        match report_quarter:
            case 6:
                time_str = f"lũy kế 6 tháng đầu năm {report_year}"
            case 9:
                time_str = f"lũy kế 9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_str = f"cho quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    elif report_year:  # Fallback for other report types
        time_str = f"cho năm {report_year}"

    # Handle cases where the metric value is unknown (NULL)
    if norm_value is None:
        clean_norm_name = norm_name.replace("(dự toán)", "").strip().lower()
        return f"Giá trị dự toán {clean_norm_name} {time_str} không xác định. Dữ liệu được cập nhật {cadence_vi}."

    # Process the value: convert to "Tỷ VNĐ" and format for Vietnamese locale
    value_in_ty_vnd = norm_value / 1_000_000_000

    # Format with '.' for thousands and ',' for decimal, then clean up trailing zeros
    formatted_str = f"{value_in_ty_vnd:,.2f}".replace(
        ",", "X").replace(".", ",").replace("X", ".")
    if "," in formatted_str:
        formatted_str = formatted_str.rstrip('0').rstrip(',')

    value_str = f"{formatted_str} Tỷ VNĐ"

    # Incorporate location and industry information if present
    location_phrase = ""
    if location_code == "VN":
        location_phrase = " Việt Nam"
    elif location_code:
        location_phrase = f" tại {location_code}"

    industry_phrase = ""
    if industry_code:
        industry_phrase = f" cho ngành {industry_code}"

    # Assemble the final sentence
    clean_norm_name = norm_name.replace(
        "(dự toán)", "").replace(" của ", " ").strip().lower()

    final_sentence = f"Dự toán {clean_norm_name}{location_phrase}{industry_phrase} {time_str} là {value_str}, cập nhật {cadence_vi}."

    return final_sentence.replace("  ", " ").strip()


def build_context_23(**kwargs):
    """
    Generates a Vietnamese natural language description for the state budget balance metric.
    """
    # Baked-in variables
    norm_name = "Thu nội địa (dự toán)"
    norm_type_name = "Cân đối Ngân sách Nhà nước"

    # Retrieve variables from kwargs
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    location_code = kwargs.get("location_code")
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    report_quarter = kwargs.get("report_quarter")
    industry_code = kwargs.get("industry_code")

    # Handle cases where unit_code is missing
    if unit_code is None or unit_code == "":
        return "Chỉ số này không thể sử dụng được do thiếu mã đơn vị."

    # Determine cadence based on report_type
    cadence_map = {
        1: "hàng ngày",
        2: "hàng tháng",
        3: "hàng quý",
        4: "hàng năm"
    }
    cadence_text = cadence_map.get(report_type)

    # Handle cases where the metric value is unknown (NULL)
    if norm_value is None:
        cadence_update_info = f" Chỉ số này được cập nhật {cadence_text}." if cadence_text else ""
        return f"Giá trị của chỉ số {norm_name.lower()} không xác định.{cadence_update_info}"

    # Process location
    location_map = {"VN": "Việt Nam"}
    location_name = location_map.get(
        location_code, location_code or "khu vực không xác định")

    # Process period string based on report type and quarter
    period_str = ""
    if report_type == 4:  # Yearly
        period_str = f" cho năm {report_year}"
    elif report_type == 3:  # Quarterly
        if report_quarter is not None:
            if isinstance(report_quarter, str):
                try:
                    report_quarter = int(report_quarter)
                except (ValueError, TypeError):
                    raise ValueError(
                        f"Invalid report_quarter: {report_quarter}")

            match report_quarter:
                case 6:
                    period_str = f" lũy kế 6 tháng đầu năm {report_year}"
                case 9:
                    period_str = f" lũy kế 9 tháng đầu năm {report_year}"
                case 1 | 2 | 3 | 4:
                    period_str = f" cho quý {report_quarter} năm {report_year}"
                case _:
                    raise ValueError(
                        f"Invalid report_quarter: {report_quarter}")
        else:  # Default for quarterly if quarter is not specified
            period_str = f" cho năm {report_year}"

    # Process value: convert from VNĐ to Tỷ VNĐ and format
    try:
        numeric_value = float(norm_value)
        value_in_trillion = numeric_value / 1_000_000_000
        # Use a verb that fits the value (positive/zero vs negative)
        verb = "là" if value_in_trillion < 0 else "đạt"
        # Format number with '.' as thousand separator
        formatted_value = f"{value_in_trillion:,.0f}".replace(",", ".")
    except (ValueError, TypeError):
        return f"Giá trị '{norm_value}' của chỉ số không phải là một số hợp lệ."

    # Incorporate industry code if present
    industry_str = f" trong ngành {industry_code}" if industry_code else ""

    # Assemble the final description
    description = (
        f"{norm_name} trong {norm_type_name}{industry_str} của {location_name}"
        f"{period_str} {verb} {formatted_value} tỷ VNĐ. "
        f"Chỉ số này được cập nhật {cadence_text}."
    )

    return description


def build_context_24(**kwargs):
    """
    Creates a natural language description for the metric 'Thu từ dầu thô (dự toán)'.
    """
    # Baked-in variables as required
    norm_name = "Thu từ dầu thô (dự toán)"
    norm_type_name = "Cân đối Ngân sách Nhà nước"

    # Retrieve variables from kwargs
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    location_code = kwargs.get("location_code")
    industry_code = kwargs.get("industry_code")

    # Handle NULL value case
    if norm_value is None:
        return f"{norm_name} có giá trị không xác định."

    # Handle unusable metric due to missing unit_code
    if unit_code is None or unit_code == "":
        return "Chỉ số này không thể sử dụng do thiếu mã đơn vị."

    # Determine cadence
    cadence_map = {1: "hàng ngày", 2: "hàng tháng",
                   3: "hàng quý", 4: "hàng năm"}
    cadence_str = cadence_map.get(report_type)
    if not cadence_str:
        raise ValueError(f"Invalid report_type: {report_type}")

    # Process value and unit conversion
    processed_value = float(norm_value)
    final_unit = unit_code
    if "VNĐ" in unit_code and "Tỷ VNĐ" in unit_code:
        processed_value /= 1_000_000_000
        final_unit = "Tỷ VNĐ"

    # Determine time period
    time_period_str = ""
    if report_type == 4:  # Yearly
        time_period_str = f"năm {report_year}"
    elif report_type == 3:  # Quarterly
        report_quarter = kwargs.get("report_quarter")
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports.")
        try:
            if isinstance(report_quarter, str):
                report_quarter = int(report_quarter)
        except (ValueError, TypeError):
            raise ValueError(f"Invalid report_quarter: {report_quarter}")

        match report_quarter:
            case 6:
                time_period_str = f"6 tháng đầu năm {report_year}"
            case 9:
                time_period_str = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_period_str = f"quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    elif report_type == 2:  # Monthly
        report_month = kwargs.get("report_month")
        if report_month is None:
            raise ValueError("report_month is required for monthly reports.")
        time_period_str = f"tháng {report_month} năm {report_year}"
    elif report_type == 1:  # Daily
        base_period = kwargs.get("base_period")
        if base_period is None:
            raise ValueError("base_period is required for daily reports.")
        time_period_str = f"ngày {base_period}"

    # Process optional location and industry
    location_str = "tại Việt Nam" if location_code == "VN" else ""
    industry_str = f"cho ngành {industry_code}" if industry_code else ""

    # Assemble the first part of the description
    main_clause_parts = [norm_name,
                         time_period_str, location_str, industry_str]
    main_clause = " ".join(filter(None, main_clause_parts))

    # Create the value clause based on positive, negative, or zero value
    if processed_value == 0:
        value_clause = f"ở mức 0 {final_unit}"
    else:
        formatted_abs_value = f"{abs(processed_value):,.0f}".replace(",", ".")
        if processed_value < 0:
            value_clause = f"giảm {formatted_abs_value} {final_unit}"
        else:
            value_clause = f"là {formatted_abs_value} {final_unit}"

    # Combine all parts into the final description
    description = (
        f"{main_clause} {value_clause}. "
        f"Dữ liệu này thuộc chỉ tiêu {norm_type_name} và được cập nhật {cadence_str}."
    )

    return description.replace("  ", " ")


def build_context_25(**kwargs):
    """
    Generates a Vietnamese natural language description for the state budget balance norm.
    """
    # Hardcoded variables for this specific norm
    norm_name = "Thu cân đối từ hoạt động xuất khẩu, nhập khẩu (dự toán)"
    norm_type_name = "Cân đối Ngân sách Nhà nước"

    # Retrieve variables from kwargs
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    report_quarter = kwargs.get("report_quarter")
    location_code = kwargs.get("location_code")
    industry_code = kwargs.get("industry_code")

    # Handle cases with no unit_code
    if unit_code is None or unit_code == "":
        return "Chỉ số này không thể sử dụng do thiếu mã đơn vị."

    # Process norm_value
    if norm_value is None:
        value_str = "có giá trị chưa được xác định"
    else:
        # Convert value to Tỷ VNĐ as per instruction
        value_in_ty_vnd = norm_value / 1_000_000_000
        # Format number with dot as thousand separator
        formatted_value = f"{value_in_ty_vnd:,.0f}".replace(",", ".")
        value_str = f"là {formatted_value} tỷ VNĐ"

    # Determine cadence and time period
    cadence_str = ""
    period_str = ""
    if report_type == 1:
        cadence_str = "hàng ngày"
        base_period = kwargs.get("base_period")
        period_str = f"ngày {base_period}" if base_period else f"năm {report_year}"
    elif report_type == 2:
        cadence_str = "hàng tháng"
        report_month = kwargs.get("report_month")
        period_str = f"tháng {report_month} năm {report_year}"
    elif report_type == 3:
        cadence_str = "hàng quý"
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports.")
        if isinstance(report_quarter, str):
            report_quarter = int(report_quarter)

        match report_quarter:
            case 6:
                period_str = f"6 tháng đầu năm {report_year}"
            case 9:
                period_str = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                period_str = f"quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    elif report_type == 4:
        cadence_str = "hàng năm"
        period_str = f"cho năm {report_year}"

    # Build the description parts
    desc_parts = [norm_name]

    if industry_code:
        desc_parts.append(f"cho ngành {industry_code}")

    if location_code == "VN":
        desc_parts.append("của Việt Nam")
    elif location_code:
        desc_parts.append(f"của {location_code}")

    desc_parts.append(period_str)
    desc_parts.append(value_str)

    # Assemble the final sentence
    main_clause = " ".join(desc_parts)

    return (
        f"{main_clause}, theo {norm_type_name}. "
        f"Dữ liệu được cập nhật {cadence_str}."
    )


def build_context_26(**kwargs):
    """
    Creates a natural language description in Vietnamese for the 'Thu viện trợ (dự toán)' norm.
    """
    # Baked-in variables as required
    norm_name = "Thu viện trợ (dự toán)"

    # Retrieve variables from kwargs
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    report_quarter = kwargs.get("report_quarter")
    industry_code = kwargs.get("industry_code")

    # Check for unit_code presence
    if unit_code is None or unit_code == "":
        return "Chỉ số này không thể sử dụng do thiếu mã đơn vị."

    # Process value and unit conversion
    if norm_value is None:
        value_str = "có giá trị không xác định"
    else:
        # Convert from VNĐ to Tỷ VNĐ
        value_in_ty_vnd = float(norm_value) / 1_000_000_000
        # Format number with dot as thousands separator for Vietnamese locale
        formatted_value = f"{value_in_ty_vnd:,.0f}".replace(",", ".")
        value_str = f"là {formatted_value} tỷ VNĐ"

    # Determine cadence and time period string
    period_str = ""
    cadence_str = ""

    if isinstance(report_type, str):
        try:
            report_type = int(report_type)
        except (ValueError, TypeError):
            raise ValueError(f"Invalid report_type: {report_type}")

    match report_type:
        case 1:
            # Assuming 'report_date' would be provided for a daily report
            period_str = f"cho ngày {kwargs.get('report_date', report_year)}"
            cadence_str = "hàng ngày"
        case 2:
            # Assuming 'report_month' would be provided for a monthly report
            period_str = f"cho tháng {kwargs.get('report_month', '')}/{report_year}"
            cadence_str = "hàng tháng"
        case 3:
            cadence_str = "hàng quý"
            if report_quarter is None:
                raise ValueError(
                    "report_quarter is required for quarterly reports")
            if isinstance(report_quarter, str):
                try:
                    report_quarter = int(report_quarter)
                except (ValueError, TypeError):
                    raise ValueError(
                        f"Invalid report_quarter: {report_quarter}")

            match report_quarter:
                case 6:
                    period_str = f"cho 6 tháng đầu năm {report_year}"
                case 9:
                    period_str = f"cho 9 tháng đầu năm {report_year}"
                case 1 | 2 | 3 | 4:
                    period_str = f"cho quý {report_quarter} năm {report_year}"
                case _:
                    raise ValueError(
                        f"Invalid report_quarter: {report_quarter}")
        case 4:
            period_str = f"cho năm {report_year}"
            cadence_str = "hàng năm"
        case _:
            raise ValueError(f"Invalid report_type: {report_type}")

    # Incorporate industry code if available
    industry_str = f" trong ngành {industry_code}" if industry_code else ""

    # Assemble the final description
    description = f"{norm_name}{industry_str} {period_str} {value_str}. Dữ liệu được cập nhật {cadence_str}."

    return description.replace("  ", " ").strip()


def build_context_27(**kwargs):
    # Hardcoded variables as per instructions
    norm_name = "Thu chuyển nguồn từ năm trước chuyển sang (dự toán)"
    norm_type_name = "Cân đối Ngân sách Nhà nước"

    # Retrieve variables from kwargs
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    report_quarter = kwargs.get("report_quarter")
    industry_code = kwargs.get("industry_code")
    location_code = kwargs.get("location_code")

    # Handle missing unit_code
    if unit_code is None or unit_code == "":
        return "Chỉ số này không thể sử dụng do thiếu mã đơn vị."

    # Handle NULL norm_value
    if norm_value is None:
        return f"Giá trị của chỉ số '{norm_name}' không xác định."

    # Format value and unit
    # The instruction "convert to Tỷ VNĐ" implies the final unit is "Tỷ VNĐ".
    # The function assumes the provided norm_value is already scaled correctly.
    value_str = f"{norm_value:,.0f} Tỷ VNĐ"

    # Determine cadence and period string based on report_type
    if isinstance(report_type, str):
        report_type = int(report_type)

    cadence_desc = ""
    period_str = ""

    if report_type == 1:
        cadence_desc = "hàng ngày"
        # Assuming date can be derived if needed, placeholder for now
        period_str = f"hàng ngày trong năm {report_year}"
    elif report_type == 2:
        cadence_desc = "hàng tháng"
        report_month = kwargs.get("report_month")
        period_str = f"tháng {report_month} năm {report_year}"
    elif report_type == 3:
        cadence_desc = "hàng quý"
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports.")

        if isinstance(report_quarter, str):
            report_quarter = int(report_quarter)

        match report_quarter:
            case 6:
                period_str = f"6 tháng đầu năm {report_year}"
            case 9:
                period_str = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                period_str = f"quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    elif report_type == 4:
        cadence_desc = "hàng năm"
        period_str = f"năm {report_year}"
    else:
        raise ValueError(f"Invalid report_type: {report_type}")

    # Handle location and industry
    location_str = "tại Việt Nam" if location_code == "VN" else ""
    industry_str = f"trong ngành {industry_code}" if industry_code else ""

    # Assemble the final sentence
    components = ["Ước tính", norm_name.lower(), "cho", period_str,
                  industry_str, location_str, "là", value_str + "."]

    # Special sentence structure for yearly reports for better flow
    if report_type == 4:
        components = [f"Năm {report_year},", "ước tính", norm_name.lower(
        ), industry_str, location_str, "là", value_str + "."]

    sentence = " ".join(filter(None, components))

    return f"{sentence} Số liệu được cập nhật {cadence_desc}."


def build_context_28(**kwargs):
    """
    Generates a natural language description for the metric 'Thu từ quỹ dự trữ tài chính (dự toán)'.

    Args:
        **kwargs: A dictionary of keyword arguments containing metric data.
            - norm_value (float/int, optional): The value of the metric.
            - report_type (int): The type of report (1: daily, 2: monthly, 3: quarterly, 4: yearly).
            - report_year (int): The report year.
            - report_quarter (int, optional): The report quarter (required if report_type is 3).
            - location_code (str, optional): The location code (e.g., 'VN').
            - industry_code (str, optional): The industry code.
            - unit_code (str): The unit code for the metric.

    Returns:
        str: A natural language description of the metric.
    """
    norm_name = "Thu từ quỹ dự trữ tài chính (dự toán)"
    # Not used per instruction for succinctness
    norm_type_name = "Cân đối Ngân sách Nhà nước"

    # Retrieve values from kwargs
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    location_code = kwargs.get("location_code")
    industry_code = kwargs.get("industry_code")

    # Rule: Handle unusable metric if unit_code is missing
    if unit_code is None or unit_code == "":
        return "Số liệu này không thể sử dụng do thiếu mã đơn vị."

    # Rule: Handle NULL value
    if norm_value is None:
        value_str = "không xác định"
    else:
        # Rule: Convert from VNĐ to Tỷ VNĐ
        value_in_ty_vnd = norm_value / 1_000_000_000
        # Format to remove trailing .0
        formatted_value = f"{value_in_ty_vnd:,.2f}".rstrip('0').rstrip('.')
        value_str = f"{formatted_value} Tỷ VNĐ"

    # Rule: Map location_code to a natural name
    location_map = {"VN": "Việt Nam"}
    location_name = location_map.get(location_code)
    location_str = f" của {location_name}" if location_name else ""

    # Rule: Incorporate industry_code if present
    industry_str = f" cho ngành {industry_code}" if industry_code else ""

    period_str = ""
    cadence_str = ""

    # Rule: Generate cadence and period based on report_type
    if report_type == 1:
        cadence_str = "hàng ngày"
        period_str = f"năm {report_year}"  # Assuming year context for daily
    elif report_type == 2:
        cadence_str = "hàng tháng"
        # report_month would be needed for a full description, e.g., kwargs.get("report_month")
        period_str = f"năm {report_year}"  # Defaulting to year
    elif report_type == 3:
        cadence_str = "hàng quý"
        report_quarter = kwargs.get("report_quarter")
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports")

        # Rule: Handle cumulative quarters
        if isinstance(report_quarter, str):
            report_quarter = int(report_quarter)

        match report_quarter:
            case 6:
                period_str = f"6 tháng đầu năm {report_year}"
            case 9:
                period_str = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                period_str = f"quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    elif report_type == 4:
        cadence_str = "hàng năm"
        period_str = f"năm {report_year}"

    # Assemble the final description
    description = f"{norm_name}{location_str}{industry_str} cho {period_str} là {value_str}. Chỉ số này được cập nhật {cadence_str}."

    return description


def build_context_29(**kwargs):
    """
    Generates a Vietnamese natural language description for the state budget balance metric.
    """
    # Baked-in variables as required
    norm_name = "Thu kết dư năm trước (dự toán)"
    norm_type_name = "Cân đối Ngân sách Nhà nước"

    # Retrieve variables from the kwargs dictionary
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    report_quarter = kwargs.get("report_quarter")
    location_code = kwargs.get("location_code")
    industry_name = kwargs.get("industry_name")

    # Validate unit_code: if empty or None, the metric is unusable
    if unit_code is None or unit_code == "":
        return f'{norm_name}: Chỉ số này không thể sử dụng do thiếu mã đơn vị.'

    # Process the metric value
    if norm_value is None:
        value_str = "không xác định"
    else:
        # Per instruction: convert value from VNĐ to Tỷ VNĐ
        converted_value = norm_value / 1_000_000_000
        # Format to int if it's a whole number, else keep as float
        if converted_value == int(converted_value):
            value_str = f"{int(converted_value)} Tỷ VNĐ"
        else:
            value_str = f"{converted_value:,.2f}".replace(
                ",", "X").replace(".", ",").replace("X", ".") + " Tỷ VNĐ"

    # Determine the reporting cadence and time period string
    time_period = ""
    cadence = ""
    if report_type == 1:
        cadence = "hàng ngày"
        time_period = f"năm {report_year}"
    elif report_type == 2:
        cadence = "hàng tháng"
        time_period = f"năm {report_year}"
    elif report_type == 3:
        cadence = "hàng quý"
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports.")
        if isinstance(report_quarter, str):
            report_quarter = int(report_quarter)

        match report_quarter:
            case 6:
                time_period = f"6 tháng đầu năm {report_year}"
            case 9:
                time_period = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_period = f"Quý {report_quarter}, {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    elif report_type == 4:
        cadence = "hàng năm"
        time_period = f"năm {report_year}"

    # Process optional location and industry information
    location_str = "của Việt Nam" if location_code == "VN" else ""
    industry_str = f"cho ngành {industry_name}" if industry_name else ""

    # Assemble the final description
    parts = [
        "Theo chỉ tiêu",
        f'"{norm_type_name}",',
        f'"{norm_name}"',
        location_str,
        industry_str,
        "trong",
        time_period,
        "là",
        value_str + "."
    ]

    # Filter out empty strings from optional parts and join them
    main_sentence = " ".join(part for part in parts if part)
    cadence_sentence = f"Dữ liệu được cập nhật {cadence}."

    return f"{main_sentence} {cadence_sentence}".strip()


def build_context_3(**kwargs):
    """
    Creates a natural language description for a specific financial norm
    based on provided data points.
    """
    # Baked-in variables as per requirements
    norm_name = "Thu từ cấp dưới nộp trả Ngân sách Trung Ương (dự toán)"
    norm_type_name = "Cân đối Ngân sách Nhà nước"

    # Retrieve variables from the kwargs dictionary
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    report_quarter = kwargs.get("report_quarter")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    location_code = kwargs.get("location_code")
    industry_code = kwargs.get("industry_code")

    # Explicitly test for empty or None unit_code
    if unit_code is None or unit_code == "":
        return "Chỉ số này không thể sử dụng do thiếu mã đơn vị."

    # Determine cadence based on report_type
    cadence_map = {
        1: "hàng ngày",
        2: "hàng tháng",
        3: "hàng quý",
        4: "hàng năm"
    }
    if report_type not in cadence_map:
        raise ValueError(f"Invalid report_type: {report_type}")
    cadence_vn = cadence_map[report_type]

    # Process norm_name to handle prefixes like "(dự toán)"
    name_part = norm_name
    prefix = ""
    if "(dự toán)" in name_part:
        name_part = name_part.replace(" (dự toán)", "").strip()
        prefix = "Dự toán "

    # Build the time period string based on report type
    period_str = ""
    if report_type == 4:  # Yearly
        period_str = f"cho năm {report_year}"
    elif report_type == 3:  # Quarterly
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports")
        if isinstance(report_quarter, str):
            report_quarter = int(report_quarter)

        match report_quarter:
            case 6:
                period_str = f"lũy kế 6 tháng đầu năm {report_year}"
            case 9:
                period_str = f"lũy kế 9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                period_str = f"cho quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")

    # Build location and industry strings
    location_str = f" tại {location_code}" if location_code else ""
    if location_code == "VN":
        location_str = " tại Việt Nam"

    industry_str = f" trong ngành {industry_code}" if industry_code else ""

    # Handle the case where the metric value is unknown (NULL)
    if norm_value is None:
        return f"Giá trị cho chỉ số '{name_part}' {period_str.strip()}{location_str}{industry_str} chưa được xác định. Dữ liệu được cập nhật {cadence_vn}."

    # Process the value and unit based on special instructions
    value_unit_str = ""
    if "convert to Tỷ VNĐ" in unit_code:
        converted_value = norm_value / 1_000_000_000
        # Format for Vietnamese locale, no decimal for integers
        if converted_value == int(converted_value):
            formatted_value = f"{int(converted_value):,}".replace(",", ".")
        else:
            formatted_value = f"{converted_value:,.2f}".replace(
                ",", "X").replace(".", ",").replace("X", ".")
            if formatted_value.endswith(",00"):
                formatted_value = formatted_value[:-3]
        value_unit_str = f"{formatted_value} Tỷ VNĐ"
    else:
        # Fallback for other units
        value_unit_str = f"{norm_value} {unit_code}"

    # Assemble the final, succinct description
    description_parts = [
        prefix + name_part,
        period_str,
        location_str,
        industry_str,
        f"là {value_unit_str}.",
        f"Dữ liệu được cập nhật {cadence_vn}."
    ]

    return " ".join(part for part in description_parts if part).replace(" .", ".").strip()


def build_context_30(**kwargs):
    # Retrieve variables from kwargs
    norm_value = kwargs.get("norm_value")
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    report_quarter = kwargs.get("report_quarter")
    unit_code = kwargs.get("unit_code")
    location_code = kwargs.get("location_code")

    # Baked-in norm names
    norm_name = "Cung cấp nước, hoạt động quản lý và xử lý rác thải, nước thải"
    norm_type_name = "Chỉ số giá sản xuất"

    # Unit code check: must exist for this metric
    if unit_code is None or unit_code == "":
        return "Số liệu này không thể sử dụng do thiếu mã đơn vị."

    # Build the main metric name phrase
    metric_phrase = f"chỉ số giá sản xuất của ngành {norm_name.lower().replace(' (so với kỳ trước)', '')}"

    # Determine cadence
    cadence_map = {1: "hàng ngày", 2: "hàng tháng",
                   3: "hàng quý", 4: "hàng năm"}
    cadence = cadence_map.get(report_type, "")
    cadence_sentence = f"Dữ liệu được cập nhật {cadence}."

    # Determine the time period string based on report_quarter
    period_str = ""
    if isinstance(report_quarter, str):
        try:
            report_quarter = int(report_quarter)
        except (ValueError, TypeError):
            raise ValueError(
                f"Invalid report_quarter format: {report_quarter}")

    match report_quarter:
        case 6:
            period_str = f"6 tháng đầu năm {report_year}"
        case 9:
            period_str = f"9 tháng đầu năm {report_year}"
        case 1 | 2 | 3 | 4:
            period_str = f"Quý {report_quarter} năm {report_year}"
        case _:
            # Handles cases where report_quarter is None or invalid
            if report_year:
                period_str = f"Năm {report_year}"
            else:  # Fallback if no time info
                return f"Giá trị của {metric_phrase} không xác định do thiếu thông tin về thời gian."

    # Location phrase
    location_phrase = " tại Việt Nam" if location_code == "VN" else ""

    # Handle norm_value
    if norm_value is None:
        change_phrase = "có giá trị không xác định"
    else:
        # Convert to percentage as per instruction
        value_pct = norm_value * 100
        if norm_value > 0:
            change_phrase = f"đã tăng {value_pct:.2f}% so với kỳ trước"
        elif norm_value < 0:
            change_phrase = f"đã giảm {abs(value_pct):.2f}% so với kỳ trước"
        else:
            change_phrase = "không thay đổi so với kỳ trước"

    # Assemble the final description
    description = f"{period_str}, {metric_phrase}{location_phrase} {change_phrase}. {cadence_sentence}"

    return description.capitalize().replace("Năm,", "Năm")


def build_context_31(**kwargs):
    """
    Generates a Vietnamese natural language description for the Producer Price Index for Services.
    """
    # Baked-in variables
    norm_name = "Dịch vụ (so với kỳ trước)"
    norm_type_name = "Chỉ số giá sản xuất"

    # Retrieve variables from kwargs
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    report_quarter = kwargs.get("report_quarter")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    location_code = kwargs.get("location_code")
    industry_code = kwargs.get("industry_code")

    # Handle unusable metric due to missing unit_code
    if unit_code is None or unit_code == "":
        return "Chỉ số này không thể sử dụng được do thiếu mã đơn vị."

    # Determine cadence
    cadence_map = {1: "hàng ngày", 2: "hàng tháng",
                   3: "hàng quý", 4: "hàng năm"}
    cadence_str = cadence_map.get(report_type)
    if not cadence_str:
        raise ValueError(f"Invalid report_type: {report_type}")

    # Determine reporting period
    if report_type == 3:  # Quarterly logic
        if report_quarter is None:
            raise ValueError("report_quarter is required for report_type 3")
        if isinstance(report_quarter, str):
            report_quarter = int(report_quarter)

        match report_quarter:
            case 6:
                period_str = f"6 tháng đầu năm {report_year}"
                comparison_str = "so với kỳ trước"
            case 9:
                period_str = f"9 tháng đầu năm {report_year}"
                comparison_str = "so với kỳ trước"
            case 1 | 2 | 3 | 4:
                period_str = f"Quý {report_quarter} năm {report_year}"
                comparison_str = "so với quý trước"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    else:
        # Fallback for non-quarterly types, though not the focus of this function
        period_str = f"năm {report_year}"
        comparison_str = "so với kỳ trước"

    # Handle NULL/unknown norm_value
    if norm_value is None:
        return f"Giá trị của {norm_type_name.lower()} dịch vụ cho {period_str} chưa được xác định."

    # Process location and industry
    location_map = {"VN": "của Việt Nam"}
    location_str = f" {location_map.get(location_code, f'của {location_code}')}" if location_code else ""
    industry_str = f" cho ngành {industry_code}" if industry_code else ""
    subject = norm_name.split('(')[0].strip().lower()

    # Process the value and trend
    value = float(norm_value)
    percentage_value = value * 100

    if percentage_value > 0:
        trend_str = "tăng"
        value_str = f"{percentage_value:.2f}%"
        main_sentence = (
            f"{norm_type_name} {subject}{industry_str}{location_str} trong {period_str} "
            f"đã {trend_str} {value_str} {comparison_str}."
        )
    elif percentage_value < 0:
        trend_str = "giảm"
        value_str = f"{abs(percentage_value):.2f}%"
        main_sentence = (
            f"{norm_type_name} {subject}{industry_str}{location_str} trong {period_str} "
            f"đã {trend_str} {value_str} {comparison_str}."
        )
    else:  # Zero change
        main_sentence = (
            f"{norm_type_name} {subject}{industry_str}{location_str} trong {period_str} "
            f"không thay đổi {comparison_str}."
        )

    cadence_sentence = f"Các chỉ số này được cập nhật {cadence_str}."

    return f"{main_sentence} {cadence_sentence}"


def build_context_32(**kwargs):
    """
    Creates a natural language description for the Producer Price Index 
    for Transportation and Storage, based on provided metrics.
    """
    # Baked-in norm names as per instructions
    norm_name = "Vận tải kho bãi (so với kỳ trước)"
    norm_type_name = "Chỉ số giá sản xuất"

    # Retrieve keyword arguments
    report_type = kwargs.get("report_type")
    report_quarter = kwargs.get("report_quarter")
    report_year = kwargs.get("report_year")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    industry_codes = kwargs.get("industry_codes")
    location_code = kwargs.get("location_code")

    # Per instructions, this norm requires a unit conversion, not a disclaimer.
    # The check for an empty unit_code and no other instructions is therefore not applicable here.
    # if unit_code is None or unit_code == "":
    #     return "This metric is unusable due to a lack of unit_code."

    # Process cadence from report_type
    cadence_map = {1: "hàng ngày", 2: "hàng tháng",
                   3: "hàng quý", 4: "hàng năm"}
    cadence = cadence_map.get(report_type)

    # Process time period, focusing on quarterly variations
    time_period = ""
    if report_type == 3 and report_quarter is not None:
        if isinstance(report_quarter, str):
            try:
                report_quarter = int(report_quarter)
            except (ValueError, TypeError):
                raise ValueError(
                    f"Invalid report_quarter format: {report_quarter}")

        match report_quarter:
            case 6:
                time_period = f"6 tháng đầu năm {report_year}"
            case 9:
                time_period = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_period = f"Quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    elif report_year:
        time_period = f"năm {report_year}"

    # Process industry code
    industry_str = ""
    if industry_codes and "industrial_goods_services" in industry_codes:
        industry_str = "cho hàng hóa và dịch vụ công nghiệp"

    # Process location
    location_str = "tại Việt Nam" if location_code == "VN" else ""

    # Process the metric's value
    if norm_value is None:
        value_str = "có giá trị không xác định"
    else:
        # Instructions require conversion to percentage
        value_pct = float(norm_value) * 100
        if value_pct > 1e-9:  # Epsilon for float comparison
            change_text = "tăng"
        elif value_pct < -1e-9:
            change_text = "giảm"
        else:
            change_text = "không thay đổi"
        value_str = f"đã {change_text} {abs(value_pct):.2f}% so với kỳ trước"

    # Assemble the final description
    main_norm_name = norm_name.split(' (')[0].lower()

    parts = [
        f"{norm_type_name} ngành {main_norm_name}",
        industry_str,
        location_str,
        f"trong {time_period}" if time_period else "",
        f"{value_str}."
    ]

    description = " ".join(filter(None, parts))

    if cadence:
        description += f" Số liệu được cập nhật {cadence}."

    return description


def build_context_33(**kwargs):
    """
    Creates a natural language description for the Producer Price Index for Accommodation and Food Service Activities.
    """
    # Get values from kwargs
    report_type = kwargs.get("report_type")
    report_quarter = kwargs.get("report_quarter")
    report_year = kwargs.get("report_year")
    norm_value = kwargs.get("norm_value")
    industry_code = kwargs.get("industry_code")
    location_code = kwargs.get("location_code")
    unit_code = kwargs.get("unit_code")

    # Baked-in variables
    norm_name = "Dịch vụ lưu trú và ăn uống (so với kỳ trước)"
    norm_type_name = "Chỉ số giá sản xuất"
    full_metric_name = f"{norm_type_name} {norm_name}"

    # There are specific instructions to convert to percentage, so the unit_code check is not applicable.
    # if unit_code is None or unit_code == "":
    #     return "Chỉ số này không thể sử dụng do thiếu mã đơn vị (unit_code)."

    # Determine cadence
    cadence_map = {1: "hàng ngày", 2: "hàng tháng",
                   3: "hàng quý", 4: "hàng năm"}
    cadence = cadence_map.get(report_type)
    if not cadence:
        raise ValueError(f"Invalid report_type: {report_type}")
    cadence_text = f"Số liệu được cập nhật {cadence}."

    # Determine time period based on report_quarter
    time_phrase = ""
    if report_type == 3:  # Logic is for quarterly reports
        if isinstance(report_quarter, str):
            try:
                report_quarter = int(report_quarter)
            except (ValueError, TypeError):
                raise ValueError(f"Invalid report_quarter: {report_quarter}")

        match report_quarter:
            case 6:
                time_phrase = f"6 tháng đầu năm {report_year}"
            case 9:
                time_phrase = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_phrase = f"Quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    else:
        # Fallback for non-quarterly types if needed, though not required by prompt
        time_phrase = f"năm {report_year}"

    # Build location and industry phrases
    location_phrase = " tại Việt Nam" if location_code == "VN" else ""
    industry_phrase = f" trong ngành {industry_code}" if industry_code else ""

    # Handle NULL norm_value
    if norm_value is None:
        return f"Trong {time_phrase}, giá trị của {full_metric_name}{industry_phrase}{location_phrase} chưa được xác định. {cadence_text}"

    # Process norm_value (convert to percentage)
    value = norm_value * 100

    # Handle zero case
    if value == 0:
        return f"Trong {time_phrase}, {full_metric_name}{industry_phrase}{location_phrase} không thay đổi. {cadence_text}"

    # Handle positive/negative cases
    change = "tăng" if value > 0 else "giảm"
    # Format to use comma as decimal separator for Vietnamese
    formatted_value = f"{abs(value):.2f}%".replace('.', ',')

    description = f"Trong {time_phrase}, {full_metric_name}{industry_phrase}{location_phrase} đã {change} {formatted_value}. {cadence_text}"

    return description


def build_context_34(**kwargs):
    """
    Generates a natural language description for production price index changes.
    """
    # Baked-in variables as per instructions
    norm_name = "Thông tin và truyền thông (so với kỳ trước)"
    norm_type_name = "Chỉ số giá sản xuất"

    # Retrieve values from kwargs
    norm_value = kwargs.get("norm_value")
    report_type = kwargs.get("report_type")
    report_quarter = kwargs.get("report_quarter")
    report_year = kwargs.get("report_year")
    industry_codes = kwargs.get("industry_codes")

    # Determine cadence based on report_type
    cadence_map = {
        1: "hàng ngày",
        2: "hàng tháng",
        3: "hàng quý",
        4: "hàng năm",
    }
    cadence_vn = cadence_map.get(report_type, "")

    # Determine the time period, handling special quarterly cases
    period_str = ""
    if report_type == 3:  # Logic for quarterly reports
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports.")
        if isinstance(report_quarter, str):
            try:
                report_quarter = int(report_quarter)
            except (ValueError, TypeError):
                raise ValueError(
                    f"Invalid report_quarter format: {report_quarter}")

        match report_quarter:
            case 6:
                period_str = f"6 tháng đầu năm {report_year}"
            case 9:
                period_str = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                period_str = f"Quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    elif report_year:  # Fallback for non-quarterly reports with a year
        period_str = f"năm {report_year}"

    # Incorporate industry information if present
    industry_str = ""
    if industry_codes and 'media' in industry_codes:
        industry_str = "ngành truyền thông"

    # Construct the base description part
    base_desc = norm_type_name
    if industry_str:
        base_desc += f" {industry_str}"

    # Handle NULL value case
    if norm_value is None:
        return f"Giá trị của {base_desc}: {norm_name} cho {period_str} không xác định. Chỉ số này được cập nhật {cadence_vn}."

    # Process value and trend (convert to percentage as per instruction)
    value_in_percent = norm_value * 100
    if norm_value > 0:
        trend_vn = "tăng"
        value_str = f"{abs(value_in_percent):.1f}%"
    elif norm_value < 0:
        trend_vn = "giảm"
        value_str = f"{abs(value_in_percent):.1f}%"
    else:  # norm_value is 0
        trend_vn = "không đổi"
        value_str = ""

    # Assemble the final description for non-NULL values
    description = f"{base_desc}: {norm_name}"

    if value_str:
        description += f" {trend_vn} {value_str}"
    else:
        description += f" {trend_vn}"

    description += f" trong {period_str}. Chỉ số này được cập nhật {cadence_vn}."

    return description


def build_context_35(**kwargs):
    # --- Baked-in variables ---
    norm_name = "Giáo dục và đào tạo (so với kỳ trước)"
    norm_type_name = "Chỉ số giá sản xuất"

    # --- Helper to create a more natural combined name ---
    base_norm_name = norm_name.split(' (')[0].lower()
    full_norm_name = f"{norm_type_name} dịch vụ {base_norm_name}"

    # --- Unit code check ---
    unit_code = kwargs.get("unit_code")
    if unit_code is None or unit_code == "":
        return f"{full_norm_name}. Chỉ số này không thể sử dụng được do thiếu mã đơn vị."

    # --- Variable extraction from kwargs ---
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    report_quarter = kwargs.get("report_quarter")
    norm_value = kwargs.get("norm_value")
    location_code = kwargs.get("location_code")
    industry_code = kwargs.get("industry_code")

    # --- Cadence mapping ---
    cadence_map = {1: "hàng ngày", 2: "hàng tháng",
                   3: "hàng quý", 4: "hàng năm"}
    cadence = cadence_map.get(report_type, "định kỳ")

    # --- Location and Industry processing ---
    location_str = " của Việt Nam" if location_code == "VN" else ""
    industry_str = f" cho ngành {industry_code}" if industry_code else ""

    # --- Period and Comparison Period processing (dynamic for quarterly) ---
    period_str = ""
    comparison_period = ""
    if cadence == "hàng quý":
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports")
        if isinstance(report_quarter, str):
            report_quarter = int(report_quarter)

        match report_quarter:
            case 6:
                period_str = f"6 tháng đầu năm {report_year}"
                comparison_period = "so với cùng kỳ năm trước"
            case 9:
                period_str = f"9 tháng đầu năm {report_year}"
                comparison_period = "so với cùng kỳ năm trước"
            case 1 | 2 | 3 | 4:
                period_str = f"Quý {report_quarter} năm {report_year}"
                comparison_period = "so với quý trước"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    else:
        # Fallback for other cadences (not required by prompt, but for robustness)
        period_str = f"năm {report_year}"
        comparison_period = "so với kỳ trước"

    # --- Handle NULL value ---
    if norm_value is None:
        return (f"Trong {period_str}, {full_norm_name}{location_str}{industry_str} "
                f"có giá trị không xác định. Dữ liệu được cập nhật {cadence}.")

    # --- Value processing (convert to percentage) ---
    value_pct = norm_value * 100
    if value_pct > 0:
        change_str = f"tăng {value_pct:g}%"
    elif value_pct < 0:
        change_str = f"giảm {abs(value_pct):g}%"
    else:
        change_str = "không thay đổi"

    # --- Final sentence construction ---
    return (f"Trong {period_str}, {full_norm_name}{location_str}{industry_str} "
            f"{change_str} {comparison_period}. Dữ liệu được cập nhật {cadence}.")


def build_context_36(**kwargs):
    """
    Creates a natural language description for the Producer Price Index for the
    Health Care and Social Assistance sector.
    """
    # Baked-in variables
    norm_name = "Y tế và hoạt động trợ giúp xã hội (so với kỳ trước)"
    norm_type_name = "Chỉ số giá sản xuất"

    # Retrieve variables from kwargs
    norm_value = kwargs.get("norm_value")
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    report_quarter = kwargs.get("report_quarter")
    unit_code = kwargs.get("unit_code")
    location_code = kwargs.get("location_code")

    # Handle unusable metric due to missing unit_code
    if unit_code is None or unit_code == "":
        return "Chỉ số này không thể sử dụng được do thiếu mã đơn vị."

    # Determine cadence and period string
    cadence_map = {
        1: "hàng ngày",
        2: "hàng tháng",
        3: "hàng quý",
        4: "hàng năm"
    }
    cadence_str = cadence_map.get(report_type)
    if not cadence_str:
        raise ValueError(f"Invalid report_type: {report_type}")

    period_str = ""
    if report_type == 3:  # Quarterly
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports.")

        # Ensure report_quarter is an integer for the match statement
        if isinstance(report_quarter, str):
            try:
                report_quarter = int(report_quarter)
            except (ValueError, TypeError):
                raise ValueError(
                    f"Invalid report_quarter format: {report_quarter}")

        match report_quarter:
            case 6:
                period_str = f"6 tháng đầu năm {report_year}"
            case 9:
                period_str = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                period_str = f"Quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    # Placeholder for other report types if needed in the future
    elif report_year:
        period_str = f"năm {report_year}"

    # Process the metric value
    value_phrase = ""
    if norm_value is None:
        value_phrase = "có giá trị không xác định"
    else:
        # Per instructions, convert to percentage
        value_pct = norm_value * 100
        formatted_value = f"{abs(value_pct):.2f}%"

        if norm_value > 0:
            trend = "tăng"
        elif norm_value < 0:
            trend = "giảm"
        else:
            trend = "không thay đổi"

        value_phrase = f"{trend} {formatted_value}"

    # Handle location
    location_map = {"VN": "của Việt Nam"}
    location_str = location_map.get(location_code, "")
    if location_str:
        location_str = " " + location_str

    # Combine norm name parts for a more natural flow
    combined_name = f"{norm_type_name.lower()} ngành y tế và hoạt động trợ giúp xã hội"

    # Assemble the final description
    if norm_value is None:
        description = (
            f"Trong {period_str}, {combined_name}{location_str} {value_phrase}. "
            f"Dữ liệu cập nhật {cadence_str}."
        )
    else:
        description = (
            f"Trong {period_str}, {combined_name}{location_str} {value_phrase} "
            f"so với kỳ trước. Dữ liệu cập nhật {cadence_str}."
        )

    return description[0].upper() + description[1:]


def build_context_37(**kwargs):
    """
    Creates a natural language description for production price index changes
    for the Arts, entertainment and recreation sector.
    """
    # Baked-in variables
    norm_name = "Nghệ thuật, vui chơi và giải trí (so với kỳ trước)"
    norm_type_name = "Chỉ số giá sản xuất"

    # Retrieve variables from kwargs
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    report_quarter = kwargs.get("report_quarter")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    industry_code = kwargs.get("industry_code")
    location_code = kwargs.get("location_code")

    # The prompt requires an explicit check, but also provides override instructions.
    # In a real-world scenario, if unit conversion instructions exist, they take precedence.
    # If unit_code is empty and there are no conversion instructions, the metric is unusable.
    # For this specific function, conversion instructions ARE provided, so we proceed.
    if unit_code is None or unit_code == "":
        # Instructions are to convert to percentage, so we don't add the "unusable" disclaimer.
        pass

    # Determine cadence
    cadence_map = {1: "hàng ngày", 2: "hàng tháng",
                   3: "hàng quý", 4: "hàng năm"}
    cadence = cadence_map.get(report_type)
    if not cadence:
        raise ValueError(f"Invalid report_type: {report_type}")
    cadence_info = f"Dữ liệu được cập nhật {cadence}."

    # Determine time period based on quarterly reporting rules
    period = ""
    if report_type == 3:  # This logic is specific to quarterly reports
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports")

        try:
            # Ensure report_quarter is an integer for the match statement
            report_quarter = int(report_quarter)
        except (ValueError, TypeError):
            raise ValueError(
                f"Invalid report_quarter format: {report_quarter}")

        match report_quarter:
            case 6:
                period = f"6 tháng đầu năm {report_year}"
            case 9:
                period = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                period = f"quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    else:
        # Fallback for non-quarterly reports, though the prompt focuses on quarterly
        period = f"năm {report_year}"

    # Prepare location and industry fragments
    location_text = " của Việt Nam" if location_code == "VN" else ""
    industry_text = f" (mã ngành {industry_code})" if industry_code else ""

    # Construct the base description part
    base_desc = f"{norm_type_name} cho ngành nghệ thuật, vui chơi và giải trí{industry_text}{location_text}"

    # Handle NULL value case
    if norm_value is None:
        return f"Giá trị của {base_desc.lower()} trong {period} không được ghi nhận. {cadence_info}"

    # Handle numeric value cases
    try:
        value = float(norm_value)
    except (ValueError, TypeError):
        # Handle cases where norm_value is not a number or None
        return f"Giá trị của {base_desc.lower()} trong {period} không hợp lệ. {cadence_info}"

    # Convert to percentage and determine change description
    percent_value = value * 100

    if value > 0:
        change_desc = f"tăng {percent_value:.2f}%"
    elif value < 0:
        change_desc = f"giảm {abs(percent_value):.2f}%"
    else:
        change_desc = "không thay đổi"

    return f"{base_desc} trong {period} đã {change_desc} so với kỳ trước. {cadence_info}"


def build_context_38(**kwargs):
    """
    Creates a natural language description for Producer Price Index changes
    in Agriculture, Forestry, and Fisheries.
    """
    # Baked-in variables as required
    norm_name = "Nông, lâm nghiệp và thủy sản (so với cùng kỳ)"
    norm_type_name = "Chỉ số giá sản xuất"

    # Retrieve variables from kwargs
    report_type = kwargs.get("report_type")
    report_quarter = kwargs.get("report_quarter")
    report_year = kwargs.get("report_year")
    norm_value = kwargs.get("norm_value")
    location_code = kwargs.get("location_code")
    industry_code = kwargs.get("industry_code")
    unit_code = kwargs.get("unit_code")

    # Handle cases with no unit_code
    if unit_code is None or unit_code == "":
        return "Số liệu này không thể sử dụng do thiếu mã đơn vị."

    # Determine cadence
    cadence_map = {1: "hàng ngày", 2: "hàng tháng",
                   3: "hàng quý", 4: "hàng năm"}
    cadence_str = cadence_map.get(report_type)
    if not cadence_str:
        raise ValueError(f"Invalid report_type: {report_type}")

    # Determine the reporting period string based on cadence
    period_str = ""
    if cadence_str == "hàng quý":
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports")
        if isinstance(report_quarter, str):
            report_quarter = int(report_quarter)

        match report_quarter:
            case 6:
                period_str = f"6 tháng đầu năm {report_year}"
            case 9:
                period_str = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                period_str = f"Quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    elif report_year:
        # Fallback for non-quarterly reports, if year is provided
        period_str = f"năm {report_year}"

    # Process the metric value
    value_phrase = ""
    if norm_value is None:
        value_phrase = "có giá trị chưa xác định"
    else:
        value = float(norm_value)
        # Convert to percentage, format with Vietnamese comma decimal separator
        formatted_value = f"{abs(value * 100):.2f}".replace('.', ',') + "%"

        if value > 0:
            value_phrase = f"tăng {formatted_value}"
        elif value < 0:
            value_phrase = f"giảm {formatted_value}"
        else:
            value_phrase = "không đổi"

    # Assemble the final description
    # Combine norm_type_name and the base of norm_name for clarity
    base_metric_name = norm_name.split(' (')[0].lower()
    description = f"{norm_type_name} {base_metric_name}"

    if industry_code:
        description += f" ngành {industry_code}"

    if location_code == "VN":
        description += " của Việt Nam"

    if period_str:
        description += f" trong {period_str}"

    description += f" {value_phrase}"

    if norm_value is not None and value != 0:
        description += " so với cùng kỳ năm trước"

    description += f". Dữ liệu được cập nhật {cadence_str}."

    return description


def build_context_39(**kwargs):
    """
    Creates a natural language description for the producer price index
    for the Agriculture, Forestry, and Fishery sector.
    """
    # Baked-in variables
    norm_name = "Nông, lâm nghiệp và thủy sản (so với kỳ trước)"
    norm_type_name = "Chỉ số giá sản xuất"

    # Retrieve variables from kwargs
    report_type = kwargs.get("report_type")
    report_quarter = kwargs.get("report_quarter")
    report_year = kwargs.get("report_year")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    location_code = kwargs.get("location_code")
    industry_code = kwargs.get("industry_code")

    # Disclaimer for missing unit code
    if unit_code is None or unit_code == "":
        return "Số liệu này không thể sử dụng được do thiếu mã đơn vị."

    # Determine cadence
    cadence_map = {
        1: "hàng ngày",
        2: "hàng tháng",
        3: "hàng quý",
        4: "hàng năm"
    }
    cadence_str = cadence_map.get(report_type)
    if not cadence_str:
        cadence_text = "Tần suất cập nhật không xác định."
    else:
        cadence_text = f"Dữ liệu được cập nhật {cadence_str}."

    # Determine location and industry text
    location_text = " tại Việt Nam" if location_code == "VN" else ""
    industry_text = f" cho ngành {industry_code}" if industry_code else ""

    # Determine the time period, handling special quarterly cases
    time_period = ""
    if cadence_str == "hàng quý":
        if report_quarter is None or not report_year:
            raise ValueError(
                "report_quarter and report_year are required for quarterly reports")

        if isinstance(report_quarter, str):
            report_quarter = int(report_quarter)

        match report_quarter:
            case 6:
                time_period = f"6 tháng đầu năm {report_year}"
            case 9:
                time_period = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_period = f"Quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    else:
        # Simplified handling for other cadences
        time_period = f"năm {report_year}" if report_year else "một kỳ báo cáo"

    # Construct the main subject of the sentence
    subject = f"{norm_type_name.lower()} của ngành nông, lâm nghiệp và thủy sản{location_text}{industry_text}"

    # Handle NULL norm_value
    if norm_value is None:
        return f"Vào {time_period}, giá trị cho {subject} không được ghi nhận. {cadence_text}"

    # Process the numeric value
    value = float(norm_value)

    if value == 0:
        description = f"Vào {time_period}, {subject} không thay đổi so với kỳ trước. {cadence_text}"
    else:
        # Convert to percentage as per instruction
        percent_value = value * 100
        change_status = "tăng" if value > 0 else "giảm"
        formatted_value = f"{abs(percent_value):.2f}%"
        description = f"Vào {time_period}, {subject} đã {change_status} {formatted_value} so với kỳ trước. {cadence_text}"

    return description


def build_context_4(**kwargs):
    """
    Creates a natural language description for the state budget expenditure norm.
    """
    # Baked-in variables as per instructions
    norm_name = "Tổng chi ngân sách nhà nước (dự toán)"
    norm_type_name = "Cân đối Ngân sách Nhà nước"

    # --- 1. Extract and validate primary variables ---
    unit_code = kwargs.get("unit_code")
    if unit_code is None or unit_code == "":
        return "Chỉ số này không thể sử dụng do thiếu mã đơn vị."

    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    norm_value = kwargs.get("norm_value")
    location_code = kwargs.get("location_code")
    industry_code = kwargs.get("industry_code")
    report_quarter = kwargs.get("report_quarter")

    # --- 2. Process variables into Vietnamese text fragments ---

    # Cadence
    cadence_map = {1: "hàng ngày", 2: "hàng tháng",
                   3: "hàng quý", 4: "hàng năm"}
    cadence = cadence_map.get(report_type)
    if not cadence:
        raise ValueError(f"Invalid report_type: {report_type}")

    # Location
    location_text = "tại Việt Nam" if location_code == "VN" else ""

    # Industry
    industry_text = f"cho ngành {industry_code}" if industry_code else ""

    # Time Period
    time_period_text = ""
    if report_type == 4:  # Yearly
        time_period_text = f"cho năm {report_year}"
    elif report_type == 3:  # Quarterly
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports")
        if isinstance(report_quarter, str):
            report_quarter = int(report_quarter)

        match report_quarter:
            case 6:
                time_period_text = f"lũy kế 6 tháng đầu năm {report_year}"
            case 9:
                time_period_text = f"lũy kế 9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_period_text = f"cho quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")

    # Value and Unit (with specific conversion rule)
    if norm_value is None:
        value_text = "có giá trị chưa xác định"
    else:
        # Specific instruction: convert from VNĐ to Tỷ VNĐ (divide by 1e12)
        value_in_billions = norm_value / 1_000_000_000_000
        # Format with dot as thousands separator for Vietnamese style
        formatted_value = f"{value_in_billions:,.0f}".replace(",", ".")
        unit_text = "tỷ VNĐ"
        value_text = f"là {formatted_value} {unit_text}"

    # --- 3. Assemble the final description ---
    parts = [
        f"Theo nhóm chỉ số {norm_type_name}, {norm_name}",
        location_text,
        industry_text,
        time_period_text,
        value_text
    ]

    description = " ".join(filter(None, parts))
    description += f". Số liệu được cập nhật {cadence}."

    return description


def build_context_40(**kwargs):
    # Baked-in variables
    norm_name = "nông nghiệp và dịch vụ có liên quan"
    norm_type_name = "Chỉ số giá sản xuất"

    # Retrieve variables from kwargs
    report_type = kwargs.get("report_type")
    report_quarter = kwargs.get("report_quarter")
    report_year = kwargs.get("report_year")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    location_code = kwargs.get("location_code")
    industry_code = kwargs.get("industry_code")

    # Check for unit_code presence
    if unit_code is None or unit_code == "":
        return "Chỉ số này không thể sử dụng được do thiếu mã đơn vị."

    # Determine cadence
    cadence_map = {
        1: "hàng ngày",
        2: "hàng tháng",
        3: "hàng quý",
        4: "hàng năm"
    }
    cadence_desc = cadence_map.get(report_type)
    if not cadence_desc:
        raise ValueError(f"Invalid report_type: {report_type}")

    # Determine the reporting period string
    period_str = ""
    if report_type == 3:  # Quarterly
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports")

        if isinstance(report_quarter, str):
            try:
                report_quarter = int(report_quarter)
            except (ValueError, TypeError):
                raise ValueError(
                    f"Invalid report_quarter format: {report_quarter}")

        match report_quarter:
            case 6:
                period_str = f"6 tháng đầu năm {report_year}"
            case 9:
                period_str = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                period_str = f"Quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    else:
        # Placeholder for other report types if they need specific period strings
        # For this problem, only quarterly logic is detailed.
        # Fallback to year for simplicity if not quarterly.
        period_str = f"năm {report_year}"

    # Format the value string
    value_str = ""
    if norm_value is None:
        value_str = "có giá trị không xác định"
    else:
        # Convert to percentage as per instructions
        value = norm_value * 100
        if value > 0:
            value_str = f"đã tăng {value:.2f}%"
        elif value < 0:
            value_str = f"đã giảm {abs(value):.2f}%"
        else:
            value_str = "không thay đổi"

    # Format optional strings
    location_str = "Tại Việt Nam, " if location_code == "VN" else ""
    industry_str = f"trong ngành {industry_code}, " if industry_code else ""

    # Assemble the main sentence
    if norm_value is None:
        main_sentence = (
            f"{location_str}{industry_str}{norm_type_name.lower()} cho {norm_name} "
            f"trong {period_str} {value_str}."
        )
    else:
        main_sentence = (
            f"{location_str}{industry_str}{norm_type_name.lower()} cho {norm_name} "
            f"trong {period_str} {value_str} so với cùng kỳ năm trước."
        )

    # Capitalize the first letter
    if main_sentence:
        main_sentence = main_sentence[0].upper() + main_sentence[1:]

    cadence_sentence = f"Dữ liệu được cập nhật {cadence_desc}."

    return f"{main_sentence} {cadence_sentence}"


def build_context_41(**kwargs):
    """
    Creates a Vietnamese natural language description for the producer price index 
    for forestry and related services.
    """
    # Baked-in variables as per instructions
    norm_name = "Lâm nghiệp và dịch vụ có liên quan (so với cùng kỳ)"
    norm_type_name = "Chỉ số giá sản xuất"

    # Retrieve variables from kwargs
    report_type = kwargs.get("report_type")
    report_quarter = kwargs.get("report_quarter")
    report_year = kwargs.get("report_year")
    norm_value = kwargs.get("norm_value")
    location_code = kwargs.get("location_code")
    industry_code = kwargs.get("industry_code")

    # Generate cadence string
    cadence_map = {
        1: "hàng ngày",
        2: "hàng tháng",
        3: "hàng quý",
        4: "hàng năm"
    }
    cadence_text = cadence_map.get(report_type, "định kỳ")

    # Handle NULL value case
    if norm_value is None:
        return f"Giá trị của chỉ số chưa được xác định. Số liệu được cập nhật {cadence_text}."

    # Process time period based on report_quarter
    if report_quarter is None:
        raise ValueError("report_quarter is required for this metric.")

    if isinstance(report_quarter, str):
        try:
            report_quarter = int(report_quarter)
        except (ValueError, TypeError):
            raise ValueError(
                f"Invalid report_quarter format: {report_quarter}")

    time_str = ""
    match report_quarter:
        case 6:
            time_str = f"6 tháng đầu năm {report_year}"
        case 9:
            time_str = f"9 tháng đầu năm {report_year}"
        case 1 | 2 | 3 | 4:
            time_str = f"Quý {report_quarter} năm {report_year}"
        case _:
            raise ValueError(f"Invalid report_quarter: {report_quarter}")

    # Process norm_value and create change string
    # Per instructions, convert value to percentage
    value_pct = norm_value * 100
    if value_pct > 0:
        change_str = f"tăng {value_pct:.2f}%"
    elif value_pct < 0:
        change_str = f"giảm {abs(value_pct):.2f}%"
    else:
        change_str = "không thay đổi"

    # Format number for Vietnamese locale (e.g., 3.96 -> 3,96)
    change_str = change_str.replace('.', ',')

    # Prepare optional strings for location and industry
    location_str = " tại Việt Nam" if location_code == "VN" else ""
    industry_str = f" cho ngành {industry_code}" if industry_code else ""

    # Combine norm names for a clearer description
    metric_full_name = f"{norm_type_name.lower()} {norm_name.split(' (')[0].lower()}"

    # Assemble the final description
    description = (
        f"Trong {time_str}, {metric_full_name}{industry_str}{location_str} "
        f"đã {change_str} so với cùng kỳ năm trước. "
        f"Số liệu được cập nhật {cadence_text}."
    )

    return description


def build_context_42(**kwargs):
    """
    Generates a Vietnamese natural language description for the producer price index
    of fishery products.
    """
    # Baked-in variables as per instructions
    norm_name = "Thủy sản khai thác, nuôi trồng (so với cùng kỳ)"
    norm_type_name = "Chỉ số giá sản xuất"

    # Retrieve variables from kwargs
    norm_value = kwargs.get("norm_value")
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    report_quarter = kwargs.get("report_quarter")
    unit_code = kwargs.get("unit_code")
    location_code = kwargs.get("location_code")

    # Check for unusable metric due to missing unit_code
    if unit_code is None or unit_code == "":
        return "Số liệu không thể sử dụng do thiếu mã đơn vị."

    # Determine cadence from report_type
    cadence_map = {1: "hàng ngày", 2: "hàng tháng",
                   3: "hàng quý", 4: "hàng năm"}
    cadence = cadence_map.get(report_type)
    if not cadence:
        raise ValueError(f"Invalid report_type: {report_type}")

    # Determine the time period string, handling special quarterly cases
    time_str = f"năm {report_year}"  # Default time string
    if report_type == 3:  # Logic for quarterly reports
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports")

        if isinstance(report_quarter, str):
            try:
                report_quarter = int(report_quarter)
            except (ValueError, TypeError):
                raise ValueError(
                    f"Invalid report_quarter format: {report_quarter}")

        match report_quarter:
            case 6:
                time_str = f"6 tháng đầu năm {report_year}"
            case 9:
                time_str = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_str = f"quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")

    # Prepare sentence components
    location_prefix = "Tại Việt Nam, " if location_code == "VN" else ""
    metric_name_full = f"{norm_type_name} {norm_name.split('(')[0].strip()}"

    # Handle NULL value case
    if norm_value is None:
        description = (
            f"{location_prefix}{metric_name_full.lower()} cho {time_str} chưa có dữ liệu. "
            f"Số liệu này được cập nhật {cadence}."
        )
        return description.capitalize()

    # Handle numeric values (positive, negative, zero)
    # The unit instruction requires converting the value to a percentage
    value_pct = norm_value * 100

    if value_pct == 0:
        value_desc = "không thay đổi"
    elif value_pct > 0:
        value_desc = f"tăng {value_pct:.2f}%"
    else:  # value_pct < 0
        value_desc = f"giảm {abs(value_pct):.2f}%"

    # Assemble the final description
    description = (
        f"{location_prefix}{metric_name_full.lower()} trong {time_str} "
        f"đã {value_desc} so với cùng kỳ năm trước. "
        f"Số liệu này được cập nhật {cadence}."
    )

    return description.capitalize()


def build_context_43(**kwargs):
    """
    Generates a natural language description for the Producer Price Index for Industry (YoY).
    """
    # Baked-in variables for this specific context
    norm_name = "Công nghiệp (so với cùng kỳ)"
    norm_type_name = "Chỉ số giá sản xuất"
    full_norm_name = f"{norm_type_name} {norm_name.split('(')[0].strip()}"

    # Retrieve variables from kwargs
    norm_value = kwargs.get("norm_value")
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    report_quarter = kwargs.get("report_quarter")
    location_code = kwargs.get("location_code")
    industry_code = kwargs.get("industry_code")
    # Retrieved for the explicit check requirement
    unit_code = kwargs.get("unit_code")

    # The code must explicitly test for unit_code, even if this specific
    # context (43) always has conversion instructions.
    if unit_code is None or unit_code == "":
        # Per instruction, this context has its own unit rules (convert to %),
        # so a general "unusable" disclaimer is not applicable here.
        # This check is included to meet the prompt's requirement for its presence.
        pass

    # Determine cadence from report_type
    cadence_map = {1: "hàng ngày", 2: "hàng tháng",
                   3: "hàng quý", 4: "hàng năm"}
    cadence = cadence_map.get(report_type)
    if not cadence:
        raise ValueError(f"Invalid report_type: {report_type}")

    # Determine the reporting period, handling special cumulative quarters
    period = ""
    if report_type == 3:  # Quarterly reports
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports.")
        if isinstance(report_quarter, str):
            report_quarter = int(report_quarter)

        match report_quarter:
            case 6:
                period = f"6 tháng đầu năm {report_year}"
            case 9:
                period = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                period = f"Quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    elif report_type == 4:  # Yearly reports
        period = f"năm {report_year}"
    else:
        # Extend with other report types if necessary
        pass

    # Build location and industry strings
    location_str = "Tại Việt Nam" if location_code == "VN" else ""
    metric_and_industry = f"{full_norm_name.lower()}"
    if industry_code:
        metric_and_industry += f" cho ngành {industry_code}"

    # Handle NULL/None case for norm_value
    if norm_value is None:
        parts = [location_str,
                 f"giá trị cho {metric_and_industry} {period} không xác định"]
        sentence = ", ".join(filter(None, parts))
        return f"{sentence.capitalize()}. Dữ liệu được cập nhật {cadence}."

    # Process the value
    if norm_value > 0:
        verb = "tăng"
    elif norm_value < 0:
        verb = "giảm"
    else:
        verb = "không đổi"

    # Assemble the final description
    value_str = f"{abs(norm_value * 100):.2f}%".replace(".", ",")

    main_parts = [
        location_str,
        f"{metric_and_industry} {period}",
        verb
    ]

    if norm_value != 0:
        main_parts.append(value_str)

    main_parts.append("so với cùng kỳ.")

    sentence = " ".join(filter(None, main_parts))
    if location_str:
        sentence = sentence.replace(f"{location_str} ", f"{location_str}, ", 1)

    cadence_sentence = f"Dữ liệu được cập nhật {cadence}."

    return f"{sentence.capitalize()} {cadence_sentence}"


def build_context_44(**kwargs):
    """
    Creates a Vietnamese natural language description for the producer price index
    for the mining sector, based on input key-value pairs.
    """
    # Baked-in variables
    norm_name = "Khai khoáng (so với cùng kỳ)"
    norm_type_name = "Chỉ số giá sản xuất"

    # Retrieve variables from kwargs
    norm_value = kwargs.get("norm_value")
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    report_quarter = kwargs.get("report_quarter")
    location_code = kwargs.get("location_code")
    industry_codes = kwargs.get("industry_codes")

    # Handle NULL norm_value
    if norm_value is None:
        return f"Giá trị cho {norm_type_name} ngành khai khoáng trong kỳ báo cáo chưa được xác định."

    # Determine cadence
    cadence_map = {1: "hàng ngày", 2: "hàng tháng",
                   3: "hàng quý", 4: "hàng năm"}
    cadence_vn = cadence_map.get(report_type)
    if not cadence_vn:
        raise ValueError(f"Invalid report_type: {report_type}")
    cadence_str = f"Dữ liệu được cập nhật {cadence_vn}."

    # Determine time period with special quarterly logic
    time_period = ""
    if report_type == 3:  # Quarterly
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports.")
        if isinstance(report_quarter, str):
            try:
                report_quarter = int(report_quarter)
            except (ValueError, TypeError):
                raise ValueError(
                    f"Invalid report_quarter format: {report_quarter}")

        match report_quarter:
            case 6:
                time_period = f"6 tháng đầu năm {report_year}"
            case 9:
                time_period = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_period = f"Quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    else:
        # Placeholder for other report types, not required by the prompt
        time_period = f"năm {report_year}"

    # Handle industry code
    industry_map = {'basic_resources': 'tài nguyên cơ bản'}
    industry_str = ""
    if industry_codes:
        names = [industry_map.get(code)
                 for code in industry_codes if industry_map.get(code)]
        if names:
            industry_str = f" (thuộc ngành {', '.join(names)})"

    # Handle location
    location_str = " của Việt Nam" if location_code == "VN" else ""

    # Process value: convert to percentage and create change description
    value_pct = float(norm_value) * 100
    formatted_value = f"{abs(value_pct):.2f}".replace('.', ',')

    if value_pct > 0:
        change_str = f"tăng {formatted_value}%"
    elif value_pct < 0:
        change_str = f"giảm {formatted_value}%"
    else:
        change_str = "không thay đổi"

    # Assemble the final sentence
    description = (
        f"{norm_type_name} ngành khai khoáng{industry_str}{location_str} "
        f"trong {time_period} đã {change_str} so với cùng kỳ năm trước. {cadence_str}"
    )

    return description


def build_context_45(**kwargs):
    # Baked-in variables
    norm_name = "Công nghiệp chế biến, chế tạo (so với cùng kỳ)"
    norm_type_name = "Chỉ số giá sản xuất"
    metric_display_name = f"{norm_type_name} của ngành {norm_name.split(' (')[0].lower()}"

    # Retrieve variables from kwargs
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    report_quarter = kwargs.get("report_quarter")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    location_code = kwargs.get("location_code")
    industry_code = kwargs.get("industry_code")

    # Rule: Handle unusable metric due to lack of unit_code
    if unit_code is None or unit_code == "":
        return "Số liệu này không thể sử dụng do thiếu mã đơn vị."

    # Rule: Determine cadence description from report_type
    cadence_map = {
        1: "hàng ngày",
        2: "hàng tháng",
        3: "hàng quý",
        4: "hàng năm"
    }
    cadence_desc = cadence_map.get(report_type)
    if not cadence_desc:
        raise ValueError(f"Invalid report_type: {report_type}")

    # Rule: Determine time period, with special handling for quarterly reports
    time_period_str = ""
    if report_type == 3:  # Quarterly
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports")
        if isinstance(report_quarter, str):
            report_quarter = int(report_quarter)

        match report_quarter:
            case 6:
                time_period_str = f"6 tháng đầu năm {report_year}"
            case 9:
                time_period_str = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_period_str = f"quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    else:
        # Placeholder for other report types if they were needed
        time_period_str = f"năm {report_year}"

    # Build the main sentence parts
    sentence_parts = []

    if location_code == "VN":
        sentence_parts.append("Tại Việt Nam,")

    if industry_code:
        sentence_parts.append(f"đối với ngành {industry_code},")

    # Rule: Handle NULL, positive, negative, or zero values
    if norm_value is None:
        main_clause = f"giá trị cho {metric_display_name} trong {time_period_str} là không xác định"
    else:
        value = float(norm_value) * 100
        if value > 0:
            change_str = f"đã tăng {value:,.3f}%"
        elif value < 0:
            change_str = f"đã giảm {abs(value):,.3f}%"
        else:
            change_str = "không thay đổi"

        main_clause = f"{metric_display_name} trong {time_period_str} {change_str} so với cùng kỳ năm trước"

    sentence_parts.append(main_clause + ".")

    # Add cadence information
    sentence_parts.append(f"Dữ liệu được cập nhật {cadence_desc}.")

    # Assemble the final description
    final_description = " ".join(sentence_parts)

    return final_description.replace(" ,", ",").replace(" .", ".")


def build_context_46(**kwargs):
    """
    Creates a natural language description for the Producer Price Index for utilities.
    """
    # Baked-in variables as per requirements
    norm_name = "Sản xuất và phân phối điện, khí đốt, nước nóng, hơi nước và điều hòa không khí (so với cùng kỳ)"
    norm_type_name = "Chỉ số giá sản xuất"

    # Retrieve values from kwargs
    report_type = kwargs.get("report_type")
    report_quarter = kwargs.get("report_quarter")
    report_year = kwargs.get("report_year")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")

    # Handle cases where unit_code is missing, making the metric unusable
    if unit_code is None or unit_code == "":
        return "Số liệu này không thể sử dụng do thiếu mã đơn vị."

    # Determine cadence from report_type
    cadence_map = {1: "hàng ngày", 2: "hàng tháng",
                   3: "hàng quý", 4: "hàng năm"}
    cadence = cadence_map.get(report_type)

    if not cadence or not report_year:
        return "Không thể tạo mô tả do thiếu thông tin về kỳ báo cáo."

    # Determine period string based on the quarter
    period_str = ""
    if report_type == 3:  # Quarterly
        if report_quarter is None:
            return "Không thể tạo mô tả do thiếu thông tin về quý báo cáo."

        if isinstance(report_quarter, str):
            try:
                report_quarter = int(report_quarter)
            except (ValueError, TypeError):
                return f"Quý báo cáo không hợp lệ: {report_quarter}"

        match report_quarter:
            case 6:
                period_str = f"6 tháng đầu năm {report_year}"
            case 9:
                period_str = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                period_str = f"Quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    else:
        # This function is specifically designed for quarterly reports (type 3)
        # as per the prompt's context.
        period_str = f"năm {report_year}"  # Fallback for non-quarterly types

    # Handle NULL norm_value
    if norm_value is None:
        return (f"Tại Việt Nam, giá trị cho chỉ số giá sản xuất của ngành tiện ích "
                f"trong {period_str} chưa có. Dữ liệu được cập nhật {cadence}.")

    # Format the value into a change description string
    try:
        value_pct = norm_value * 100
        if value_pct > 0:
            change_str = f"tăng {value_pct:.2f}%"
        elif value_pct < 0:
            change_str = f"giảm {abs(value_pct):.2f}%"
        else:
            change_str = "không thay đổi"
    except (TypeError, ValueError):
        return "Giá trị của chỉ số không hợp lệ."

    # A simplified industry name for better readability
    industry_name = "ngành tiện ích"

    # Assemble the final description
    description = (
        f"Tại Việt Nam, {norm_type_name.lower()} của {industry_name} "
        f"trong {period_str} đã {change_str} so với cùng kỳ năm trước. "
        f"Dữ liệu được cập nhật {cadence}."
    )

    return description


def build_context_47(**kwargs):
    """
    Creates a natural language description for the Producer Price Index 
    for water supply and waste management activities.
    """
    # Baked-in variables as per instructions
    norm_name = "Cung cấp nước, hoạt động quản lý và xử lý rác thải, nước thải"
    norm_type_name = "Chỉ số giá sản xuất"

    # Retrieve variables from kwargs
    norm_value = kwargs.get("norm_value")
    report_type = kwargs.get("report_type")
    report_quarter = kwargs.get("report_quarter")
    report_year = kwargs.get("report_year")
    industry_codes = kwargs.get("industry_codes")
    unit_code = kwargs.get("unit_code")

    # Handle cases with no unit_code and no other instructions
    if unit_code is None or unit_code == "":
        return "Số liệu này không thể sử dụng được do thiếu mã đơn vị."

    # Determine cadence from report_type
    cadence_map = {1: "hàng ngày", 2: "hàng tháng",
                   3: "hàng quý", 4: "hàng năm"}
    cadence_vn = cadence_map.get(report_type, "")
    cadence_sentence = f"Dữ liệu được cập nhật {cadence_vn}." if cadence_vn else ""

    # Dynamically handle time period, including special cumulative quarters
    period_str = ""
    if report_quarter is not None and report_year is not None:
        if isinstance(report_quarter, str):
            try:
                report_quarter = int(report_quarter)
            except (ValueError, TypeError):
                raise ValueError(
                    f"Invalid report_quarter format: {report_quarter}")

        match report_quarter:
            case 6:
                period_str = f"6 tháng đầu năm {report_year}"
            case 9:
                period_str = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                period_str = f"trong Quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")

    # Handle NULL/None value case
    if norm_value is None:
        return f"Giá trị của {norm_type_name.lower()} cho hoạt động {norm_name.lower()} {period_str} là không xác định. {cadence_sentence}".strip()

    # Process numeric value (increase, decrease, or no change)
    value = float(norm_value)
    percentage_val = abs(value * 100)

    if value > 0:
        change_str = f"đã tăng {percentage_val:.2f}%"
    elif value < 0:
        change_str = f"đã giảm {percentage_val:.2f}%"
    else:
        change_str = "không thay đổi"

    value_comparison_str = f"{change_str} so với cùng kỳ năm trước"

    # Incorporate industry code if available
    industry_str = ""
    industry_map = {"utilities": "ngành tiện ích"}
    if industry_codes and isinstance(industry_codes, set):
        industry_code = next(iter(industry_codes), None)
        if industry_code in industry_map:
            industry_str = f"của {industry_map[industry_code]} "

    # Assemble the final description
    description = (
        f"{norm_type_name} {industry_str}cho hoạt động {norm_name.lower()} "
        f"{period_str} {value_comparison_str}. {cadence_sentence}"
    )

    return " ".join(description.split())


def build_context_48(**kwargs):
    """
    Creates a natural language description in Vietnamese for the Producer Price Index for Services.
    """
    # Baked-in variables as per instruction
    norm_name = "Dịch vụ (so với cùng kỳ)"
    norm_type_name = "Chỉ số giá sản xuất"

    # Extract variables from kwargs
    norm_value = kwargs.get("norm_value")
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    report_quarter = kwargs.get("report_quarter")
    unit_code = kwargs.get("unit_code")
    location_code = kwargs.get("location_code")
    industry_code = kwargs.get("industry_code")

    # Handle case where norm_value is NULL
    if norm_value is None:
        return "Giá trị của chỉ số không xác định."

    # Explicitly test unit_code. For this specific norm, there are instructions
    # to convert to percentage, so the "unusable" disclaimer is not returned.
    if unit_code is None or unit_code == "":
        pass  # Proceeding with percentage conversion as instructed

    # Determine cadence for the update frequency sentence
    cadence_map = {1: "hàng ngày", 2: "hàng tháng",
                   3: "hàng quý", 4: "hàng năm"}
    cadence_vi = cadence_map.get(report_type)

    # Determine time period string, handling special quarterly cases
    if report_type != 3 or report_quarter is None or report_year is None:
        # This function is tailored for quarterly reports as per the prompt's focus.
        return "Thông tin kỳ báo cáo không đầy đủ hoặc không phải là báo cáo quý."

    if isinstance(report_quarter, str):
        report_quarter = int(report_quarter)

    match report_quarter:
        case 6:
            time_period_str = f"6 tháng đầu năm {report_year}"
        case 9:
            time_period_str = f"9 tháng đầu năm {report_year}"
        case 1 | 2 | 3 | 4:
            time_period_str = f"Quý {report_quarter} năm {report_year}"
        case _:
            raise ValueError(f"Invalid report_quarter: {report_quarter}")

    # Format the value string based on its sign (increase/decrease/no change)
    # The value is converted to a percentage by multiplying by 100.
    value_in_percent = norm_value * 100
    if value_in_percent > 0:
        value_str = f"tăng {abs(value_in_percent):.3f}%"
    elif value_in_percent < 0:
        value_str = f"giảm {abs(value_in_percent):.3f}%"
    else:
        value_str = "không thay đổi"

    # Assemble sentence components
    full_norm_name = f"{norm_type_name} {norm_name.split('(')[0].strip()}"
    location_str = " của Việt Nam" if location_code == "VN" else ""
    industry_str = f" cho ngành {industry_code}" if industry_code else ""

    # Build the final description
    description = (
        f"Trong {time_period_str}, {full_norm_name}{industry_str}{location_str} "
        f"đã {value_str} so với cùng kỳ năm trước. "
        f"Các chỉ số này được cập nhật {cadence_vi}."
    )

    return description


def build_context_49(**kwargs):
    """
    Creates a natural language description for the Producer Price Index 
    of the Transportation and Storage sector.
    """
    # Baked-in variables as required
    norm_name = "Vận tải kho bãi (so với cùng kỳ)"
    norm_type_name = "Chỉ số giá sản xuất"

    # Retrieve values from kwargs
    norm_value = kwargs.get("norm_value")
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    report_quarter = kwargs.get("report_quarter")
    location_code = kwargs.get("location_code")
    unit_code = kwargs.get("unit_code")

    # Explicitly test for unit_code presence
    if unit_code is None or unit_code == "":
        return "Số liệu này không dùng được do thiếu mã đơn vị."

    # Determine cadence from report_type
    cadence_map = {
        1: "hàng ngày",
        2: "hàng tháng",
        3: "hàng quý",
        4: "hàng năm"
    }
    cadence_str = cadence_map.get(report_type, "định kỳ")

    # Dynamically handle quarterly reporting periods
    time_period = ""
    if report_type == 3:  # This logic is specific to quarterly reports
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports")
        if isinstance(report_quarter, str):
            try:
                report_quarter = int(report_quarter)
            except (ValueError, TypeError):
                raise ValueError(
                    f"Invalid report_quarter format: {report_quarter}")

        match report_quarter:
            case 6:
                time_period = f"6 tháng đầu năm {report_year}"
            case 9:
                time_period = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_period = f"Quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    else:
        # Placeholder for other report types if they were to be implemented
        time_period = f"năm {report_year}"

    # Handle location
    location_map = {"VN": "tại Việt Nam"}
    location_str = location_map.get(location_code, "")
    if location_str:
        location_str = " " + location_str

    # Clean the norm_name for more natural sentence construction
    norm_name_clean = norm_name.replace(" (so với cùng kỳ)", "").strip()

    # Handle norm_value (NULL, positive, negative, zero)
    if norm_value is None:
        description = (
            f"Trong {time_period}, giá trị của {norm_type_name} ngành {norm_name_clean}{location_str} "
            f"so với cùng kỳ năm trước là không xác định."
        )
    else:
        value = float(norm_value)
        value_str = f"{abs(value * 100):.2f}%"

        if value > 0:
            verb = "tăng"
            change_str = f"đã {verb} {value_str}"
        elif value < 0:
            verb = "giảm"
            change_str = f"đã {verb} {value_str}"
        else:
            change_str = "không thay đổi"

        description = (
            f"Trong {time_period}, {norm_type_name} ngành {norm_name_clean}{location_str} "
            f"{change_str} so với cùng kỳ năm trước."
        )

    # Combine description with cadence information
    final_description = f"{description} Dữ liệu được cập nhật {cadence_str}."

    return final_description


def build_context_5(**kwargs):
    """
    Creates a natural language description for the state budget expenditure norm.
    """
    # Baked-in variables as per instructions
    norm_name = "Chi Ngân sách Nhà Nước (dự toán)"
    norm_type_name = "Cân đối Ngân sách Nhà nước"

    # Retrieve variables from kwargs
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    report_quarter = kwargs.get("report_quarter")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    location_code = kwargs.get("location_code")
    industry_code = kwargs.get("industry_code")

    # Explicitly test for unit_code as requested
    if unit_code is None or unit_code == "":
        return "Chỉ số này không thể sử dụng được do thiếu mã đơn vị."

    # Process cadence based on report_type
    cadence_map = {
        1: "hàng ngày",
        2: "hàng tháng",
        3: "hàng quý",
        4: "hàng năm"
    }
    cadence_desc = cadence_map.get(report_type)
    if not cadence_desc:
        raise ValueError(f"Invalid report_type: {report_type}")

    # Process time period string based on cadence
    time_period_str = ""
    if report_year:
        if report_type == 4:  # Yearly
            time_period_str = f"cho năm {report_year}"
        elif report_type == 3:  # Quarterly
            if report_quarter is None:
                raise ValueError(
                    "report_quarter is required for quarterly reports")

            try:
                report_quarter = int(report_quarter)
            except (ValueError, TypeError):
                raise ValueError(
                    f"Invalid report_quarter format: {report_quarter}")

            match report_quarter:
                case 6:
                    time_period_str = f"lũy kế 6 tháng đầu năm {report_year}"
                case 9:
                    time_period_str = f"lũy kế 9 tháng đầu năm {report_year}"
                case 1 | 2 | 3 | 4:
                    time_period_str = f"cho quý {report_quarter} năm {report_year}"
                case _:
                    raise ValueError(
                        f"Invalid report_quarter: {report_quarter}")

    # Process the metric value
    if norm_value is None:
        value_str = "không xác định"
    else:
        # Baked-in conversion to "Tỷ VNĐ" for this specific norm
        value_in_ty_vnd = norm_value / 1_000_000_000
        value_str = f"{value_in_ty_vnd:,.0f} Tỷ VNĐ"

    # Build the first part of the description
    desc_parts = [norm_name]
    if location_code == "VN":
        desc_parts.append("của Việt Nam")
    if industry_code:
        desc_parts.append(f"cho ngành {industry_code}")
    if time_period_str:
        desc_parts.append(time_period_str)

    main_clause = " ".join(desc_parts)

    # Assemble the final sentences
    if norm_value is None:
        sentence1 = f"Giá trị cho {main_clause} là không xác định."
    else:
        sentence1 = f"{main_clause} là {value_str}."

    sentence2 = f"Chỉ số này thuộc nhóm {norm_type_name} và được cập nhật {cadence_desc}."

    return f"{sentence1} {sentence2}"


def build_context_50(**kwargs):
    """
    Creates a natural language description in Vietnamese for the producer price index
    of agriculture and related services.
    """
    # Baked-in variables as per instructions
    norm_name = "nông nghiệp và dịch vụ có liên quan"
    norm_type_name = "Chỉ số giá sản xuất"

    # Retrieve variables from kwargs
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    norm_value = kwargs.get("norm_value")
    location_code = kwargs.get("location_code")
    industry_code = kwargs.get("industry_code")
    unit_code = kwargs.get("unit_code")
    report_quarter = kwargs.get("report_quarter")

    # Rule: Handle unusable metric due to a completely empty unit_code
    if unit_code is None or unit_code == "":
        return "Số liệu này không thể sử dụng do thiếu mã đơn vị."

    # Rule: Determine cadence from report_type
    cadence_map = {1: "hàng ngày", 2: "hàng tháng",
                   3: "hàng quý", 4: "hàng năm"}
    cadence = cadence_map.get(report_type)
    if not cadence:
        raise ValueError(f"Invalid report_type: {report_type}")

    # Rule: Determine the time frame, especially for quarterly reports
    time_frame = ""
    if cadence == "hàng quý":
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports")
        if isinstance(report_quarter, str):
            try:
                report_quarter = int(report_quarter)
            except (ValueError, TypeError):
                raise ValueError(
                    f"Invalid report_quarter format: {report_quarter}")

        match report_quarter:
            case 6:
                time_frame = f"6 tháng đầu năm {report_year}"
            case 9:
                time_frame = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_frame = f"Quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    elif report_year:
        time_frame = f"năm {report_year}"

    # Rule: Handle NULL value
    if norm_value is None:
        return f"Giá trị cho {norm_type_name.lower()} của {norm_name} trong {time_frame} không xác định. Dữ liệu được cập nhật {cadence}."

    # Rule: Process the value (convert to percentage and determine change)
    value_perc = norm_value * 100
    if value_perc > 0:
        change_str = f"tăng {abs(value_perc):.2f}%"
    elif value_perc < 0:
        change_str = f"giảm {abs(value_perc):.2f}%"
    else:
        change_str = "không thay đổi"

    # Rule: Incorporate location if present
    location_map = {"VN": "tại Việt Nam"}
    location_str = location_map.get(location_code, "")
    if location_str:
        location_str = " " + location_str

    # Rule: Incorporate industry_code if present
    industry_str = ""
    if industry_code:
        industry_str = f" cho mã ngành {industry_code}"

    # Assemble the final description, capitalizing the start of the sentence
    final_description = (
        f"{time_frame.capitalize()}, {norm_type_name.lower()} của {norm_name}{location_str}{industry_str} "
        f"đã {change_str} so với kỳ trước. Dữ liệu được cập nhật {cadence}."
    )

    return " ".join(final_description.split())


def build_context_51(**kwargs):
    """
    Creates a natural language description for the Producer Price Index 
    for Accommodation and Food Services, compared to the same period last year.
    """
    # Baked-in variables as per instructions
    norm_name = "Dịch vụ lưu trú và ăn uống (so với cùng kỳ)"
    norm_type_name = "Chỉ số giá sản xuất"

    # Retrieve variables from kwargs
    report_type = kwargs.get("report_type")
    report_quarter = kwargs.get("report_quarter")
    report_year = kwargs.get("report_year")
    norm_value = kwargs.get("norm_value")
    location_code = kwargs.get("location_code")
    industry_code = kwargs.get("industry_code")

    # Per instruction, unit_code is not used, and value is converted to percentage.
    # The check for an empty unit_code leading to an "unusable" message is
    # bypassed because specific conversion instructions are provided for this norm.

    # 1. Determine location prefix
    location_map = {"VN": "Tại Việt Nam, "}
    location_str = location_map.get(location_code, "")

    # 2. Prepare metric and industry strings
    metric_str = f"chỉ số giá sản xuất {norm_name.split(' (')[0].lower()}"
    industry_str = f" cho ngành {industry_code}" if industry_code else ""

    # 3. Determine cadence and time period
    cadence_map = {
        1: "hàng ngày",
        2: "hàng tháng",
        3: "theo quý",
        4: "hàng năm"
    }
    cadence_str = cadence_map.get(report_type, "")

    period_str = ""
    if report_type == 3:  # This metric is quarterly
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports.")

        # Ensure report_quarter is an integer for the match statement
        if isinstance(report_quarter, str):
            try:
                report_quarter = int(report_quarter)
            except (ValueError, TypeError):
                raise ValueError(f"Invalid report_quarter: {report_quarter}")

        match report_quarter:
            case 1 | 2 | 3 | 4:
                period_str = f"quý {report_quarter} năm {report_year}"
            case 6:
                period_str = f"6 tháng đầu năm {report_year}"
            case 9:
                period_str = f"9 tháng đầu năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    # Other report_types are not handled as per the specific instructions

    # 4. Format the value string
    if norm_value is None:
        value_str = "có giá trị không xác định"
    else:
        try:
            value = float(norm_value)
            if value > 0:
                value_str = f"tăng {value * 100:.2f}%"
            elif value < 0:
                value_str = f"giảm {abs(value) * 100:.2f}%"
            else:  # value is 0
                value_str = "không đổi"
        except (ValueError, TypeError):
            value_str = "có giá trị không xác định"  # Handle non-numeric norm_value

    # 5. Assemble the final description
    # Capitalize the first letter if there is no location prefix
    if not location_str:
        metric_str = metric_str.capitalize()

    comparison_str = "so với cùng kỳ năm trước"

    description = f"{location_str}{metric_str}{industry_str} {period_str} {value_str} {comparison_str}."
    cadence_sentence = f"Số liệu được cập nhật {cadence_str}."

    return f"{description} {cadence_sentence}"


def build_context_52(**kwargs):
    """
    Creates a Vietnamese natural language description for the Producer Price Index 
    for the Information and Communication sector.
    """
    # Baked-in values as per instructions
    norm_name = "Thông tin và truyền thông (so với cùng kỳ)"
    norm_type_name = "Chỉ số giá sản xuất"

    # Retrieve variables from kwargs
    norm_value = kwargs.get("norm_value")
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    report_quarter = kwargs.get("report_quarter")
    industry_codes = kwargs.get("industry_codes")
    unit_code = kwargs.get("unit_code")

    # Explicitly check for an empty or NULL unit_code
    if unit_code is None or unit_code == "":
        return "Số liệu không thể sử dụng do thiếu mã đơn vị."

    # Determine cadence based on report_type
    cadence_map = {1: "hàng ngày", 2: "hàng tháng",
                   3: "hàng quý", 4: "hàng năm"}
    cadence_str = cadence_map.get(report_type)
    if not cadence_str:
        raise ValueError(f"Invalid report_type: {report_type}")

    # Determine the time period, handling special quarterly cases
    time_str = ""
    if report_type == 3:  # Logic for quarterly reports
        if report_quarter is None or report_year is None:
            raise ValueError(
                "report_quarter and report_year are required for quarterly reports.")

        if isinstance(report_quarter, str):
            try:
                report_quarter = int(report_quarter)
            except (ValueError, TypeError):
                raise ValueError(
                    f"Invalid report_quarter format: {report_quarter}")

        match report_quarter:
            case 6:
                time_str = f"6 tháng đầu năm {report_year}"
            case 9:
                time_str = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_str = f"Quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")

    # Format the industry string if present
    industry_str = ""
    if industry_codes:
        first_industry = next(iter(industry_codes), None)
        if first_industry:
            industry_str = f"ngành {first_industry} "

    # Format the value string
    if norm_value is None:
        value_part = "có giá trị không xác định"
    else:
        # Convert to percentage and determine change direction
        val = float(norm_value) * 100
        if val > 0:
            change_str = f"tăng {val:.2f}%"
        elif val < 0:
            change_str = f"giảm {abs(val):.2f}%"
        else:
            change_str = "không thay đổi"
        value_part = f"đã {change_str} so với cùng kỳ"

    # Assemble the final description
    description = (
        f"Vào {time_str}, {norm_type_name} {industry_str}({norm_name}) "
        f"tại Việt Nam {value_part}. Dữ liệu được cập nhật {cadence_str}."
    )

    return description.replace("  ", " ").strip()


def build_context_53(**kwargs):
    """
    Creates a natural language description for the Producer Price Index for Education and Training.
    """
    # Baked-in variables as per instructions
    norm_name = "Giáo dục và đào tạo"
    norm_type_name = "Chỉ số giá sản xuất"

    # Retrieve variables from kwargs
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    report_quarter = kwargs.get("report_quarter")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    location_code = kwargs.get("location_code")
    industry_code = kwargs.get("industry_code")

    # Although there are instructions to handle empty unit_code, for this specific
    # norm, there's an explicit instruction to convert to percentage, which overrides
    # the "unusable" metric case. We will proceed with the conversion.

    # Determine cadence from report_type
    cadence_map = {1: "hàng ngày", 2: "hàng tháng",
                   3: "hàng quý", 4: "hàng năm"}
    cadence = cadence_map.get(report_type)
    if not cadence:
        raise ValueError(f"Invalid report_type: {report_type}")

    # Determine the time period, handling special cumulative quarters
    time_period = ""
    if cadence == "hàng quý":
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports.")
        if isinstance(report_quarter, str):
            try:
                report_quarter = int(report_quarter)
            except (ValueError, TypeError):
                raise ValueError(
                    f"Invalid report_quarter format: {report_quarter}")

        match report_quarter:
            case 6:
                time_period = f"6 tháng đầu năm {report_year}"
            case 9:
                time_period = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_period = f"quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    elif report_year:
        time_period = f"năm {report_year}"
    else:
        # Fallback if no time information is available
        time_period = "giai đoạn báo cáo"

    # Build location and industry strings if they exist
    location_str = "tại Việt Nam " if location_code == "VN" else ""
    industry_str = f"cho ngành {industry_code} " if industry_code else ""

    # Construct the sentence core
    description_core = (
        f"{norm_type_name} dịch vụ {norm_name.lower()} "
        f"{location_str}{industry_str}trong {time_period}"
    ).strip()

    # Handle NULL value case
    if norm_value is None:
        return (
            f"Giá trị {description_core} không xác định. "
            f"Dữ liệu được cập nhật {cadence}."
        ).capitalize()

    # Handle numeric values (positive, negative, zero)
    # Convert to percentage as per instruction
    value = norm_value * 100
    # Format with Vietnamese decimal comma
    formatted_value = f"{abs(value):.3f}".replace('.', ',')

    if value > 0:
        value_desc = f"tăng {formatted_value}%"
    elif value < 0:
        value_desc = f"giảm {formatted_value}%"
    else:
        value_desc = "không thay đổi"

    # Final assembly
    description = (
        f"Trong {time_period}, {description_core.replace(f'trong {time_period}', '').strip()} "
        f"đã {value_desc} so với cùng kỳ. "
        f"Dữ liệu được cập nhật {cadence}."
    ).capitalize()

    return " ".join(description.split())  # Normalize spacing


def build_context_54(**kwargs):
    """
    Generates a natural language description for the Producer Price Index 
    for the Health and Social Work Activities sector.
    """
    # Baked-in variables as per instructions
    norm_name = "Y tế và hoạt động trợ giúp xã hội (so với cùng kỳ)"
    norm_type_name = "Chỉ số giá sản xuất"

    # Retrieve variables from kwargs
    report_type = kwargs.get("report_type")
    report_quarter = kwargs.get("report_quarter")
    report_year = kwargs.get("report_year")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")

    # Per instructions, this function must test for an empty/null unit_code.
    # However, for this specific metric, there are instructions to convert to a percentage,
    # which take precedence over the "unusable" disclaimer.
    if unit_code is None or unit_code == "":
        # In a general case without conversion instructions, the disclaimer would be here.
        # For this function, we proceed with the mandatory conversion.
        pass

    # Determine cadence for the update frequency sentence
    cadence_map = {1: "hàng ngày", 2: "hàng tháng",
                   3: "hàng quý", 4: "hàng năm"}
    cadence = cadence_map.get(report_type)
    if not cadence:
        raise ValueError(f"Invalid report_type: {report_type}")
    cadence_str = f"Dữ liệu được cập nhật {cadence}."

    # Determine the time period, handling special quarterly cases for report_type 3
    time_period = ""
    if report_type == 3:
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports")

        if isinstance(report_quarter, str):
            try:
                report_quarter = int(report_quarter)
            except (ValueError, TypeError):
                raise ValueError(
                    f"Invalid report_quarter format: {report_quarter}")

        match report_quarter:
            case 6:
                time_period = f"6 tháng đầu năm {report_year}"
            case 9:
                time_period = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_period = f"Quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    else:
        # Fallback for non-quarterly reports
        time_period = f"năm {report_year}" if report_year else "giai đoạn báo cáo"

    # Incorporate the industry context using norm_type_name for clarity
    metric_full_name = f"{norm_type_name} ngành y tế và hoạt động trợ giúp xã hội"

    # Handle NULL norm_value case
    if norm_value is None:
        description = f"{time_period}, {metric_full_name.lower()} có giá trị không xác định. {cadence_str}"
        return description.capitalize()

    # Handle numeric norm_value and convert to percentage
    value_in_percent = norm_value * 100
    if value_in_percent > 0:
        change_text = f"tăng {value_in_percent:.2f}%"
    elif value_in_percent < 0:
        change_text = f"giảm {abs(value_in_percent):.2f}%"
    else:
        change_text = "không đổi"

    # Construct the final description
    description = (
        f"{time_period}, {metric_full_name.lower()} {change_text} so với cùng kỳ. {cadence_str}"
    )

    return description.capitalize()


def build_context_55(**kwargs):
    """
    Creates a natural language description for the Producer Price Index 
    for the Arts, Entertainment and Recreation sector.
    """
    # Baked-in variables
    norm_name = "Nghệ thuật, vui chơi và giải trí (so với cùng kỳ)"
    norm_type_name = "Chỉ số giá sản xuất"

    # Retrieve variables from kwargs
    norm_value = kwargs.get("norm_value")
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    report_quarter = kwargs.get("report_quarter")
    location_code = kwargs.get("location_code")
    industry_code = kwargs.get("industry_code")

    # Determine cadence
    cadence_map = {
        1: "hàng ngày",
        2: "hàng tháng",
        3: "hàng quý",
        4: "hàng năm"
    }
    cadence = cadence_map.get(report_type)
    if not cadence:
        raise ValueError(f"Invalid report_type: {report_type}")

    # Determine time period for quarterly reports
    time_period = ""
    if cadence == "hàng quý":
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports")

        if isinstance(report_quarter, str) and report_quarter.isdigit():
            report_quarter = int(report_quarter)

        match report_quarter:
            case 6:
                time_period = f"6 tháng đầu năm {report_year}"
            case 9:
                time_period = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_period = f"Quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    else:
        # Fallback for other report types, assuming year is primary
        time_period = f"năm {report_year}"

    # Build description components
    metric_desc = f"Chỉ số giá sản xuất ngành nghệ thuật, vui chơi và giải trí"

    location_desc = ""
    if location_code == "VN":
        location_desc = "tại Việt Nam"
    elif location_code:
        location_desc = f"tại {location_code}"

    industry_desc = f" cho ngành {industry_code}" if industry_code else ""

    # Handle NULL norm_value
    if norm_value is None:
        return f"Giá trị cho {metric_desc}{industry_desc} {location_desc} vào {time_period} không được xác định. Dữ liệu được cập nhật {cadence}."

    # Process numeric norm_value
    value = float(norm_value)
    value_pct = value * 100

    if value > 0:
        verb = "tăng"
        formatted_value = f"{value_pct:.2f}%".replace('.', ',')
        main_clause = f"{verb} {formatted_value}"
    elif value < 0:
        verb = "giảm"
        formatted_value = f"{abs(value_pct):.2f}%".replace('.', ',')
        main_clause = f"{verb} {formatted_value}"
    else:
        verb = "không thay đổi"
        main_clause = verb

    # Assemble the final sentence
    result = (
        f"Vào {time_period}, {metric_desc}{industry_desc} {location_desc} "
        f"{main_clause} so với cùng kỳ. Dữ liệu được cập nhật {cadence}."
    )

    return " ".join(result.split())


def build_context_56(**kwargs):
    # Baked-in variables
    norm_name = "Lâm nghiệp và dịch vụ có liên quan (so với kỳ trước)"
    norm_type_name = "Chỉ số giá sản xuất"

    # Retrieve variables from kwargs
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    norm_value = kwargs.get("norm_value")
    location_code = kwargs.get("location_code")
    industry_code = kwargs.get("industry_code")
    report_quarter = kwargs.get("report_quarter")
    unit_code = kwargs.get("unit_code")  # for the unusable metric check

    # This specific norm requires conversion, not the disclaimer.
    # The check for a completely empty unit_code is for other potential cases.
    if unit_code is None or unit_code == "":
        return "Chỉ số này không thể sử dụng do thiếu mã đơn vị (unit_code)."

    # Determine cadence
    cadence_map = {
        1: "hàng ngày",
        2: "hàng tháng",
        3: "hàng quý",
        4: "hàng năm",
    }
    cadence_str = cadence_map.get(report_type)
    if not cadence_str:
        raise ValueError(f"Invalid report_type: {report_type}")

    # Determine time period based on report_type
    time_period_str = ""
    if report_type == 3:  # Quarterly
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports")
        if isinstance(report_quarter, str):
            report_quarter = int(report_quarter)

        match report_quarter:
            case 6:
                time_period_str = f"6 tháng đầu năm {report_year}"
            case 9:
                time_period_str = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_period_str = f"Quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    else:
        # Placeholder for other report types, assuming year is the minimum time unit
        time_period_str = f"năm {report_year}"

    # Build location and industry components
    location_str = "Tại Việt Nam, " if location_code == "VN" else ""
    industry_str = f" (ngành {industry_code})" if industry_code else ""
    norm_name_short = norm_name.split(' (')[0].lower()

    # Handle NULL norm_value
    if norm_value is None:
        return (f"{location_str}giá trị cho {norm_type_name.lower()} ngành {norm_name_short}{industry_str} "
                f"trong {time_period_str} chưa được xác định. "
                f"Dữ liệu được cập nhật {cadence_str}.")

    # Handle numeric norm_value
    value_change_str = ""
    if norm_value > 0:
        value_change_str = f"tăng {norm_value * 100:.3f}%"
    elif norm_value < 0:
        value_change_str = f"giảm {abs(norm_value * 100):.3f}%"
    else:
        value_change_str = "không thay đổi"

    # Assemble the final description
    description = (
        f"{location_str}{norm_type_name} ngành {norm_name_short}{industry_str} "
        f"trong {time_period_str} đã {value_change_str} so với kỳ trước. "
        f"Dữ liệu được cập nhật {cadence_str}."
    )

    return description


def build_context_57(**kwargs):
    """
    Generates a Vietnamese natural language description for the Producer Price Index 
    of harvested and cultivated aquatic products.
    """
    # Baked-in variables as per requirements
    norm_name = "Thủy sản khai thác, nuôi trồng"
    norm_type_name = "Chỉ số giá sản xuất"

    # Retrieve values from kwargs
    norm_value = kwargs.get("norm_value")
    report_type = kwargs.get("report_type")
    report_quarter = kwargs.get("report_quarter")
    report_year = kwargs.get("report_year")
    location_code = kwargs.get("location_code")
    industry_code = kwargs.get("industry_code")
    unit_code = kwargs.get("unit_code")

    # Handle NULL norm_value
    if norm_value is None:
        return f"{norm_type_name} {norm_name} có giá trị không xác định."

    # Handle unit_code. For this specific norm, instructions are to convert to percentage.
    # The check is included for robustness, but the 'unusable' case is not applicable here.
    if unit_code is None or unit_code == "":
        # Convert to percentage as instructed
        value_pct = float(norm_value) * 100
        if value_pct > 0:
            verb = "tăng"
            value_str = f"{value_pct:.2f}%"
        elif value_pct < 0:
            verb = "giảm"
            value_str = f"{abs(value_pct):.2f}%"
        else:
            verb = "không đổi"
            value_str = ""
    else:
        # This case is not expected for this norm based on instructions.
        # A more generic function would handle unit_code here.
        # For now, we raise an error if a unit_code is unexpectedly provided.
        raise ValueError(
            "This function is designed for data without a unit_code that requires percentage conversion.")

    # Determine cadence based on report_type
    cadence_map = {1: "hàng ngày", 2: "hàng tháng",
                   3: "hàng quý", 4: "hàng năm"}
    cadence = cadence_map.get(report_type)
    if not cadence:
        raise ValueError(f"Invalid report_type: {report_type}")
    cadence_text = f"Dữ liệu được cập nhật {cadence}."

    # Dynamically handle time period and comparison based on report_quarter
    if isinstance(report_quarter, str):
        report_quarter = int(report_quarter)

    match report_quarter:
        case 6:
            time_period = f"6 tháng đầu năm {report_year}"
            comparison = "so với cùng kỳ năm trước"
        case 9:
            time_period = f"9 tháng đầu năm {report_year}"
            comparison = "so với cùng kỳ năm trước"
        case 1 | 2 | 3 | 4:
            time_period = f"Quý {report_quarter} năm {report_year}"
            comparison = "so với quý trước"
        case _:
            raise ValueError(f"Invalid report_quarter: {report_quarter}")

    # Handle optional location and industry codes
    location_str = " tại Việt Nam" if location_code == "VN" else ""
    industry_str = f" cho ngành {industry_code}" if industry_code else ""

    # Assemble the final description
    desc = f"{norm_type_name} {norm_name}{industry_str}{location_str} trong {time_period} {verb}"
    if value_str:
        desc += f" {value_str}"
    desc += f" {comparison}. {cadence_text}"

    return desc


def build_context_58(**kwargs):
    """
    Creates a natural language description for the Producer Price Index for Industry
    based on provided economic data.
    """
    # Baked-in variables as per requirements
    norm_name = "Công nghiệp (so với kỳ trước)"
    norm_type_name = "Chỉ số giá sản xuất"
    metric_base_name = "Chỉ số giá sản xuất công nghiệp"

    # Retrieve variables from kwargs
    norm_value = kwargs.get("norm_value")
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    report_quarter = kwargs.get("report_quarter")
    location_code = kwargs.get("location_code")
    industry_code = kwargs.get("industry_code")  # e.g., "chế biến, chế tạo"
    unit_code = kwargs.get("unit_code")

    # Per instructions, this specific norm has instructions to convert to percentage,
    # so the general "unusable" rule for empty unit_code does not apply here.

    # Determine cadence
    cadence_map = {1: "hàng ngày", 2: "hàng tháng",
                   3: "hàng quý", 4: "hàng năm"}
    cadence_str = cadence_map.get(report_type)
    if not cadence_str:
        raise ValueError(f"Invalid report_type: {report_type}")

    # Determine reporting period and comparison string (quarterly logic)
    if report_type != 3:
        raise ValueError(
            "This function is designed for quarterly reports (report_type=3).")

    if report_quarter is None or report_year is None:
        raise ValueError(
            "Quarterly reports require 'report_quarter' and 'report_year'.")

    if isinstance(report_quarter, str):
        try:
            report_quarter = int(report_quarter)
        except (ValueError, TypeError):
            raise ValueError(
                f"Invalid non-integer report_quarter: {kwargs.get('report_quarter')}")

    match report_quarter:
        case 6:
            period_str = f"6 tháng đầu năm {report_year}"
            comparison_str = "so với cùng kỳ năm trước"
        case 9:
            period_str = f"9 tháng đầu năm {report_year}"
            comparison_str = "so với cùng kỳ năm trước"
        case 1 | 2 | 3 | 4:
            period_str = f"Quý {report_quarter} năm {report_year}"
            comparison_str = "so với quý trước"
        case _:
            raise ValueError(f"Invalid report_quarter: {report_quarter}")

    # Handle location and industry
    location_str = " của Việt Nam" if location_code == "VN" else ""
    industry_str = f" ngành {industry_code}" if industry_code else ""
    full_metric_name = f"{metric_base_name}{industry_str}"

    # Handle NULL value case
    if norm_value is None:
        return (f"Giá trị cho {full_metric_name.lower()}{location_str} trong {period_str} chưa được xác định. "
                f"Dữ liệu này được cập nhật {cadence_str}.")

    # Handle numeric values
    value = norm_value * 100
    formatted_value = f"{abs(value):.2f}%"

    if norm_value > 0:
        action = "tăng"
        description = (f"Trong {period_str}, {full_metric_name}{location_str} đã {action} "
                       f"{formatted_value} {comparison_str}.")
    elif norm_value < 0:
        action = "giảm"
        description = (f"Trong {period_str}, {full_metric_name}{location_str} đã {action} "
                       f"{formatted_value} {comparison_str}.")
    else:  # norm_value == 0
        action = "không thay đổi"
        description = (f"Trong {period_str}, {full_metric_name}{location_str} {action} "
                       f"{comparison_str}.")

    cadence_info = f"Dữ liệu này được cập nhật {cadence_str}."

    return f"{description} {cadence_info}"


def build_context_59(**kwargs):
    """
    Creates a natural language description for the producer price index of the mining sector.
    """
    # Baked-in variables
    norm_name = "Khai khoáng (so với kỳ trước)"
    norm_type_name = "Chỉ số giá sản xuất"

    # Retrieve variables from kwargs
    report_type = kwargs.get("report_type")
    report_quarter = kwargs.get("report_quarter")
    report_year = kwargs.get("report_year")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    location_code = kwargs.get("location_code")
    industry_codes = kwargs.get("industry_codes")

    # Per instructions, check for an unusable metric due to lack of unit code
    if unit_code is None or unit_code == "":
        return "Số liệu này không thể sử dụng được do thiếu mã đơn vị."

    # Process cadence based on report_type
    cadence_map = {1: "hàng ngày", 2: "hàng tháng",
                   3: "hàng quý", 4: "hàng năm"}
    cadence_str = cadence_map.get(report_type, "định kỳ")

    # Process location
    location_str = "của Việt Nam" if location_code == "VN" else ""

    # Process industry
    industry_map = {"basic_resources": "(thuộc ngành tài nguyên cơ bản)"}
    industry_str = ""
    if industry_codes:
        for code in industry_codes:
            if code in industry_map:
                industry_str = f" {industry_map[code]}"
                break

    # Process time period, handling special cumulative quarters
    period_str = ""
    if report_type == 3:  # Quarterly reports
        if report_quarter is None or not report_year:
            raise ValueError(
                "Quarterly reports require a 'report_quarter' and 'report_year'.")

        if isinstance(report_quarter, str):
            try:
                report_quarter = int(report_quarter)
            except (ValueError, TypeError):
                raise ValueError(
                    f"Invalid report_quarter format: {report_quarter}")

        match report_quarter:
            case 6:
                period_str = f"trong 6 tháng đầu năm {report_year}"
            case 9:
                period_str = f"trong 9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                period_str = f"trong Quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    elif report_year:
        period_str = f"năm {report_year}"

    # Clean up norm_name to get the base name
    base_norm_name = norm_name.split(' (')[0]

    # Handle NULL norm_value
    if norm_value is None:
        return (
            f"{norm_type_name} ngành {base_norm_name}{industry_str} {location_str} "
            f"{period_str} có giá trị không xác định. Dữ liệu được cập nhật {cadence_str}."
        ).replace("  ", " ").strip()

    # Process the numeric value (positive, negative, or zero)
    try:
        val = float(norm_value)
        if val > 0:
            verb = "tăng"
            formatted_value = f" {abs(val * 100):.3f}%"
        elif val < 0:
            verb = "giảm"
            formatted_value = f" {abs(val * 100):.3f}%"
        else:
            verb = "không thay đổi"
            formatted_value = ""

        value_str = f"{verb}{formatted_value} so với kỳ trước"
    except (ValueError, TypeError):
        return (
            f"{norm_type_name} ngành {base_norm_name}{industry_str} {location_str} "
            f"{period_str} có giá trị không hợp lệ. Dữ liệu được cập nhật {cadence_str}."
        ).replace("  ", " ").strip()

    # Assemble the final description
    description = (
        f"{norm_type_name} ngành {base_norm_name}{industry_str} {location_str} "
        f"{period_str} đã {value_str}. "
        f"Dữ liệu được cập nhật {cadence_str}."
    ).replace("  ", " ").strip()

    return description


def build_context_6(**kwargs):
    """
    Generates a Vietnamese natural language description for the development investment expenditure norm.
    """
    # Baked-in variables as required
    norm_name = "Chi đầu tư phát triển (dự toán)"
    norm_type_name = "Cân đối Ngân sách Nhà nước"

    # Retrieve variables from kwargs
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    location_code = kwargs.get("location_code")
    industry_code = kwargs.get("industry_code")
    report_quarter = kwargs.get("report_quarter")

    # Handle cases with no unit_code
    if not unit_code:  # Covers None and ""
        return "Chỉ số này không thể sử dụng được do thiếu mã đơn vị."

    # Determine cadence and time period string
    cadence_map = {1: "hàng ngày", 2: "hàng tháng",
                   3: "hàng quý", 4: "hàng năm"}
    cadence_str = cadence_map.get(report_type)

    time_period_str = ""
    if report_type == 4:  # Yearly
        time_period_str = f"cho năm {report_year}"
    elif report_type == 3:  # Quarterly
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports")

        # Ensure report_quarter is an integer for the match statement
        if isinstance(report_quarter, str):
            report_quarter = int(report_quarter)

        match report_quarter:
            case 6:
                time_period_str = f"6 tháng đầu năm {report_year}"
            case 9:
                time_period_str = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_period_str = f"Quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    # Other report types can be added here if needed

    # Handle norm_value and unit conversion
    if norm_value is None:
        value_str = "có giá trị không xác định"
    else:
        # Specific conversion for VNĐ to Tỷ VNĐ
        if unit_code == "VNĐ":
            converted_value = norm_value / 1_000_000_000
            # Format with dots as thousand separators for Vietnamese style
            formatted_value = f"{converted_value:,.0f}".replace(",", ".")
            value_str = f"là {formatted_value} tỷ VNĐ"
        else:
            # Fallback for other units
            formatted_value = f"{norm_value:,.2f}".replace(",", ".")
            value_str = f"là {formatted_value} {unit_code}"

    # Build the description parts
    location_str = "của Việt Nam" if location_code == "VN" else ""
    industry_str = f"cho ngành {industry_code}" if industry_code else ""

    # Assemble the final sentence
    parts = [
        norm_name,
        f"trong {norm_type_name}",
        location_str,
        industry_str,
        time_period_str,
        value_str
    ]

    # Filter out empty strings and join
    description = " ".join(filter(None, parts)) + "."
    description = description[0].upper() + description[1:]

    # Add cadence information
    description += f" Số liệu được cập nhật {cadence_str}."

    return description


def build_context_60(**kwargs):
    """
    Generates a Vietnamese natural language description for the Producer Price Index
    of the processing and manufacturing industry.
    """
    # Baked-in variables as per instructions
    norm_name = "Công nghiệp chế biến, chế tạo"
    norm_type_name = "Chỉ số giá sản xuất"

    # Retrieve variables from kwargs
    report_type = kwargs.get("report_type")
    report_quarter = kwargs.get("report_quarter")
    report_year = kwargs.get("report_year")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    location_code = kwargs.get("location_code")
    industry_code = kwargs.get("industry_code")

    # Handle cases where unit_code is missing
    if unit_code is None or unit_code == "":
        return "Chỉ số này không thể sử dụng do thiếu mã đơn vị."

    # Determine cadence based on report_type
    cadence_map = {1: "hàng ngày", 2: "hàng tháng",
                   3: "hàng quý", 4: "hàng năm"}
    cadence_str = cadence_map.get(report_type)
    if not cadence_str:
        # Fallback for unknown report_type, though not strictly required by prompt
        return "Không thể xác định tần suất báo cáo."

    # Determine the time period, with special handling for quarterly reports
    time_period_str = ""
    if report_type == 3:  # Logic specific to quarterly reports
        if report_quarter is None or report_year is None:
            return "Thiếu thông tin về kỳ hoặc năm báo cáo."

        if isinstance(report_quarter, str):
            try:
                report_quarter = int(report_quarter)
            except (ValueError, TypeError):
                raise ValueError(
                    f"Invalid report_quarter format: {report_quarter}")

        match report_quarter:
            case 6:
                time_period_str = f"6 tháng đầu năm {report_year}"
            case 9:
                time_period_str = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_period_str = f"Quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")

    # Process the metric value
    value_clause = ""
    if norm_value is None:
        value_clause = "có giá trị không xác định"
    else:
        try:
            val = float(norm_value) * 100  # Convert to percentage
            if val > 0:
                verb = "tăng"
            elif val < 0:
                verb = "giảm"
            else:
                verb = "không thay đổi"

            # Format number for Vietnamese locale (comma decimal separator)
            formatted_val = f"{abs(val):.2f}".replace('.', ',')
            value_clause = f"đã {verb} {formatted_val}% so với kỳ trước"
        except (ValueError, TypeError):
            value_clause = "có giá trị không hợp lệ"

    # Assemble the final description
    description = f"{norm_type_name} của ngành {norm_name}"

    if industry_code:
        description += f" (mã ngành {industry_code})"

    if location_code == "VN":
        description += " tại Việt Nam"

    if time_period_str:
        description += f" trong {time_period_str}"

    description += f" {value_clause}."
    description += f" Dữ liệu được cập nhật {cadence_str}."

    return description


def build_context_61(**kwargs):
    """
    Creates a natural language description in Vietnamese for a producer price index metric.
    """
    # Baked-in variables as required
    norm_name = "Sản xuất và phân phối điện, khí đốt, nước nóng, hơi nước và điều hòa không khí (so với kỳ trước)"
    norm_type_name = "Chỉ số giá sản xuất"

    # Clean the norm_name to avoid redundancy in the final sentence
    cleaned_norm_name = norm_name.replace(" (so với kỳ trước)", "")

    # Retrieve variables from kwargs
    report_type = kwargs.get("report_type")
    report_quarter = kwargs.get("report_quarter")
    report_year = kwargs.get("report_year")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")

    # This specific metric requires percentage conversion, so the "unusable"
    # disclaimer for an empty unit_code does not apply here.
    if unit_code is None or unit_code == "":
        # Per instructions, convert to percentage instead of showing an error.
        pass

    # Determine cadence based on report_type
    cadence_map = {
        1: "hàng ngày",
        2: "hàng tháng",
        3: "hàng quý",
        4: "hàng năm",
    }
    cadence = cadence_map.get(report_type, "định kỳ không xác định")
    cadence_sentence = f"Dữ liệu này được cập nhật {cadence}."

    # Determine the reporting period using the required match/case structure
    period_str = ""
    if report_quarter is not None and report_year is not None:
        if isinstance(report_quarter, str):
            try:
                report_quarter = int(report_quarter)
            except (ValueError, TypeError):
                raise ValueError(
                    f"Invalid report_quarter format: {report_quarter}")

        match report_quarter:
            case 6:
                period_str = f"6 tháng đầu năm {report_year}"
            case 9:
                period_str = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                period_str = f"Quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    else:
        # Fallback for non-quarterly reports, though the prompt focuses on them
        period_str = f"năm {report_year}"

    # Handle norm_value and construct the main description
    if norm_value is None:
        return (
            f"Trong {period_str}, giá trị cho {norm_type_name} ngành {cleaned_norm_name} chưa được xác định. "
            f"{cadence_sentence}"
        )

    if norm_value == 0:
        return (
            f"Trong {period_str}, {norm_type_name} cho ngành {cleaned_norm_name} không thay đổi so với kỳ trước. "
            f"{cadence_sentence}"
        )

    # Convert value to percentage and determine verb
    value_pct = abs(norm_value * 100)
    formatted_value = f"{value_pct:.2f}%"

    if norm_value > 0:
        change_str = f"tăng {formatted_value}"
    else:  # norm_value < 0
        change_str = f"giảm {formatted_value}"

    return (
        f"Trong {period_str}, {norm_type_name} cho ngành {cleaned_norm_name} đã {change_str} so với kỳ trước. "
        f"{cadence_sentence}"
    )


def build_context_62(**kwargs):
    """
    Creates a natural language description for the Consumer Price Index 
    of Food and Catering Services based on input metrics.
    """
    # Baked-in variables as per requirements
    norm_name = "Hàng ăn và dịch vụ ăn uống"
    norm_type_name = "Chỉ số giá tiêu dùng"

    # Retrieve variables from kwargs
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    report_month = kwargs.get("report_month")
    report_quarter = kwargs.get("report_quarter")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    industry_code = kwargs.get("industry_code")

    # Handle cases where unit_code is missing
    if unit_code is None or unit_code == "":
        return "Chỉ số này không thể dùng được do thiếu mã đơn vị."

    # Determine cadence from report_type
    cadence_map = {1: "hàng ngày", 2: "hàng tháng",
                   3: "hàng quý", 4: "hàng năm"}
    cadence_str = cadence_map.get(report_type)
    if not cadence_str:
        raise ValueError(f"Invalid report_type: {report_type}")

    # Determine the time context for the description
    time_context = ""
    if report_type == 2:  # monthly
        time_context = f"vào tháng {report_month} năm {report_year}"
    elif report_type == 4:  # yearly
        time_context = f"vào năm {report_year}"
    elif report_type == 3:  # quarterly
        if isinstance(report_quarter, str):
            try:
                report_quarter = int(report_quarter)
            except (ValueError, TypeError):
                raise ValueError(f"Invalid report_quarter: {report_quarter}")

        match report_quarter:
            case 6:
                time_context = f"trong 6 tháng đầu năm {report_year}"
            case 9:
                time_context = f"trong 9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_context = f"vào quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    elif report_type == 1:  # daily (assuming month and year are present)
        time_context = f"vào tháng {report_month} năm {report_year}"

    # Incorporate industry if available
    industry_str = f" trong ngành {industry_code}" if industry_code else ""

    # Construct the base of the description
    base_description = f"{norm_type_name} của {norm_name}{industry_str} {time_context}"

    # Finalize description based on norm_value
    if norm_value is None:
        description = f"{base_description} chưa có dữ liệu."
    else:
        norm_value = float(norm_value)
        # Format value for Vietnamese locale (comma for decimal)
        value_str = f"{abs(norm_value):g}".replace('.', ',') + unit_code

        if norm_value > 0:
            description = f"{base_description} tăng {value_str}."
        elif norm_value < 0:
            description = f"{base_description} giảm {value_str}."
        else:  # norm_value is 0
            description = f"{base_description} không thay đổi."

    # Add the cadence information to the final string
    return f"{description} Dữ liệu được cập nhật {cadence_str}."


def build_context_63(**kwargs):
    # Baked-in variables
    norm_name = "Lương thực"
    norm_type_name = "Chỉ số giá tiêu dùng"

    # Retrieve variables from kwargs
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    industry_code = kwargs.get("industry_code")

    # Rule: Check for unusable metric
    if unit_code is None or unit_code == "":
        return "Chỉ số này không thể sử dụng được do thiếu mã đơn vị."

    # Rule: Determine cadence
    cadence_map = {1: "hàng ngày", 2: "hàng tháng",
                   3: "hàng quý", 4: "hàng năm"}
    cadence_str = cadence_map.get(report_type)
    if not cadence_str:
        raise ValueError(f"Invalid report_type: {report_type}")

    # Rule: Build timeframe string based on cadence
    timeframe_str = ""
    if report_type == 2:  # Monthly
        report_month = kwargs.get("report_month")
        timeframe_str = f"tháng {report_month} năm {report_year}"
    elif report_type == 4:  # Yearly
        timeframe_str = f"năm {report_year}"
    elif report_type == 3:  # Quarterly (with special cumulative cases)
        report_quarter = kwargs.get("report_quarter")
        if isinstance(report_quarter, str):
            report_quarter = int(report_quarter)

        match report_quarter:
            case 6:
                timeframe_str = f"6 tháng đầu năm {report_year}"
            case 9:
                timeframe_str = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                timeframe_str = f"quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    # Daily case could be added here if needed

    # Build the main sentence body
    description = f"{norm_type_name} (CPI) của nhóm hàng {norm_name}"

    # Rule: Incorporate industry code if present
    if industry_code:
        description += f" cho ngành {industry_code}"

    description += f" trong {timeframe_str}"

    # Rule: Handle NULL, positive, negative, or zero values
    if norm_value is None:
        description += " chưa có dữ liệu."
    else:
        # Ensure norm_value is a number for comparison
        val = float(norm_value)
        if val > 0:
            description += f" đã tăng {val}{unit_code}."
        elif val < 0:
            description += f" đã giảm {abs(val)}{unit_code}."
        else:  # val == 0
            description += " không thay đổi."

    # Add the cadence information
    description += f" Dữ liệu được cập nhật {cadence_str}."

    return description


def build_context_64(**kwargs):
    # Baked-in variables
    norm_name = "Thực phẩm"
    norm_type_name = "Chỉ số giá tiêu dùng"

    # Retrieve variables from kwargs
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    report_month = kwargs.get("report_month")
    report_quarter = kwargs.get("report_quarter")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    industry_codes = kwargs.get("industry_codes")

    # Handle cases where unit_code is missing
    if not unit_code:
        return "Chỉ số này không thể sử dụng được do thiếu mã đơn vị."

    # Determine cadence and time period string
    time_str = ""
    cadence_str = ""
    if report_type == 1:
        report_day = kwargs.get("report_day")
        time_str = f"vào ngày {report_day} tháng {report_month} năm {report_year}"
        cadence_str = "hàng ngày"
    elif report_type == 2:
        time_str = f"vào tháng {report_month} năm {report_year}"
        cadence_str = "hàng tháng"
    elif report_type == 3:
        cadence_str = "hàng quý"
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports")
        if isinstance(report_quarter, str):
            report_quarter = int(report_quarter)

        match report_quarter:
            case 6:
                time_str = f"trong 6 tháng đầu năm {report_year}"
            case 9:
                time_str = f"trong 9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_str = f"trong quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    elif report_type == 4:
        time_str = f"vào năm {report_year}"
        cadence_str = "hàng năm"

    # Handle industry code
    industry_map = {"food_beverage": "cho ngành thực phẩm và đồ uống"}
    industry_str = ""
    if industry_codes:
        # Assuming we take the first relevant code
        first_code = next(iter(industry_codes), None)
        industry_str = industry_map.get(first_code, "")

    # Handle metric value
    value_str = ""
    if norm_value is None:
        value_str = "có giá trị chưa xác định"
    else:
        if norm_value > 0:
            verb = "tăng"
            value_str = f"đã {verb} {abs(norm_value):g}{unit_code}"
        elif norm_value < 0:
            verb = "giảm"
            value_str = f"đã {verb} {abs(norm_value):g}{unit_code}"
        else:  # norm_value is 0
            value_str = "không thay đổi"

    # Assemble the final description
    parts = [
        f"{norm_type_name} của {norm_name}",
        industry_str,
        time_str,
        value_str
    ]
    main_description = " ".join(part for part in parts if part)

    return f"{main_description}. Số liệu được cập nhật {cadence_str}."


def build_context_65(**kwargs):
    """
    Creates a natural language description for the Consumer Price Index 
    for "Eating Out" based on provided metric values.
    """
    # Baked-in metric names
    norm_name = "Ăn uống ngoài gia đình"
    norm_type_name = "Chỉ số giá tiêu dùng"

    # Retrieve values from kwargs
    report_type = kwargs.get("report_type")
    report_month = kwargs.get("report_month")
    report_year = kwargs.get("report_year")
    report_quarter = kwargs.get("report_quarter")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    industry_code = kwargs.get("industry_code")

    # Immediately check for unit_code; it's unusable without it.
    if unit_code is None or unit_code == "":
        return "Chỉ số này không thể sử dụng được do thiếu mã đơn vị."

    # Determine cadence and time period string
    time_period_string = ""
    cadence = ""
    try:
        report_type = int(report_type)
        if report_year:
            report_year = int(report_year)
        if report_month:
            report_month = int(report_month)

        if report_type == 1:
            report_day = int(kwargs.get("report_day", 1))
            time_period_string = f"ngày {report_day} tháng {report_month} năm {report_year}"
            cadence = "hàng ngày"
        elif report_type == 2:
            time_period_string = f"tháng {report_month} năm {report_year}"
            cadence = "hàng tháng"
        elif report_type == 3:
            cadence = "hàng quý"
            if report_quarter is None:
                raise ValueError(
                    "report_quarter is required for quarterly reports.")
            if isinstance(report_quarter, str):
                report_quarter = int(report_quarter)

            match report_quarter:
                case 6:
                    time_period_string = f"6 tháng đầu năm {report_year}"
                case 9:
                    time_period_string = f"9 tháng đầu năm {report_year}"
                case 1 | 2 | 3 | 4:
                    time_period_string = f"quý {report_quarter} năm {report_year}"
                case _:
                    raise ValueError(
                        f"Invalid report_quarter: {report_quarter}")
        elif report_type == 4:
            time_period_string = f"năm {report_year}"
            cadence = "hàng năm"
        else:
            raise ValueError(f"Invalid report_type: {report_type}")
    except (ValueError, TypeError):
        return "Thông tin về thời gian báo cáo không hợp lệ hoặc không đầy đủ."

    # Build the main components of the sentence
    context_parts = [f"Vào {time_period_string}"]
    if industry_code:
        context_parts.append(f"trong ngành {industry_code}")

    metric_identity = f"{norm_type_name.lower()} (CPI) cho {norm_name}"
    cadence_info = f"Dữ liệu được cập nhật {cadence}."

    # Handle NULL value case
    if norm_value is None:
        base_sentence = ", ".join(context_parts)
        return f"{base_sentence}, giá trị của {metric_identity} là không xác định. {cadence_info}"

    # Handle numeric value cases
    try:
        val = float(norm_value)
        if val > 0:
            value_string = f"tăng {val}{unit_code}"
        elif val < 0:
            value_string = f"giảm {abs(val)}{unit_code}"
        else:
            value_string = f"không đổi là 0{unit_code}"
    except (ValueError, TypeError):
        base_sentence = ", ".join(context_parts)
        return f"{base_sentence}, giá trị của {metric_identity} không hợp lệ. {cadence_info}"

    base_sentence = ", ".join(context_parts)
    return f"{base_sentence}, {metric_identity} {value_string}. {cadence_info}"


def build_context_66(**kwargs):
    # Baked-in variables
    norm_name = "Đồ uống và thuốc lá"
    norm_type_name = "Chỉ số giá tiêu dùng"

    # Retrieve variables from kwargs
    unit_code = kwargs.get("unit_code")
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    norm_value = kwargs.get("norm_value")
    industry_codes = kwargs.get("industry_codes")

    # Rule: Handle missing unit code
    if unit_code is None or unit_code == "":
        return "Chỉ số này không thể sử dụng do thiếu mã đơn vị."

    # Rule: Determine cadence and time period
    time_period = ""
    cadence_text = ""
    if report_type == 1:
        cadence_text = "Dữ liệu này được cập nhật hàng ngày."
        time_period = f"Vào ngày {kwargs.get('report_day')} tháng {kwargs.get('report_month')} năm {report_year}"
    elif report_type == 2:
        cadence_text = "Dữ liệu này được cập nhật hàng tháng."
        time_period = f"Vào tháng {kwargs.get('report_month')} năm {report_year}"
    elif report_type == 3:
        cadence_text = "Dữ liệu này được cập nhật hàng quý."
        report_quarter = kwargs.get("report_quarter")
        if isinstance(report_quarter, str):
            report_quarter = int(report_quarter)

        match report_quarter:
            case 6:
                time_period = f"Trong 6 tháng đầu năm {report_year}"
            case 9:
                time_period = f"Trong 9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_period = f"Vào quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    elif report_type == 4:
        cadence_text = "Dữ liệu này được cập nhật hàng năm."
        time_period = f"Vào năm {report_year}"

    # Rule: Incorporate industry code if present
    industry_text = ""
    if industry_codes:
        codes_str = ", ".join(list(industry_codes))
        industry_text = f" trong ngành {codes_str}"

    # Rule: Handle NULL value
    if norm_value is None:
        return f"{time_period}, giá trị của {norm_type_name.lower()}{industry_text} cho {norm_name} là không xác định. {cadence_text}"

    # Rule: Handle positive, negative, or zero values
    formatted_value = f"{abs(norm_value):g}"
    if norm_value > 0:
        value_text = f"đã tăng {formatted_value}{unit_code}"
    elif norm_value < 0:
        value_text = f"đã giảm {formatted_value}{unit_code}"
    else:  # norm_value == 0
        value_text = "không thay đổi"

    # Assemble the final description
    return f"{time_period}, {norm_type_name}{industry_text} cho {norm_name} {value_text}. {cadence_text}"


def build_context_67(**kwargs):
    # Baked-in variables
    norm_name = "May mặc, giày dép mũ nón"
    norm_type_name = "Chỉ số giá tiêu dùng"

    # Retrieve variables from kwargs
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    report_month = kwargs.get("report_month")
    report_quarter = kwargs.get("report_quarter")
    industry_code = kwargs.get("industry_code")

    # Check for unusable metric due to missing unit_code
    if unit_code is None or unit_code == "":
        return "Số liệu này không thể sử dụng được do thiếu mã đơn vị."

    # Process norm_value
    if norm_value is None:
        value_str = "không xác định"
    else:
        # Format with Vietnamese decimal comma
        value_str = f"{str(norm_value).replace('.', ',')}{unit_code}"

    # Determine cadence from report_type
    try:
        report_type = int(report_type)
    except (ValueError, TypeError):
        raise ValueError(f"Invalid report_type: {report_type}")

    cadence_map = {
        1: "hàng ngày",
        2: "hàng tháng",
        3: "hàng quý",
        4: "hàng năm"
    }
    cadence_text = cadence_map.get(report_type)
    if not cadence_text:
        raise ValueError(f"Invalid report_type: {report_type}")

    # Determine the time period string
    time_str = ""
    if cadence_text == "hàng tháng":
        time_str = f"tháng {report_month} năm {report_year}"
    elif cadence_text == "hàng năm":
        time_str = f"năm {report_year}"
    elif cadence_text == "hàng quý":
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports")
        try:
            report_quarter = int(report_quarter)
        except (ValueError, TypeError):
            raise ValueError(f"Invalid report_quarter: {report_quarter}")

        match report_quarter:
            case 6:
                time_str = f"6 tháng đầu năm {report_year}"
            case 9:
                time_str = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_str = f"quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    # Daily case can be added here if needed

    # Build the description
    full_norm_name = f"{norm_type_name} của {norm_name}"
    if industry_code:
        full_norm_name += f" cho ngành {industry_code}"

    description = f"{full_norm_name} vào {time_str} là {value_str}. Dữ liệu được cập nhật {cadence_text}."

    return description


def build_context_68(**kwargs):
    """
    Generates a Vietnamese natural language description for the Consumer Price Index 
    of Housing and construction materials.
    """
    # Baked-in variables as per requirements
    norm_name = "Nhà ở và vật liệu xây dựng"
    norm_type_name = "Chỉ số giá tiêu dùng"

    # Retrieve variables from the kwargs dictionary
    report_type = kwargs.get("report_type")
    report_month = kwargs.get("report_month")
    report_quarter = kwargs.get("report_quarter")
    report_year = kwargs.get("report_year")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    industry_codes = kwargs.get("industry_codes")

    # Explicitly check if unit_code is None or an empty string
    if unit_code is None or unit_code == "":
        return "Chỉ số này không thể sử dụng do thiếu mã đơn vị."

    # Map report_type to a Vietnamese cadence string
    cadence_map = {1: "hàng ngày", 2: "hàng tháng",
                   3: "hàng quý", 4: "hàng năm"}
    cadence_str = cadence_map.get(report_type)

    # Build the time period string based on the report type
    time_period_str = ""
    if report_type == 1:
        time_period_str = f"Trong ngày của tháng {report_month} năm {report_year}"
    elif report_type == 2:
        time_period_str = f"Trong tháng {report_month} năm {report_year}"
    elif report_type == 3:
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports")

        if isinstance(report_quarter, str):
            try:
                report_quarter = int(report_quarter)
            except (ValueError, TypeError):
                raise ValueError(
                    f"Invalid report_quarter format: {report_quarter}")

        match report_quarter:
            case 6:
                time_period_str = f"Trong 6 tháng đầu năm {report_year}"
            case 9:
                time_period_str = f"Trong 9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_period_str = f"Trong quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    elif report_type == 4:
        time_period_str = f"Trong năm {report_year}"

    # Handle cases where the metric value is NULL
    if norm_value is None:
        return f"Giá trị cho chỉ số '{norm_name}' chưa được xác định."

    # Determine the verb based on the value (positive, negative, or zero)
    if norm_value > 0:
        value_str = f"tăng {norm_value}{unit_code}"
    elif norm_value < 0:
        value_str = f"giảm {abs(norm_value)}{unit_code}"
    else:
        value_str = "không thay đổi"

    # Start building the main descriptive sentence
    description = f"{time_period_str}, {norm_type_name.lower()} của nhóm {norm_name} đã {value_str}."

    # Build the second sentence with additional context (industry and cadence)
    info_parts = []
    if industry_codes:
        industry_map = {"construction_materials": "ngành vật liệu xây dựng"}
        translated_industries = [industry_map.get(
            code, code) for code in industry_codes if code in industry_map]
        if translated_industries:
            info_parts.append(
                f"liên quan đến {', '.join(translated_industries)}")

    if cadence_str:
        info_parts.append(f"được cập nhật {cadence_str}")

    if info_parts:
        additional_info = f"Dữ liệu này {' và '.join(info_parts)}."
        description = f"{description} {additional_info}"

    return description


def build_context_69(**kwargs):
    """
    Creates a natural language description in Vietnamese for a specific economic norm.
    """
    # Baked-in norm information
    norm_name = "Thiết bị và đồ dùng gia đình"
    norm_type_name = "Chỉ số giá tiêu dùng"

    # Retrieve variables from kwargs
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    report_month = kwargs.get("report_month")
    report_quarter = kwargs.get("report_quarter")
    industry_code = kwargs.get("industry_code")

    # Rule: Check for unusable metric due to missing unit_code
    if unit_code is None or unit_code == "":
        return "Chỉ số này không thể sử dụng được do thiếu mã đơn vị."

    # Determine cadence and time period based on report_type
    cadence = ""
    time_period = ""

    if report_type == 1:
        cadence = "hàng ngày"
        report_day = kwargs.get("report_day")
        time_period = f"vào ngày {report_day} tháng {report_month} năm {report_year}"
    elif report_type == 2:
        cadence = "hàng tháng"
        time_period = f"trong tháng {report_month} năm {report_year}"
    elif report_type == 3:
        cadence = "hàng quý"
        if isinstance(report_quarter, str):
            try:
                report_quarter = int(report_quarter)
            except (ValueError, TypeError):
                raise ValueError(
                    f"Invalid report_quarter format: {report_quarter}")

        match report_quarter:
            case 6:
                time_period = f"trong 6 tháng đầu năm {report_year}"
            case 9:
                time_period = f"trong 9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_period = f"trong Quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    elif report_type == 4:
        cadence = "hàng năm"
        time_period = f"trong năm {report_year}"

    # Build the core description parts
    description_base = f"{norm_type_name} cho {norm_name}"
    if industry_code:
        description_base += f" cho ngành {industry_code}"

    # Handle NULL value case
    if norm_value is None:
        return f"{description_base} có giá trị không xác định {time_period}. Chỉ số này được cập nhật {cadence}."

    # Handle numeric value cases
    if norm_value > 0:
        verb = "tăng"
        value_str = f"{norm_value}{unit_code}"
        main_clause = f"{verb} {value_str}"
    elif norm_value < 0:
        verb = "giảm"
        value_str = f"{abs(norm_value)}{unit_code}"
        main_clause = f"{verb} {value_str}"
    else:  # norm_value == 0
        verb = "không thay đổi"
        main_clause = verb

    # Combine all parts into the final description
    description = f"{description_base} {main_clause} {time_period}. Chỉ số này được cập nhật {cadence}."

    return description


def build_context_7(**kwargs):
    """
    Generates a natural language description for the state budget interest payment metric.
    """
    # Baked-in variables
    norm_name = "Chi trả nợ lãi (dự toán)"
    norm_type_name = "Cân đối Ngân sách Nhà nước"

    # Unit code is mandatory for this metric as it requires conversion.
    unit_code = kwargs.get("unit_code")
    if not unit_code:  # Handles None or empty string ""
        return "Chỉ số này không thể sử dụng được do thiếu mã đơn vị."

    # Retrieve variables from kwargs
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    norm_value = kwargs.get("norm_value")
    location_code = kwargs.get("location_code")
    industry_code = kwargs.get("industry_code")

    # Format the value string
    if norm_value is None:
        value_str = "không xác định"
    else:
        # Per instruction, convert from VNĐ to Tỷ VNĐ (Billion VND)
        value_in_billions = norm_value / 1_000_000_000
        # Format with comma separators and no decimals
        formatted_value = f"{int(value_in_billions):,}"
        value_str = f"{formatted_value} tỷ VNĐ"

    # Determine cadence and time period string
    time_period_str = ""
    cadence = ""
    if report_type == 1:
        cadence = "hàng ngày"
        time_period_str = f"năm {report_year}"
    elif report_type == 2:
        cadence = "hàng tháng"
        report_month = kwargs.get("report_month")
        time_period_str = f"cho tháng {report_month} năm {report_year}"
    elif report_type == 3:
        cadence = "hàng quý"
        report_quarter = kwargs.get("report_quarter")
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports")
        if isinstance(report_quarter, str):
            report_quarter = int(report_quarter)

        match report_quarter:
            case 6:
                time_period_str = f"cho 6 tháng đầu năm {report_year}"
            case 9:
                time_period_str = f"cho 9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_period_str = f"cho quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    elif report_type == 4:
        cadence = "hàng năm"
        time_period_str = f"cho năm {report_year}"
    else:
        raise ValueError(f"Invalid report_type: {report_type}")

    # Prepare location and industry strings
    location_str = "của Việt Nam " if location_code == "VN" else ""
    industry_str = f"cho ngành {industry_code} " if industry_code else ""

    # Assemble the final description
    description = (
        f"{norm_name} {industry_str}{location_str}{time_period_str} là {value_str}. "
        f"Dữ liệu này là một phần của chỉ số {norm_type_name} và được cập nhật {cadence}."
    )

    return " ".join(description.split())


def build_context_70(**kwargs):
    """
    Creates a natural language description in Vietnamese for consumer price index data.
    """
    # Baked-in variables as per requirements
    norm_name = "Thuốc và dịch vụ y tế"
    norm_type_name = "Chỉ số giá tiêu dùng"

    # Retrieve variables from the kwargs dictionary
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    report_month = kwargs.get("report_month")
    report_quarter = kwargs.get("report_quarter")
    industry_codes = kwargs.get("industry_codes")

    # Rule: Handle cases with no unit code
    if unit_code is None or unit_code == "":
        return "Chỉ số này không thể sử dụng được do thiếu mã đơn vị."

    # Map report_type to Vietnamese cadence string
    cadence_map = {1: "hàng ngày", 2: "hàng tháng",
                   3: "hàng quý", 4: "hàng năm"}
    cadence_vn = cadence_map.get(report_type)
    if not cadence_vn:
        raise ValueError(f"Invalid report_type: {report_type}")

    # Dynamically build the time period string based on cadence
    time_period_str = ""
    if report_type == 1:  # daily
        report_day = kwargs.get("report_day")
        time_period_str = f"vào ngày {report_day} tháng {report_month} năm {report_year}"
    elif report_type == 2:  # monthly
        time_period_str = f"vào tháng {report_month} năm {report_year}"
    elif report_type == 3:  # quarterly
        if isinstance(report_quarter, str):
            report_quarter = int(report_quarter)

        match report_quarter:
            case 6:
                time_period_str = f"trong 6 tháng đầu năm {report_year}"
            case 9:
                time_period_str = f"trong 9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_period_str = f"vào Quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    elif report_type == 4:  # yearly
        time_period_str = f"vào năm {report_year}"

    # Build the industry string if industry_codes are provided
    industry_map = {"health_care": "ngành chăm sóc sức khỏe"}
    industry_str = ""
    if industry_codes and isinstance(industry_codes, set):
        code = next(iter(industry_codes), None)
        if code in industry_map:
            industry_str = f"của {industry_map[code]} "

    # Rule: Handle NULL value case
    if norm_value is None:
        return f"Giá trị cho {norm_type_name} {norm_name} {industry_str}{time_period_str} chưa được xác định."

    # Build the verb phrase based on the value (positive, negative, or zero)
    if norm_value > 0:
        verb_phrase = f"đã tăng {norm_value}{unit_code}"
    elif norm_value < 0:
        verb_phrase = f"đã giảm {abs(norm_value)}{unit_code}"
    else:
        verb_phrase = "không thay đổi"

    # Assemble the final description
    description = (
        f"{norm_type_name} {cadence_vn} cho {norm_name} {industry_str}"
        f"{verb_phrase} {time_period_str}."
    ).replace("  ", " ")  # Clean up potential double spaces

    return description


def build_context_71(**kwargs):
    """
    Generates a natural language description for the Consumer Price Index (CPI) for the Transportation group.

    Args:
        **kwargs: A dictionary of metric-related attributes.
            - norm_value (float, optional): The value of the metric.
            - unit_code (str, optional): The unit of the metric.
            - report_type (int): The reporting frequency (1: daily, 2: monthly, 3: quarterly, 4: yearly).
            - report_year (int): The reporting year.
            - report_month (int, optional): The reporting month.
            - report_quarter (int, optional): The reporting quarter (1, 2, 3, 4, or cumulative 6, 9).
            - industry_code (str, optional): The industry code.

    Returns:
        str: A Vietnamese natural language description of the metric.
    """
    # Baked-in variables
    norm_name = "Giao thông"
    norm_type_name = "Chỉ số giá tiêu dùng"

    # Retrieve variables from kwargs
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    industry_code = kwargs.get("industry_code")

    # Handle NULL value case
    if norm_value is None:
        return f"{norm_type_name} (CPI) nhóm {norm_name}: giá trị tại thời điểm báo cáo chưa xác định."

    # Handle empty unit_code case
    if not unit_code:  # This covers unit_code is None or unit_code == ""
        return "Số liệu này không thể sử dụng do thiếu mã đơn vị."

    # Determine cadence and time period string
    cadence_map = {1: "hàng ngày", 2: "hàng tháng",
                   3: "hàng quý", 4: "hàng năm"}
    if report_type not in cadence_map:
        raise ValueError(f"Invalid report_type: {report_type}")
    cadence_str = cadence_map[report_type]

    time_str = ""
    if report_type == 2:  # Monthly
        report_month = kwargs.get("report_month")
        time_str = f"vào tháng {report_month} năm {report_year}"
    elif report_type == 4:  # Yearly
        time_str = f"vào năm {report_year}"
    elif report_type == 1:  # Daily
        report_day = kwargs.get("report_day")
        report_month = kwargs.get("report_month")
        time_str = f"vào ngày {report_day} tháng {report_month} năm {report_year}"
    elif report_type == 3:  # Quarterly
        report_quarter = kwargs.get("report_quarter")
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports")
        if isinstance(report_quarter, str):
            try:
                report_quarter = int(report_quarter)
            except (ValueError, TypeError):
                raise ValueError(
                    f"Invalid report_quarter format: {report_quarter}")

        match report_quarter:
            case 6:
                time_str = f"lũy kế 6 tháng đầu năm {report_year}"
            case 9:
                time_str = f"lũy kế 9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_str = f"vào quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")

    # Build the value description part
    # Use comma for decimal separator as is standard in Vietnamese
    formatted_value = str(abs(norm_value)).replace('.', ',') + unit_code

    if norm_value > 0:
        value_desc = f"tăng {formatted_value}"
    elif norm_value < 0:
        value_desc = f"giảm {formatted_value}"
    else:  # norm_value == 0
        value_desc = "không thay đổi"

    # Incorporate industry code if present
    industry_str = f" (ngành {industry_code})" if industry_code else ""

    # Assemble the final description
    description = (
        f"{norm_type_name} (CPI) nhóm {norm_name}{industry_str} {value_desc} "
        f"{time_str}. Các chỉ số này được cập nhật {cadence_str}."
    )

    return description


def build_context_72(**kwargs):
    """
    Creates a Vietnamese natural language description for the Consumer Price Index 
    of the Post and Telecommunications group.
    """
    # Baked-in variables
    norm_name = "Bưu chính viễn thông"
    norm_type_name = "Chỉ số giá tiêu dùng"

    # Retrieve variables from kwargs
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    report_month = kwargs.get("report_month")
    report_quarter = kwargs.get("report_quarter")

    # Check for unit_code presence
    if unit_code is None or unit_code == "":
        return "Chỉ số không thể sử dụng do thiếu mã đơn vị."

    # Determine cadence and time period string
    cadence_str = ""
    time_period = ""

    if report_type == 1:
        cadence_str = "hàng ngày"
        report_day = kwargs.get("report_day")
        time_period = f"vào ngày {report_day}/{report_month} năm {report_year}"
    elif report_type == 2:
        cadence_str = "hàng tháng"
        time_period = f"trong tháng {report_month} năm {report_year}"
    elif report_type == 3:
        cadence_str = "hàng quý"
        if isinstance(report_quarter, str):
            report_quarter = int(report_quarter)
        match report_quarter:
            case 6:
                time_period = f"trong 6 tháng đầu năm {report_year}"
            case 9:
                time_period = f"trong 9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_period = f"trong quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    elif report_type == 4:
        cadence_str = "hàng năm"
        time_period = f"trong năm {report_year}"
    else:
        raise ValueError(f"Invalid report_type: {report_type}")

    # Assemble description based on norm_value
    full_metric_name = f"{norm_type_name} (CPI) của nhóm hàng {norm_name}"

    if norm_value is None:
        description = (
            f"Giá trị {full_metric_name.lower()} {time_period} là không xác định."
        )
    else:
        # Format number to use comma as decimal separator for Vietnamese
        formatted_value = str(abs(norm_value)).replace('.', ',')

        if norm_value > 0:
            verb_phrase = f"tăng {formatted_value}{unit_code}"
        elif norm_value < 0:
            verb_phrase = f"giảm {formatted_value}{unit_code}"
        else:  # norm_value == 0
            verb_phrase = "không đổi"

        description = f"{full_metric_name} {verb_phrase} {time_period}."

    # Add cadence information
    final_description = f"{description} Số liệu được cập nhật {cadence_str}."

    return final_description


def build_context_73(**kwargs):
    """
    Creates a natural language description in Vietnamese for consumer price index changes for education.
    """
    # Baked-in variables
    norm_name = "Giáo dục"
    norm_type_name = "Chỉ số giá tiêu dùng"

    # Retrieve variables from kwargs
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    industry_code = kwargs.get("industry_code")

    # Check for unit_code presence
    if not unit_code:
        return "Chỉ số này không thể sử dụng do thiếu mã đơn vị."

    # Determine cadence and period string based on report_type
    cadence_map = {
        2: "hàng tháng",
        3: "hàng quý",
        4: "hàng năm"
    }
    # Note: report_type=1 (daily) is not handled as per prompt, but can be added.
    cadence = cadence_map.get(report_type, "")

    period_str = ""
    if report_type == 2:  # monthly
        report_month = kwargs.get("report_month")
        period_str = f"tháng {report_month} năm {report_year}"
    elif report_type == 3:  # quarterly
        report_quarter = kwargs.get("report_quarter")
        if isinstance(report_quarter, str):
            report_quarter = int(report_quarter)

        match report_quarter:
            case 6:
                period_str = f"6 tháng đầu năm {report_year}"
            case 9:
                period_str = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                period_str = f"quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    elif report_type == 4:  # yearly
        period_str = f"năm {report_year}"

    # Handle NULL norm_value
    if norm_value is None:
        return (f"{norm_type_name} cho {norm_name} trong {period_str} "
                f"có giá trị không xác định. Dữ liệu được cập nhật {cadence}.")

    # Format the value description
    if norm_value > 0:
        value_desc = f"tăng {norm_value}{unit_code}"
    elif norm_value < 0:
        value_desc = f"giảm {abs(norm_value)}{unit_code}"
    else:  # norm_value == 0
        value_desc = "không đổi"

    # Incorporate industry code if present
    industry_str = f" trong ngành {industry_code}" if industry_code else ""

    # Assemble the final description
    description = (
        f"{norm_type_name} cho {norm_name}{industry_str} trong {period_str} {value_desc}. "
        f"Dữ liệu được cập nhật {cadence}."
    )

    return description


def build_context_74(**kwargs):
    """
    Creates a natural language description in Vietnamese for consumer price index data.
    """
    # Baked-in variables
    norm_name = "Văn hóa, giải trí và du lịch"
    norm_type_name = "Chỉ số giá tiêu dùng"

    # Retrieve variables from kwargs
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    report_month = kwargs.get("report_month")
    report_quarter = kwargs.get("report_quarter")
    industry_code = kwargs.get("industry_code")

    # Handle cases where the unit_code is missing
    if unit_code is None or unit_code == "":
        return "Số liệu này không thể sử dụng được do thiếu mã đơn vị."

    # Handle cases where the value is NULL
    if norm_value is None:
        return f"Giá trị của {norm_type_name.lower()} nhóm {norm_name.lower()} không xác định."

    # Determine the change description based on the value
    if norm_value > 0:
        change_str = f"tăng {abs(norm_value)}{unit_code}"
    elif norm_value < 0:
        change_str = f"giảm {abs(norm_value)}{unit_code}"
    else:
        change_str = "không thay đổi"

    # Determine the time period and cadence based on report_type
    time_period_str = ""
    cadence = ""

    if report_type == 1:  # Daily
        report_day = kwargs.get("report_day")
        time_period_str = f"Ngày {report_day} tháng {report_month} năm {report_year}"
        cadence = "hàng ngày"
    elif report_type == 2:  # Monthly
        time_period_str = f"Tháng {report_month} năm {report_year}"
        cadence = "hàng tháng"
    elif report_type == 3:  # Quarterly
        cadence = "hàng quý"
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports")
        if isinstance(report_quarter, str):
            report_quarter = int(report_quarter)

        match report_quarter:
            case 6:
                time_period_str = f"6 tháng đầu năm {report_year}"
            case 9:
                time_period_str = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_period_str = f"Quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    elif report_type == 4:  # Yearly
        time_period_str = f"Năm {report_year}"
        cadence = "hàng năm"
    else:
        raise ValueError(f"Invalid report_type: {report_type}")

    # Incorporate industry code if present
    industry_str = f" trong ngành {industry_code}" if industry_code else ""

    # Assemble the final description
    description = (
        f"{time_period_str}, {norm_type_name.lower()} (CPI) nhóm {norm_name.lower()}{industry_str} "
        f"{change_str}. Dữ liệu được cập nhật {cadence}."
    )

    return description[0].upper() + description[1:]


def build_context_75(**kwargs):
    # Baked-in variables
    norm_name = "Đồ dùng và dịch vụ khác"
    norm_type_name = "Chỉ số giá tiêu dùng"

    # Retrieve variables from kwargs
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    industry_code = kwargs.get("industry_code")

    # Rule: Check for unusable metric
    if unit_code is None or unit_code == "":
        return "Chỉ số này không thể sử dụng do thiếu mã đơn vị."

    # Rule: Handle NULL value
    if norm_value is None:
        return f"Giá trị cho {norm_type_name} ({norm_name}) trong năm {report_year} không xác định."

    # Determine verb based on value
    if norm_value > 0:
        verb = "tăng"
        value_str = f"{norm_value}{unit_code}"
    elif norm_value < 0:
        verb = "giảm"
        value_str = f"{abs(norm_value)}{unit_code}"
    else:
        verb = "không đổi"
        value_str = ""

    # Determine cadence and timeframe
    time_str = ""
    cadence_text = ""
    if report_type == 1:
        report_day = kwargs.get("report_day")
        report_month = kwargs.get("report_month")
        cadence_text = "hàng ngày"
        time_str = f"vào ngày {report_day}/{report_month}/{report_year}"
    elif report_type == 2:
        report_month = kwargs.get("report_month")
        cadence_text = "hàng tháng"
        time_str = f"vào tháng {report_month} năm {report_year}"
    elif report_type == 3:
        report_quarter = kwargs.get("report_quarter")
        if isinstance(report_quarter, str):
            report_quarter = int(report_quarter)

        cadence_text = "hàng quý"
        match report_quarter:
            case 6:
                time_str = f"trong 6 tháng đầu năm {report_year}"
            case 9:
                time_str = f"trong 9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_str = f"vào quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    elif report_type == 4:
        cadence_text = "hàng năm"
        time_str = f"trong năm {report_year}"

    # Incorporate industry code if present
    industry_str = f" cho ngành {industry_code}" if industry_code else ""

    # Assemble the final description
    parts = [
        f"{norm_type_name} cho {norm_name}{industry_str}",
        verb,
        value_str,
        time_str.strip()
    ]
    # Filter out empty parts (for value=0 case) and join
    description = " ".join(part for part in parts if part)

    return f"{description.capitalize()}. Dữ liệu được cập nhật {cadence_text}."


def build_context_76(**kwargs):
    """
    Creates a natural language description in Vietnamese for consumer price index data.
    """
    # Baked-in norm information
    norm_name = "Chỉ số giá tiêu dùng"

    # Retrieve variables from the keyword arguments
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    industry_code = kwargs.get("industry_code")

    # Handle unusable metric case where unit_code is missing
    if unit_code is None or unit_code == "":
        return "Chỉ số này không thể sử dụng do thiếu mã đơn vị."

    # Determine cadence string based on report_type
    cadence_map = {1: "hàng ngày", 2: "hàng tháng",
                   3: "hàng quý", 4: "hàng năm"}
    cadence_str = cadence_map.get(report_type, "")

    # Determine the time period string based on the report type
    time_period_str = ""
    if report_type == 1:  # Daily
        report_day = kwargs.get("report_day")
        report_month = kwargs.get("report_month")
        time_period_str = f"ngày {report_day} tháng {report_month} năm {report_year}"
    elif report_type == 2:  # Monthly
        report_month = kwargs.get("report_month")
        time_period_str = f"tháng {report_month} năm {report_year}"
    elif report_type == 3:  # Quarterly
        report_quarter = kwargs.get("report_quarter")
        if isinstance(report_quarter, str):
            try:
                report_quarter = int(report_quarter)
            except (ValueError, TypeError):
                raise ValueError(
                    f"Invalid report_quarter format: {report_quarter}")

        match report_quarter:
            case 6:
                time_period_str = f"6 tháng đầu năm {report_year}"
            case 9:
                time_period_str = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_period_str = f"Quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    elif report_type == 4:  # Yearly
        time_period_str = f"năm {report_year}"

    # Build the name part, including industry if available
    name_part = f"{norm_name} cho ngành {industry_code}" if industry_code else norm_name

    # Build the value part
    if norm_value is None:
        value_str = "có giá trị chưa xác định"
    else:
        # Format the value for Vietnamese locale (comma decimal separator)
        formatted_value = str(abs(norm_value)).replace('.', ',')

        if norm_value > 0:
            value_str = f"tăng {formatted_value}{unit_code}"
        elif norm_value < 0:
            value_str = f"giảm {formatted_value}{unit_code}"
        else:  # norm_value is 0
            value_str = "không đổi"

    # Assemble the final description
    description = f"{name_part} {time_period_str} {value_str}. Dữ liệu được cập nhật {cadence_str}."

    return description


def build_context_77(**kwargs):
    """
    Creates a natural language description for FDI registration metrics.
    """
    # Baked-in norm name and type name
    norm_name = "Đăng ký"
    norm_type_name = "Đầu tư trực tiếp nước ngoài"
    metric_name = f"Vốn {norm_type_name.lower()} (FDI) {norm_name.lower()}"

    # Retrieve variables from kwargs
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    industry_code = kwargs.get("industry_code")

    # Handle NULL value case
    if norm_value is None:
        return f"{metric_name.capitalize()} có giá trị không xác định."

    # Handle missing unit_code case
    if unit_code is None or unit_code == "":
        return "Chỉ số này không thể sử dụng do thiếu mã đơn vị."

    # Determine cadence and time period based on report_type
    cadence_map = {
        1: "hàng ngày",
        2: "hàng tháng",
        3: "hàng quý",
        4: "hàng năm"
    }
    cadence = cadence_map.get(report_type)
    time_period_str = ""

    if report_type == 1:
        report_day = kwargs.get("report_day")
        report_month = kwargs.get("report_month")
        time_period_str = f"ngày {report_day} tháng {report_month} năm {report_year}"
    elif report_type == 2:
        report_month = kwargs.get("report_month")
        time_period_str = f"trong tháng {report_month} năm {report_year}"
    elif report_type == 3:
        report_quarter = kwargs.get("report_quarter")
        if isinstance(report_quarter, str):
            report_quarter = int(report_quarter)

        match report_quarter:
            case 6:
                time_period_str = f"trong 6 tháng đầu năm {report_year}"
            case 9:
                time_period_str = f"trong 9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_period_str = f"trong quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    elif report_type == 4:
        time_period_str = f"trong năm {report_year}"

    # Format the value for Vietnamese locale (comma as decimal separator)
    value_str = f"{norm_value:g}".replace('.', ',')

    # Incorporate industry code if present
    industry_str = f" cho ngành {industry_code}" if industry_code else ""

    # Assemble the final description
    description = (
        f"{metric_name.capitalize()}{industry_str} {time_period_str} "
        f"là {value_str} {unit_code}. "
        f"Dữ liệu được cập nhật {cadence}."
    )

    return description


def build_context_78(**kwargs):
    """
    Generates a natural language description for retail sales metrics.
    """
    # Baked-in norm names
    norm_name = "Thương nghiệp"
    norm_type_name = "Doanh số bán lẻ"

    # Retrieve variables from kwargs
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    report_month = kwargs.get("report_month")
    report_quarter = kwargs.get("report_quarter")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    industry_code = kwargs.get("industry_code")

    # Handle missing unit_code
    if unit_code is None or unit_code == "":
        return "Chỉ số này không dùng được do thiếu mã đơn vị."

    # Determine cadence from report_type
    cadence_map = {
        1: ("daily", "hàng ngày"),
        2: ("monthly", "hàng tháng"),
        3: ("quarterly", "hàng quý"),
        4: ("yearly", "hàng năm"),
    }
    if report_type not in cadence_map:
        raise ValueError(f"Invalid report_type: {report_type}")

    cadence, cadence_desc = cadence_map[report_type]

    # Build the time period string based on cadence
    time_period = ""
    if cadence == "monthly":
        time_period = f"tháng {report_month} năm {report_year}"
    elif cadence == "yearly":
        time_period = f"năm {report_year}"
    elif cadence == "quarterly":
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports.")
        if isinstance(report_quarter, str):
            report_quarter = int(report_quarter)

        match report_quarter:
            case 6:
                time_period = f"6 tháng đầu năm {report_year}"
            case 9:
                time_period = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_period = f"quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")

    # Optional industry string
    industry_str = f" cho ngành {industry_code}" if industry_code else ""

    # Cadence information sentence
    cadence_info = f"Dữ liệu được cập nhật {cadence_desc}."

    # Main description sentence
    description = ""
    if norm_value is None:
        description = f"Giá trị cho {norm_type_name.lower()}{industry_str} trong {time_period} không được ghi nhận."
    else:
        # Format number with dot as thousand separator
        formatted_value = f"{norm_value:,.0f}".replace(",", ".")
        # Use appropriate verb based on value
        verb = "đạt" if norm_value >= 0 else "là"
        value_str = f"{verb} {formatted_value} {unit_code}"
        description = f"{norm_type_name}{industry_str} {time_period} {value_str}."

    return f"{description} {cadence_info}"


def build_context_79(**kwargs):
    """
    Creates a natural language description in Vietnamese for hotel and restaurant retail sales.
    """
    # Baked-in variables as per requirements
    norm_name = "Khách sạn nhà hàng"
    norm_type_name = "Doanh số bán lẻ"

    # Combine names for a more natural sentence structure
    full_metric_name = f"{norm_type_name} của {norm_name.lower()}"

    # Extract data from kwargs
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    industry_codes = kwargs.get("industry_codes")

    # Handle cases with no unit_code
    if unit_code is None or unit_code == "":
        return "Số liệu này không thể sử dụng được do thiếu mã đơn vị."

    time_period_str = ""
    cadence_str = ""

    # Determine time period and cadence based on report_type
    if report_type == 1:
        report_day = kwargs.get("report_day")
        report_month = kwargs.get("report_month")
        time_period_str = f"Vào ngày {report_day}/{report_month} năm {report_year}"
        cadence_str = "Dữ liệu được cập nhật hàng ngày."
    elif report_type == 2:
        report_month = kwargs.get("report_month")
        time_period_str = f"Vào tháng {report_month} năm {report_year}"
        cadence_str = "Dữ liệu được cập nhật hàng tháng."
    elif report_type == 3:
        cadence_str = "Dữ liệu được cập nhật hàng quý."
        report_quarter = kwargs.get("report_quarter")

        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports (type 3).")

        # Handle string-based quarter values
        if isinstance(report_quarter, str):
            try:
                report_quarter = int(report_quarter)
            except (ValueError, TypeError):
                raise ValueError(
                    f"Invalid report_quarter string: {report_quarter}")

        match report_quarter:
            case 6:
                time_period_str = f"Trong 6 tháng đầu năm {report_year}"
            case 9:
                time_period_str = f"Trong 9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_period_str = f"Trong Quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    elif report_type == 4:
        time_period_str = f"Trong năm {report_year}"
        cadence_str = "Dữ liệu được cập nhật hàng năm."
    else:
        raise ValueError(f"Invalid report_type: {report_type}")

    # Handle industry code if present
    industry_str = ""
    industry_map = {"travel_leisure": "trong ngành du lịch và giải trí"}
    if industry_codes and "travel_leisure" in industry_codes:
        industry_str = f" {industry_map['travel_leisure']}"

    # Handle the metric value (NULL or number)
    if norm_value is None:
        value_str = "có giá trị không xác định"
    else:
        # Format number for Vietnamese locale (e.g., 1.234.567,89)
        formatted_value = "{:,.2f}".format(norm_value).replace(
            ",", "v").replace(".", ",").replace("v", ".")
        value_str = f"đạt {formatted_value} {unit_code}"

    # Assemble the final description
    description = f"{time_period_str}, {full_metric_name}{industry_str} {value_str}. {cadence_str}"

    return description


def build_context_8(**kwargs):
    """
    Creates a natural language description in Vietnamese for state budget metrics.
    """
    # Baked-in norm name and type name
    norm_name = "Chi viện trợ (dự toán)"
    norm_type_name = "Cân đối Ngân sách Nhà nước"

    # Retrieve variables from kwargs
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    report_quarter = kwargs.get("report_quarter")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    location_code = kwargs.get("location_code")
    industry_code = kwargs.get("industry_code")

    # Check for unit_code presence
    if unit_code is None or unit_code == "":
        return "Chỉ số này không thể sử dụng được do thiếu mã đơn vị."

    # Determine cadence and time period
    cadence_map = {1: "hàng ngày", 2: "hàng tháng",
                   3: "hàng quý", 4: "hàng năm"}
    cadence_text = cadence_map.get(report_type, "")

    time_period_str = ""
    if report_type == 4:  # Yearly
        time_period_str = f"năm {report_year}"
    elif report_type == 3:  # Quarterly
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports")
        if isinstance(report_quarter, str):
            report_quarter = int(report_quarter)

        match report_quarter:
            case 6:
                time_period_str = f"6 tháng đầu năm {report_year}"
            case 9:
                time_period_str = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_period_str = f"quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    # Other cadences can be added here if needed

    # Handle value formatting
    if norm_value is None:
        value_str = "chưa có số liệu"
    else:
        # Convert to Tỷ VNĐ as per instruction
        value_in_billions = norm_value / 1_000_000_000
        # Format for Vietnamese standard (e.g., 2.200)
        formatted_num = f"{value_in_billions:,.0f}".replace(",", ".")
        value_str = f"{formatted_num} tỷ VNĐ"

    # Build the description sentence
    location_name = "Việt Nam" if location_code == "VN" else location_code

    description = f"{norm_name} thuộc {norm_type_name} của {location_name}"

    if industry_code:
        description += f" cho ngành {industry_code}"

    description += f" cho {time_period_str} là {value_str}."
    description += f" Các chỉ số này được cập nhật {cadence_text}."

    return description


def build_context_80(**kwargs):
    # Baked-in variables
    norm_name = "Du lịch"
    norm_type_name = "Doanh số bán lẻ"

    # Retrieve variables from kwargs
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    report_quarter = kwargs.get("report_quarter")
    report_month = kwargs.get("report_month")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    industry_code = kwargs.get("industry_code")

    # Rule: Handle missing unit_code
    if not unit_code:
        return "Chỉ số này không dùng được do thiếu mã đơn vị."

    # Combine norm names
    full_norm_name = f"{norm_type_name} {norm_name.lower()}"

    # Add industry code if present
    if industry_code:
        full_norm_name += f" (ngành {industry_code})"

    # Determine cadence and time period
    cadence = ""
    time_period = ""

    if report_type == 1:  # Daily - not in spec, but good to handle
        cadence = "hàng ngày"
        report_day = kwargs.get("report_day")
        time_period = f"ngày {report_day} tháng {report_month} năm {report_year}"
    elif report_type == 2:  # Monthly
        cadence = "hàng tháng"
        time_period = f"tháng {report_month} năm {report_year}"
    elif report_type == 3:  # Quarterly
        cadence = "hàng quý"
        if isinstance(report_quarter, str):
            try:
                report_quarter = int(report_quarter)
            except (ValueError, TypeError):
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
        match report_quarter:
            case 6:
                time_period = f"6 tháng đầu năm {report_year}"
            case 9:
                time_period = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_period = f"quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    elif report_type == 4:  # Yearly
        cadence = "hàng năm"
        time_period = f"năm {report_year}"

    # Handle NULL norm_value
    if norm_value is None:
        return f"{full_norm_name.capitalize()} {time_period} chưa có dữ liệu. Dữ liệu được cập nhật {cadence}."

    # Format value and build final sentence
    verb = "đạt" if norm_value > 0 else "là"
    formatted_value = f"{norm_value:,.2f}".replace(
        ",", "X").replace(".", ",").replace("X", ".")

    description = (
        f"{full_norm_name.capitalize()} {time_period} {verb} {formatted_value} {unit_code}. "
        f"Dữ liệu được cập nhật {cadence}."
    )

    return description


def build_context_81(**kwargs):
    """
    Creates a natural language description in Vietnamese for retail sales metrics.
    """
    # --- Static variables baked into the code ---
    norm_name = "Dịch vụ"
    norm_type_name = "Doanh số bán lẻ"

    # --- Retrieve variables from kwargs ---
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    industry_code = kwargs.get("industry_code")

    # --- Handle NULL or missing values ---
    if norm_value is None:
        return "Giá trị chỉ số không xác định."

    if not unit_code:  # This handles None or ""
        return "Chỉ số này không thể sử dụng do thiếu mã đơn vị."

    # --- Determine cadence and time period string ---
    time_period_str = ""
    cadence_str = ""

    cadence_map = {
        1: "hàng ngày",
        2: "hàng tháng",
        3: "hàng quý",
        4: "hàng năm"
    }

    try:
        # Ensure report_type is an integer for dictionary lookup
        report_type = int(report_type)
        cadence_str = f"Dữ liệu được cập nhật {cadence_map[report_type]}."
    except (ValueError, KeyError, TypeError):
        raise ValueError(f"Invalid or missing report_type: {report_type}")

    if report_type == 1:
        time_period_str = f"Vào ngày {kwargs.get('report_day')} tháng {kwargs.get('report_month')} năm {report_year}"
    elif report_type == 2:
        time_period_str = f"Vào tháng {kwargs.get('report_month')} năm {report_year}"
    elif report_type == 3:
        report_quarter = kwargs.get("report_quarter")
        if isinstance(report_quarter, str):
            report_quarter = int(report_quarter)

        match report_quarter:
            case 6:
                time_period_str = f"Trong 6 tháng đầu năm {report_year}"
            case 9:
                time_period_str = f"Trong 9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_period_str = f"Vào quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    elif report_type == 4:
        time_period_str = f"Vào năm {report_year}"

    # --- Format value for Vietnamese locale ---
    # Swaps ',' and '.' for number formatting, e.g., 12345.67 -> 12.345,67
    value_str = f"{norm_value:,.2f}".replace(
        ",", "X").replace(".", ",").replace("X", ".")

    # --- Build the final description ---
    metric_full_name = f"{norm_type_name} {norm_name}".lower()
    industry_phrase = f" của ngành {industry_code}" if industry_code else ""

    description = (
        f"{time_period_str}, {metric_full_name}{industry_phrase} "
        f"đạt {value_str} {unit_code}. {cadence_str}"
    )

    return description.strip()


def build_context_82(**kwargs):
    """
    Creates a natural language description for retail sales metrics.
    """
    # Baked-in norm names
    norm_name = "Tổng"
    norm_type_name = "Doanh số bán lẻ"

    # Get values from kwargs
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    industry_codes = kwargs.get("industry_codes")

    # Rule: Check for unit_code, return disclaimer if missing
    if unit_code is None or unit_code == "":
        return "Số liệu này không thể sử dụng do thiếu mã đơn vị."

    # Determine cadence and period based on report_type
    cadence_str = ""
    period_str = ""

    if report_type == 1:
        cadence_str = "hàng ngày"
        period_str = f"ngày {kwargs.get('report_day')} tháng {kwargs.get('report_month')} năm {report_year}"
    elif report_type == 2:
        cadence_str = "hàng tháng"
        period_str = f"tháng {kwargs.get('report_month')} năm {report_year}"
    elif report_type == 3:
        cadence_str = "hàng quý"
        report_quarter = kwargs.get("report_quarter")
        if isinstance(report_quarter, str):
            report_quarter = int(report_quarter)

        match report_quarter:
            case 6:
                period_str = f"6 tháng đầu năm {report_year}"
            case 9:
                period_str = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                period_str = f"quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    elif report_type == 4:
        cadence_str = "hàng năm"
        period_str = f"năm {report_year}"

    # Incorporate industry code if present
    industry_str = ""
    if industry_codes and 'retail' in industry_codes:
        industry_str = " của ngành bán lẻ"

    # Full metric name combines norm_name and norm_type_name
    metric_name = f"{norm_name} {norm_type_name.lower()}"

    # Handle NULL norm_value
    if norm_value is None:
        return f"Giá trị cho {metric_name}{industry_str} trong {period_str} không xác định. Số liệu được cập nhật {cadence_str}."

    # Format value for Vietnamese locale (e.g., 1.234,56)
    formatted_value = f"{norm_value:,.2f}".replace(
        ",", "X").replace(".", ",").replace("X", ".")

    # Construct the final description
    description = f"{metric_name}{industry_str} trong {period_str} là {formatted_value} {unit_code}. Số liệu được cập nhật {cadence_str}."

    return description


def build_context_83(**kwargs):
    """
    Creates a natural language description for the interbank exchange rate metric.
    """
    from datetime import datetime

    # Baked-in variables
    norm_name = "Lãi suất hối đoái liên ngân hàng"
    norm_type_name = "Lãi suất hối đoái"

    # Retrieve variables from kwargs
    report_type = kwargs.get("report_type")
    report_date_str = kwargs.get("report_date")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    industry_codes = kwargs.get("industry_codes")
    report_quarter = kwargs.get("report_quarter")

    # Rule: Check for unusable metric due to lack of unit_code
    if unit_code is None or unit_code == "":
        return "Số liệu này không thể sử dụng do thiếu mã đơn vị."

    # Process cadence and period string
    cadence_str = ""
    period_str = ""

    # Safely get year from report_date
    year = "không xác định"
    if report_date_str:
        try:
            year = datetime.strptime(report_date_str, "%Y-%m-%d").year
        except (ValueError, TypeError):
            pass  # Keep year as "không xác định"

    if report_type == 1:
        cadence_str = "hàng ngày"
        date_obj = datetime.strptime(report_date_str, "%Y-%m-%d")
        period_str = f"vào ngày {date_obj.strftime('%d/%m/%Y')}"
    elif report_type == 2:
        cadence_str = "hàng tháng"
        date_obj = datetime.strptime(report_date_str, "%Y-%m-%d")
        period_str = f"trong tháng {date_obj.month}/{date_obj.year}"
    elif report_type == 3:
        cadence_str = "hàng quý"
        if report_quarter is None:
            period_str = f"trong một quý không xác định của năm {year}"
        else:
            if isinstance(report_quarter, str):
                try:
                    report_quarter = int(report_quarter)
                except ValueError:
                    raise ValueError(
                        f"Invalid report_quarter string: {report_quarter}")

            quarter_desc = ""
            match report_quarter:
                case 6:
                    quarter_desc = f"6 tháng đầu năm {year}"
                case 9:
                    quarter_desc = f"9 tháng đầu năm {year}"
                case 1 | 2 | 3 | 4:
                    quarter_desc = f"Quý {report_quarter} năm {year}"
                case _:
                    raise ValueError(
                        f"Invalid report_quarter: {report_quarter}")
            period_str = f"trong {quarter_desc}"
    elif report_type == 4:
        cadence_str = "hàng năm"
        period_str = f"trong năm {year}"

    # Process industry string
    industry_str = ""
    if industry_codes and "banks" in industry_codes:
        industry_str = "của ngành ngân hàng "

    # Assemble the final description
    # Handle NULL norm_value case
    if norm_value is None:
        return (f"{period_str.capitalize()}, {norm_name} {industry_str}có giá trị không xác định. "
                f"Số liệu này được cập nhật {cadence_str}.")

    # Handle numeric norm_value cases
    value_str = f"{norm_value:,.2f}".rstrip('0').rstrip(
        '.') if isinstance(norm_value, (int, float)) else norm_value
    return (f"{period_str.capitalize()}, {norm_name} {industry_str}là {value_str} {unit_code}. "
            f"Số liệu này được cập nhật {cadence_str}.")


def build_context_84(**kwargs):
    """
    Creates a natural language description for the central exchange rate metric.
    """
    # Baked-in variables as required
    norm_name = "Tỷ giá trung tâm (từ 04/01/2016)"
    norm_type_name = "Lãi suất hối đoái"

    # Retrieve variables from kwargs
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    industry_code = kwargs.get("industry_code")

    # Handle NULL value case
    if norm_value is None:
        return f"Giá trị của chỉ số {norm_name} không được ghi nhận."

    # Handle missing unit_code case
    if not unit_code:  # This covers both None and ""
        return "Chỉ số này không thể sử dụng do thiếu mã đơn vị."

    # Format the numeric value for Vietnamese locale
    formatted_value = f"{norm_value:,.0f}".replace(",", ".")

    # Determine cadence and construct the time-specific phrase
    time_phrase = ""
    cadence_str = ""

    if report_type == 1:  # Daily
        report_day = kwargs.get("report_day")
        report_month = kwargs.get("report_month")
        time_phrase = f"Vào ngày {report_day} tháng {report_month} năm {report_year}"
        cadence_str = "hàng ngày"
    elif report_type == 2:  # Monthly
        report_month = kwargs.get("report_month")
        time_phrase = f"Vào tháng {report_month} năm {report_year}"
        cadence_str = "hàng tháng"
    elif report_type == 3:  # Quarterly
        report_quarter = kwargs.get("report_quarter")
        if isinstance(report_quarter, str):
            try:
                report_quarter = int(report_quarter)
            except (ValueError, TypeError):
                raise ValueError(f"Invalid report_quarter: {report_quarter}")

        cadence_str = "hàng quý"
        match report_quarter:
            case 6:
                time_phrase = f"Trong 6 tháng đầu năm {report_year}"
            case 9:
                time_phrase = f"Trong 9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_phrase = f"Vào quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    elif report_type == 4:  # Yearly
        time_phrase = f"Trong năm {report_year}"
        cadence_str = "hàng năm"
    else:
        # Fallback for unknown report_type
        return f"Không thể tạo mô tả do loại báo cáo không hợp lệ."

    # Incorporate industry_code if present
    industry_phrase = f" trong ngành {industry_code}" if industry_code else ""

    # Assemble the final description
    # Using .lower() on norm_name for more natural sentence flow
    description = (
        f"{time_phrase}, {norm_name.lower()}{industry_phrase} là {formatted_value} {unit_code}. "
        f"Số liệu này được cập nhật {cadence_str}."
    )

    return description


def build_context_85(**kwargs):
    """
    Generates a Vietnamese natural language description for the overnight interbank rate metric.
    """
    import datetime

    # Baked-in variables as required
    norm_name = "Lãi suất ngân hàng qua đêm"
    norm_type_name = "Lãi suất ngân hàng"

    # Retrieve values from kwargs
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    report_type = kwargs.get("report_type")
    report_date = kwargs.get("report_date")
    report_quarter = kwargs.get("report_quarter")
    report_year = kwargs.get("report_year")
    industry_code = kwargs.get("industry_code")

    # Handle cases where unit_code is missing
    if unit_code is None or unit_code == "":
        return "Chỉ số này không sử dụng được do thiếu mã đơn vị."

    # Determine cadence string from report_type
    cadence_map = {
        1: "hàng ngày",
        2: "hàng tháng",
        3: "hàng quý",
        4: "hàng năm"
    }
    cadence_str = f"Chỉ số này được cập nhật {cadence_map.get(report_type, 'định kỳ')}."

    # Format the value string, handling NULL cases
    if norm_value is None:
        value_str = "không xác định"
    else:
        # Vietnamese use a comma for the decimal point
        formatted_value = str(norm_value).replace('.', ',')
        value_str = f"{formatted_value}{unit_code}"

    # Build the time period string based on report type
    period_str = ""
    # Handle quarterly reports (report_type = 3) with special cumulative logic
    if report_type == 3 and report_quarter is not None and report_year is not None:
        if isinstance(report_quarter, str):
            try:
                report_quarter = int(report_quarter)
            except (ValueError, TypeError):
                raise ValueError(
                    f"Invalid report_quarter format: {report_quarter}")

        match report_quarter:
            case 6:
                period_str = f"Lũy kế 6 tháng đầu năm {report_year}"
            case 9:
                period_str = f"Lũy kế 9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                period_str = f"Trong quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    # Handle daily, monthly, yearly reports
    elif report_date:
        try:
            formatted_date = datetime.datetime.strptime(
                report_date, '%Y-%m-%d').strftime('%d/%m/%Y')
            period_str = f"Tính đến ngày {formatted_date}"
        except (ValueError, TypeError):
            # Fallback for incorrect format
            period_str = f"Vào ngày {report_date}"

    # Add industry information if available
    industry_str = f" trong ngành {industry_code}" if industry_code else ""

    # Assemble the final description
    if period_str:
        # Use lowercase for the metric name as it follows a time clause
        description = f"{period_str}, {norm_name.lower()}{industry_str} là {value_str}."
    else:
        # If no time period can be determined, start with the metric name
        description = f"{norm_name.capitalize()}{industry_str} là {value_str}."

    return f"{description} {cadence_str}"


def build_context_86(**kwargs):
    """
    Builds a natural language description for the 1-week bank interest rate metric.

    Args:
        **kwargs: A dictionary of keyword arguments containing metric data.
            - report_type (int): The frequency of the report (1-4).
            - report_date (str): The date of the report in 'YYYY-MM-DD' format.
            - norm_value (float, optional): The value of the metric.
            - unit_code (str, optional): The unit for the metric's value.
            - industry_code (str, optional): The industry code.
            - report_quarter (int, optional): The quarter for quarterly reports (1-4, 6, 9).
            - report_year (int, optional): The year for quarterly reports.

    Returns:
        str: A Vietnamese natural language description of the metric.
    """
    # Baked-in variables
    norm_name = "Lãi suất ngân hàng 1 tuần"
    norm_type_name = "Lãi suất ngân hàng"

    # Retrieve variables from kwargs
    report_type = kwargs.get("report_type")
    report_date = kwargs.get("report_date")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    industry_code = kwargs.get("industry_code")

    # Pre-check for unit code usability
    if unit_code is None or unit_code == "":
        return "Chỉ số này không thể sử dụng do thiếu mã đơn vị."

    # Determine cadence and period string
    cadence_map = {1: "hàng ngày", 2: "hàng tháng",
                   3: "hàng quý", 4: "hàng năm"}
    if report_type not in cadence_map:
        raise ValueError(f"Invalid report_type: {report_type}")
    cadence = cadence_map[report_type]

    period_str = ""
    try:
        if report_type == 1:  # daily
            year, month, day = report_date.split('-')
            period_str = f"ngày {day}/{month}/{year}"
        elif report_type == 2:  # monthly
            year, month, _ = report_date.split('-')
            period_str = f"tháng {month}/{year}"
        elif report_type == 4:  # yearly
            year, _, _ = report_date.split('-')
            period_str = f"năm {year}"
        elif report_type == 3:  # quarterly
            report_quarter = kwargs.get("report_quarter")
            report_year = kwargs.get("report_year")
            if not all([report_quarter, report_year]):
                raise ValueError(
                    "Quarterly reports require 'report_quarter' and 'report_year'.")

            if isinstance(report_quarter, str):
                report_quarter = int(report_quarter)

            match report_quarter:
                case 6:
                    period_str = f"6 tháng đầu năm {report_year}"
                case 9:
                    period_str = f"9 tháng đầu năm {report_year}"
                case 1 | 2 | 3 | 4:
                    period_str = f"Quý {report_quarter} năm {report_year}"
                case _:
                    raise ValueError(
                        f"Invalid report_quarter: {report_quarter}")
    except (ValueError, AttributeError):
        # Handle cases where report_date is None or has an invalid format
        return f"Giá trị của {norm_name} không xác định do thiếu thông tin về thời gian."

    # Handle NULL norm_value
    if norm_value is None:
        return f"Vào {period_str}, giá trị của {norm_name} không được ghi nhận. Dữ liệu được cập nhật {cadence}."

    # Build the description
    industry_str = f" trong ngành {industry_code}" if industry_code else ""
    description = f"Vào {period_str},{industry_str} {norm_name} là {norm_value}{unit_code}."

    # Add cadence information
    description += f" Dữ liệu được cập nhật {cadence}."

    return description


def build_context_87(**kwargs):
    """
    Creates a natural language description for the interbank interest rate metric.
    """
    import datetime

    # Baked-in norm information
    norm_name = "Lãi suất ngân hàng 2 tuần"
    norm_type_name = "Lãi suất ngân hàng"

    # Retrieve variables from kwargs
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    report_type = kwargs.get("report_type")
    report_date_str = kwargs.get("report_date")
    industry_code = kwargs.get("industry_code")
    report_quarter = kwargs.get("report_quarter")

    # Validate unit_code
    if unit_code is None or unit_code == "":
        return "Số liệu này không thể sử dụng do thiếu mã đơn vị."

    # Handle the time period and cadence based on report_type
    if not report_date_str:
        raise ValueError(
            "report_date is required to generate the description.")

    try:
        report_date = datetime.datetime.strptime(
            report_date_str, "%Y-%m-%d").date()
        year = report_date.year
    except (ValueError, TypeError):
        raise ValueError(
            f"Invalid report_date format: {report_date_str}. Expected YYYY-MM-DD.")

    period = ""
    cadence = ""

    if report_type == 1:  # daily
        cadence = "hàng ngày"
        period = f"ngày {report_date.day:02d}/{report_date.month:02d}/{year}"
    elif report_type == 2:  # monthly
        cadence = "hàng tháng"
        period = f"tháng {report_date.month:02d}/{year}"
    elif report_type == 4:  # yearly
        cadence = "hàng năm"
        period = f"năm {year}"
    elif report_type == 3:  # quarterly
        cadence = "hàng quý"
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports.")

        if isinstance(report_quarter, str):
            try:
                report_quarter = int(report_quarter)
            except ValueError:
                raise ValueError(
                    f"Invalid report_quarter format: {report_quarter}")

        match report_quarter:
            case 6:
                period = f"6 tháng đầu năm {year}"
            case 9:
                period = f"9 tháng đầu năm {year}"
            case 1 | 2 | 3 | 4:
                period = f"Quý {report_quarter} năm {year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    else:
        raise ValueError(f"Invalid report_type: {report_type}")

    # Add industry context if available
    industry_str = f" trong ngành {industry_code}" if industry_code else ""

    # Assemble the final description
    if norm_value is None:
        description = (
            f"{norm_name.capitalize()}{industry_str} tính đến {period} "
            f"có giá trị là không xác định. Dữ liệu được cập nhật {cadence}."
        )
    else:
        value_str = f"{norm_value}{unit_code}"
        description = (
            f"Tính đến {period}, {norm_name}{industry_str} là {value_str}. "
            f"Dữ liệu được cập nhật {cadence}."
        )

    return description


def build_context_88(**kwargs):
    """
    Generates a Vietnamese natural language description for the 1-month bank interest rate metric.

    Args:
        **kwargs: A dictionary of metric-related attributes.
            report_type (int): The cadence of the report (1: daily, 2: monthly, 3: quarterly, 4: yearly).
            report_date (str): The report date in 'YYYY-MM-DD' format.
            norm_value (float or None): The value of the metric.
            unit_code (str): The unit of the metric (e.g., '%').
            industry_code (str, optional): The industry code.
            report_quarter (int, optional): The fiscal quarter (1-4, or 6 for H1, 9 for 9M).

    Returns:
        str: A formatted, human-readable Vietnamese string.
    """
    from datetime import datetime

    # Baked-in norm information
    norm_name = "Lãi suất ngân hàng 1 tháng"
    norm_type_name = "Lãi suất ngân hàng"

    # Retrieve variables from kwargs
    report_type = kwargs.get("report_type")
    report_date = kwargs.get("report_date")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    industry_code = kwargs.get("industry_code")
    report_quarter = kwargs.get("report_quarter")

    # Rule: Check for unit_code
    if unit_code is None or unit_code == "":
        return "Chỉ số này không thể sử dụng do thiếu mã đơn vị."

    # Rule: Format norm_value
    if norm_value is None:
        value_str = "có giá trị không xác định"
    else:
        # Format to use Vietnamese number style (e.g., 1.234,56)
        formatted_value = f"{norm_value:,.2f}".replace(
            ",", "X").replace(".", ",").replace("X", ".")
        value_str = f"là {formatted_value}{unit_code}"

    # Rule: Determine cadence and time period string
    if report_type is None or report_date is None:
        raise ValueError("report_type and report_date must be provided.")

    cadence_map = {1: "hàng ngày", 2: "hàng tháng",
                   3: "hàng quý", 4: "hàng năm"}
    cadence_str = cadence_map.get(report_type)

    date_obj = datetime.strptime(report_date, '%Y-%m-%d')
    year = date_obj.year

    time_str = ""
    if report_type == 3:  # Quarterly
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports.")
        if isinstance(report_quarter, str):
            report_quarter = int(report_quarter)

        match report_quarter:
            case 6:
                time_str = f"6 tháng đầu năm {year}"
            case 9:
                time_str = f"9 tháng đầu năm {year}"
            case 1 | 2 | 3 | 4:
                time_str = f"Quý {report_quarter} năm {year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    else:  # Daily, Monthly, Yearly
        time_str = f"ngày {date_obj.strftime('%d/%m/%Y')}"

    # Rule: Incorporate industry_code if present
    industry_str = ""
    if industry_code:
        industry_str = f" của ngành {industry_code}"

    # Assemble the final description
    description = (
        f"Tính đến {time_str}, {norm_name}{industry_str} {value_str}. "
        f"Số liệu được cập nhật {cadence_str}."
    )

    return description


def build_context_89(**kwargs):
    """
    Creates a natural language description in Vietnamese for the 3-month bank interest rate.
    """
    # Hardcoded variables as per instructions
    norm_name = "Lãi suất ngân hàng 3 tháng"
    norm_type_name = "Lãi suất ngân hàng"

    # Retrieve variables from kwargs
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    report_type = kwargs.get("report_type")
    report_date = kwargs.get("report_date")
    industry_code = kwargs.get("industry_code")
    report_quarter = kwargs.get("report_quarter")

    # Handle cases with no unit_code
    if unit_code is None or unit_code == "":
        return "Số liệu này không thể sử dụng do thiếu mã đơn vị."

    # Determine cadence from report_type
    cadence_map = {
        1: "hàng ngày",
        2: "hàng tháng",
        3: "hàng quý",
        4: "hàng năm"
    }
    cadence = cadence_map.get(report_type)
    cadence_clause = f"Số liệu này được cập nhật {cadence}."

    # Handle NULL norm_value
    if norm_value is None:
        return f"Giá trị của {norm_name} chưa được xác định. {cadence_clause}"

    # Format value and unit
    formatted_value = f"{norm_value}{unit_code}"

    # Build the time-related part of the description
    time_phrase = ""
    # Assumes report_date is in 'YYYY-MM-DD' format
    year, month, day = report_date.split('-')

    if report_type == 3:  # Quarterly reports
        report_year = year
        if isinstance(report_quarter, str):
            try:
                report_quarter = int(report_quarter)
            except (ValueError, TypeError):
                raise ValueError(
                    f"Invalid report_quarter format: {report_quarter}")

        match report_quarter:
            case 6:
                period_str = f"lũy kế 6 tháng đầu năm {report_year}"
            case 9:
                period_str = f"lũy kế 9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                period_str = f"quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
        time_phrase = f"Trong {period_str}"
    else:  # Daily, monthly, yearly reports
        time_phrase = f"Vào ngày {day}/{month}/{year}"

    # Assemble the final description
    description = f"{time_phrase}, {norm_name.lower()}"

    if industry_code:
        description += f" cho ngành {industry_code}"

    description += f" là {formatted_value}."

    return f"{description} {cadence_clause}"


def build_context_9(**kwargs):
    """
    Creates a Vietnamese natural language description for the state budget metric
    'Chi thường xuyên (dự toán)'.
    """
    # Baked-in variables
    norm_name = "Chi thường xuyên (dự toán)"
    norm_type_name = "Cân đối Ngân sách Nhà nước"

    # Retrieve variables from kwargs
    norm_value = kwargs.get("norm_value")
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    unit_code = kwargs.get("unit_code")
    location_code = kwargs.get("location_code")
    industry_code = kwargs.get("industry_code")

    # Rule: Check for unit_code existence
    if unit_code is None or unit_code == "":
        return "Chỉ số này không thể sử dụng được do thiếu mã đơn vị."

    # Map location code to a display name
    location_map = {"VN": "Việt Nam"}
    location_name = location_map.get(location_code, location_code)

    # Determine cadence and time period string
    cadence_map = {1: "hàng ngày", 2: "hàng tháng",
                   3: "hàng quý", 4: "hàng năm"}
    if report_type not in cadence_map:
        raise ValueError(f"Invalid report_type: {report_type}")
    cadence = cadence_map[report_type]

    time_period = ""
    if report_type == 4:  # Yearly
        time_period = f"năm {report_year}"
    elif report_type == 3:  # Quarterly with special cumulative cases
        report_quarter = kwargs.get("report_quarter")
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports.")
        if isinstance(report_quarter, str):
            report_quarter = int(report_quarter)

        match report_quarter:
            case 6:
                time_period = f"6 tháng đầu năm {report_year}"
            case 9:
                time_period = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_period = f"quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    elif report_type == 2:  # Monthly
        report_month = kwargs.get("report_month", "[chưa xác định]")
        time_period = f"tháng {report_month} năm {report_year}"
    elif report_type == 1:  # Daily
        # Assuming base_period would be available for daily reports
        base_period = kwargs.get(
            "base_period", f"[chưa xác định], {report_year}")
        time_period = f"ngày {base_period}"

    # Handle NULL norm_value
    if norm_value is None:
        return (f"Giá trị cho {norm_name} của {location_name} cho {time_period} không xác định. "
                f"Số liệu thuộc {norm_type_name} và được cập nhật {cadence}.")

    # Process value: convert from VNĐ to Tỷ VNĐ and format
    value_in_billion = norm_value / 1_000_000_000
    formatted_value = f"{int(value_in_billion):,}".replace(",", ".")
    unit = "tỷ VNĐ"

    # Build the description string
    industry_str = f" cho ngành {industry_code}" if industry_code else ""

    description = (
        f"{norm_name} của {location_name}{industry_str} cho {time_period} là {formatted_value} {unit}. "
        f"Đây là chỉ tiêu thuộc {norm_type_name}, được cập nhật {cadence}."
    )

    return description


def build_context_90(**kwargs):
    """
    Creates a natural language description in Vietnamese for a given metric.
    """
    # Baked-in variables as per requirements
    norm_name = "Lãi suất ngân hàng 6 tháng"
    norm_type_name = "Lãi suất ngân hàng"

    # Rule: Handle cases with no unit_code
    unit_code = kwargs.get("unit_code")
    if not unit_code:  # Handles None or ""
        return "Chỉ số này không thể sử dụng do thiếu mã đơn vị."

    # Rule: Handle NULL, positive, negative or zero values
    norm_value = kwargs.get("norm_value")
    if norm_value is None:
        value_phrase = "có giá trị không xác định"
    else:
        # Format number to use comma as decimal separator for Vietnamese
        formatted_value = str(norm_value).replace('.', ',')
        value_phrase = f"là {formatted_value}{unit_code}"

    # Rule: Incorporate industry_code if present
    industry_code = kwargs.get("industry_code")
    industry_phrase = f" cho ngành {industry_code}" if industry_code else ""

    # Rule: Determine cadence and date/period phrase from report_type
    report_type = kwargs.get("report_type")
    cadence_phrase = ""
    date_phrase = ""

    # Safely convert report_type to integer if it's a string
    if isinstance(report_type, str):
        try:
            report_type = int(report_type)
        except (ValueError, TypeError):
            raise ValueError(f"Invalid report_type: {report_type}")

    match report_type:
        case 1:  # Daily
            cadence_phrase = "hàng ngày"
            report_date_str = kwargs.get("report_date")
            if report_date_str:
                try:
                    date_obj = datetime.datetime.strptime(
                        report_date_str, "%Y-%m-%d")
                    date_phrase = f"Tính đến ngày {date_obj.strftime('%d/%m/%Y')}, "
                except (ValueError, TypeError):
                    pass  # Keep date_phrase empty if date is invalid

        case 2:  # Monthly
            cadence_phrase = "hàng tháng"
            report_date_str = kwargs.get("report_date")
            if report_date_str:
                try:
                    date_obj = datetime.datetime.strptime(
                        report_date_str, "%Y-%m-%d")
                    date_phrase = f"Trong tháng {date_obj.strftime('%m/%Y')}, "
                except (ValueError, TypeError):
                    pass

        case 3:  # Quarterly
            cadence_phrase = "hàng quý"
            report_year = kwargs.get("report_year")
            report_quarter = kwargs.get("report_quarter")

            if report_year is None or report_quarter is None:
                raise ValueError(
                    "report_year and report_quarter are required for quarterly reports.")

            if isinstance(report_quarter, str):
                try:
                    report_quarter = int(report_quarter)
                except (ValueError, TypeError):
                    raise ValueError(
                        f"Invalid report_quarter: {report_quarter}")

            # Rule: Handle cumulative quarters using the specified template
            match report_quarter:
                case 6:
                    date_phrase = f"Trong 6 tháng đầu năm {report_year}, "
                case 9:
                    date_phrase = f"Trong 9 tháng đầu năm {report_year}, "
                case 1 | 2 | 3 | 4:
                    date_phrase = f"Trong quý {report_quarter} năm {report_year}, "
                case _:
                    raise ValueError(
                        f"Invalid report_quarter: {report_quarter}")

        case 4:  # Yearly
            cadence_phrase = "hàng năm"
            report_year = kwargs.get("report_year")
            if report_year:
                date_phrase = f"Trong năm {report_year}, "

    # Assemble the final description
    # Lowercase norm_name for better grammar when it follows a date phrase
    if date_phrase:
        description = f"{date_phrase}{norm_name.lower()}{industry_phrase} {value_phrase}."
    else:
        # Capitalize if it's the start of the sentence
        description = f"{norm_name}{industry_phrase} {value_phrase}."

    if cadence_phrase:
        description += f" Số liệu được cập nhật {cadence_phrase}."

    return description.strip()


def build_context_91(**kwargs):
    # Baked-in variables
    norm_name = "Lãi suất ngân hàng 9 tháng"
    norm_type_name = "Lãi suất ngân hàng"

    # Retrieve variables from kwargs
    report_type = kwargs.get("report_type")
    report_date = kwargs.get("report_date")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    industry_code = kwargs.get("industry_code")
    report_quarter = kwargs.get("report_quarter")

    # Check for unit_code
    if unit_code is None or unit_code == "":
        return "Chỉ số này không sử dụng được do thiếu mã đơn vị."

    # Determine cadence
    cadence_map = {1: "hàng ngày", 2: "hàng tháng",
                   3: "hàng quý", 4: "hàng năm"}
    cadence_str = cadence_map.get(report_type)
    if not cadence_str:
        raise ValueError(f"Invalid report_type: {report_type}")

    # Format date and period
    try:
        year = report_date.split('-')[0]
        month = report_date.split('-')[1]
        day = report_date.split('-')[2]
        date_str = f"{day}/{month}/{year}"
    except (AttributeError, IndexError):
        date_str = "không xác định"
        year = "không xác định"

    period_str = f"Tính đến ngày {date_str}"

    if report_type == 3:  # Quarterly
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports")
        if isinstance(report_quarter, str):
            report_quarter = int(report_quarter)

        match report_quarter:
            case 6:
                period_str = f"Trong 6 tháng đầu năm {year}"
            case 9:
                period_str = f"Trong 9 tháng đầu năm {year}"
            case 1 | 2 | 3 | 4:
                period_str = f"Trong Quý {report_quarter} năm {year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")

    # Format value
    if norm_value is None:
        value_str = f"giá trị của {norm_name} là không xác định"
    else:
        # Assuming norm_value is a number, format it with the unit
        value_str = f"{norm_name} là {norm_value}{unit_code}"

    # Incorporate industry_code
    industry_str = f" trong ngành {industry_code}" if industry_code else ""

    # Build the final description
    description = f"{period_str}, {value_str}{industry_str}. Dữ liệu được cập nhật {cadence_str}."

    return description


def build_context_92(**kwargs):
    """
    Creates a natural language description in Vietnamese for a financial metric.
    """
    # Baked-in variables as per requirements
    norm_name = ""
    norm_type_name = "Lạm phát"

    # Retrieve values from kwargs
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    report_month = kwargs.get("report_month")
    report_quarter = kwargs.get("report_quarter")
    industry_code = kwargs.get("industry_code")

    # Determine cadence
    cadence_map = {
        1: "hàng ngày",
        2: "hàng tháng",
        3: "hàng quý",
        4: "hàng năm"
    }
    cadence = cadence_map.get(report_type)
    if not cadence:
        raise ValueError(f"Invalid report_type: {report_type}")

    # Build the time period string based on cadence
    period_str = ""
    if report_type == 2:  # monthly
        period_str = f"tháng {report_month} năm {report_year}"
    elif report_type == 4:  # yearly
        period_str = f"năm {report_year}"
    elif report_type == 3:  # quarterly
        if isinstance(report_quarter, str):
            try:
                report_quarter = int(report_quarter)
            except (ValueError, TypeError):
                raise ValueError(
                    f"Invalid report_quarter format: {report_quarter}")

        match report_quarter:
            case 6:
                period_str = f"6 tháng đầu năm {report_year}"
            case 9:
                period_str = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                period_str = f"Quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")

    # Handle NULL/None value case
    if norm_value is None:
        return f"Chỉ số {norm_type_name} cho {period_str} có giá trị không xác định. Dữ liệu được cập nhật {cadence}."

    # Format the metric value for Vietnamese locale
    formatted_value = f"{norm_value:,.0f}".replace(",", ".")

    # Prepare industry string if industry_code is present
    industry_str = f" trong ngành {industry_code}" if industry_code else ""

    # Prepare unit disclaimer if unit_code is missing
    unit_disclaimer = ""
    if unit_code is None or unit_code == "" or unit_code == "No Unit Used":
        unit_disclaimer = " Chỉ số này không thể sử dụng được do thiếu mã đơn vị."

    # Assemble the final description
    description = (
        f"{norm_type_name}{industry_str} {period_str} là {formatted_value}. "
        f"Dữ liệu được cập nhật {cadence}.{unit_disclaimer}"
    )

    return description


def build_context_93(**kwargs):
    """
    Creates a natural language description for a textile import/export metric.

    Args:
        **kwargs: A dictionary of metric attributes.
            report_type (int): The frequency of the report (1:daily, 2:monthly, 3:quarterly, 4:yearly).
            report_year (int): The report year.
            report_month (int, optional): The report month.
            report_quarter (int, optional): The report quarter.
            norm_value (float, optional): The value of the metric.
            unit_code (str, optional): The unit of the metric.
            industry_code (str, optional): The industry code.

    Returns:
        str: A Vietnamese natural language description of the metric.
    """
    # Baked-in variables
    norm_name = "Dệt may"
    norm_type_name = "Nhập khẩu/xuất khẩu"

    # Retrieve variables from kwargs
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    report_month = kwargs.get("report_month")
    report_quarter = kwargs.get("report_quarter")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    industry_code = kwargs.get("industry_code")

    # Rule: Handle cases where unit_code is missing
    if not unit_code:
        return "Chỉ số này không thể sử dụng do thiếu mã đơn vị."

    # Rule: Determine cadence based on report_type
    cadence_map = {1: "hàng ngày", 2: "hàng tháng",
                   3: "hàng quý", 4: "hàng năm"}
    cadence_text = cadence_map.get(report_type, "")
    cadence_sentence = f"Dữ liệu được cập nhật {cadence_text}."

    # Rule: Generate time period string
    time_period_str = ""
    if report_type == 1:
        # Assuming day is available, though not in example
        report_day = kwargs.get("report_day", "??")
        time_period_str = f"Vào ngày {report_day} tháng {report_month} năm {report_year}"
    elif report_type == 2:
        time_period_str = f"Vào tháng {report_month} năm {report_year}"
    elif report_type == 3:
        if isinstance(report_quarter, str):
            try:
                report_quarter = int(report_quarter)
            except (ValueError, TypeError):
                raise ValueError(
                    f"Invalid report_quarter format: {report_quarter}")

        match report_quarter:
            case 6:
                time_period_str = f"Trong 6 tháng đầu năm {report_year}"
            case 9:
                time_period_str = f"Trong 9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_period_str = f"vào quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    elif report_type == 4:
        time_period_str = f"Vào năm {report_year}"

    # Rule: Handle industry code
    industry_str = f" trong ngành {industry_code}" if industry_code else ""

    # Combine metric name parts
    metric_name = f"{norm_type_name} {norm_name.lower()}"

    # Rule: Handle NULL, positive, negative, or zero values
    if norm_value is None:
        value_phrase = "có giá trị không xác định"
        return f"{time_period_str}, {metric_name}{industry_str} {value_phrase}. {cadence_sentence}"

    # Format number for Vietnamese locale (e.g., 1234.56 -> 1.234,56)
    formatted_value = f"{abs(norm_value):,.2f}".replace(
        ",", "X").replace(".", ",").replace("X", ".")

    if norm_value > 0:
        action_str = "đạt"
        value_phrase = f"{action_str} {formatted_value} {unit_code}"
    elif norm_value < 0:
        action_str = "giảm"
        value_phrase = f"{action_str} {formatted_value} {unit_code}"
    else:  # norm_value == 0
        action_str = "đạt mức 0"
        value_phrase = f"{action_str} {unit_code}"

    return f"{time_period_str}, {metric_name}{industry_str} {value_phrase}. {cadence_sentence}"


def build_context_94(**kwargs):
    """
    Creates a natural language description in Vietnamese for trade metrics
    related to leather shoes.
    """
    # 1. Baked-in variables as per requirements
    norm_name = "Giày da"
    norm_type_name = "Nhập khẩu/xuất khẩu"

    # 2. Retrieve variables from kwargs
    unit_code = kwargs.get("unit_code")
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    norm_value = kwargs.get("norm_value")
    industry_code = kwargs.get("industry_code")

    # 3. Handle missing unit_code (unusable metric)
    if unit_code is None or unit_code == "":
        return "Chỉ số này không sử dụng được do thiếu mã đơn vị."

    # 4. Determine cadence and time period string
    cadence_map = {
        1: "hàng ngày",
        2: "hàng tháng",
        3: "hàng quý",
        4: "hàng năm"
    }
    cadence_str = cadence_map.get(report_type, "định kỳ")

    time_period = ""
    # "Trong" (In/During) is the default prefix for time periods
    time_period_prefix = "Trong"

    if report_type == 2:  # Monthly
        report_month = kwargs.get("report_month")
        time_period = f"tháng {report_month} năm {report_year}"
    elif report_type == 4:  # Yearly
        time_period = f"năm {report_year}"
        # "Vào" (On/At) sounds more natural for a full year
        time_period_prefix = "Vào"
    elif report_type == 3:  # Quarterly (with special cumulative cases)
        report_quarter = kwargs.get("report_quarter")
        if isinstance(report_quarter, str):
            try:
                report_quarter = int(report_quarter)
            except (ValueError, TypeError):
                raise ValueError(
                    f"Invalid non-integer report_quarter: {report_quarter}")

        match report_quarter:
            case 6:
                time_period = f"6 tháng đầu năm {report_year}"
            case 9:
                time_period = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_period = f"quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    # Other report_types can be added here if necessary

    # 5. Format the metric and value phrases
    # Combining norm_type_name clarifies the context of norm_name
    metric_phrase = f"giá trị {norm_type_name.lower()} {norm_name.lower()}"

    if norm_value is None:
        value_phrase = "không xác định"
    else:
        # Format number with commas for thousands and keep original decimals
        value_phrase = f"đạt {norm_value:,.2f} {unit_code}"

    # 6. Add industry context if available
    industry_prefix = ""
    if industry_code:
        industry_prefix = f"Trong ngành {industry_code}, "

    # 7. Assemble the final description
    description = (
        f"{industry_prefix}{time_period_prefix} {time_period}, {metric_phrase} {value_phrase}. "
        f"Dữ liệu được cập nhật {cadence_str}."
    )

    return description


def build_context_95(**kwargs):
    """
    Creates a natural language description for the import/export value of wood products.
    """
    # Baked-in variables
    norm_name = "Gỗ và sản phẩm gỗ"
    norm_type_name = "Nhập khẩu/xuất khẩu"

    # Retrieve variables from kwargs
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    industry_code = kwargs.get("industry_code")

    # Handle cases where unit_code is missing
    if not unit_code:
        return "Chỉ số này không thể sử dụng được do thiếu mã đơn vị."

    # Determine cadence and time period string
    time_period_str = ""
    cadence_str = ""

    if report_type == 1:
        day = kwargs.get("report_day")
        month = kwargs.get("report_month")
        time_period_str = f"vào ngày {day} tháng {month} năm {report_year}"
        cadence_str = "Dữ liệu được cập nhật hàng ngày."
    elif report_type == 2:
        month = kwargs.get("report_month")
        time_period_str = f"trong tháng {month} năm {report_year}"
        cadence_str = "Dữ liệu được cập nhật hàng tháng."
    elif report_type == 3:
        report_quarter = kwargs.get("report_quarter")
        if isinstance(report_quarter, str):
            try:
                report_quarter = int(report_quarter)
            except (ValueError, TypeError):
                raise ValueError(f"Invalid report_quarter: {report_quarter}")

        match report_quarter:
            case 6:
                time_period_str = f"trong 6 tháng đầu năm {report_year}"
            case 9:
                time_period_str = f"trong 9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_period_str = f"trong quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
        cadence_str = "Dữ liệu được cập nhật hàng quý."
    elif report_type == 4:
        time_period_str = f"trong năm {report_year}"
        cadence_str = "Dữ liệu được cập nhật hàng năm."

    # Incorporate industry code if present
    industry_str = f" (ngành {industry_code})" if industry_code else ""

    # Build the final description
    if norm_value is None:
        return (f"Giá trị {norm_type_name.lower()} {norm_name}{industry_str} {time_period_str} "
                f"không xác định. {cadence_str}")
    else:
        # Format the numeric value with thousands separators and two decimal places
        value_str = f"{norm_value:,.2f}"
        return (f"Giá trị {norm_type_name.lower()} {norm_name}{industry_str} {time_period_str} "
                f"là {value_str} {unit_code.lower()}. {cadence_str}")


def build_context_96(**kwargs):
    # Baked-in variables
    norm_name = "Thủy sản"
    norm_type_name = "Nhập khẩu/xuất khẩu"

    # Retrieve variables from kwargs
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    report_month = kwargs.get("report_month")
    report_quarter = kwargs.get("report_quarter")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    industry_code = kwargs.get("industry_code")

    # Rule: Check for unit_code presence
    if unit_code is None or unit_code == "":
        return "Chỉ số này không thể sử dụng do thiếu mã đơn vị."

    # Rule: Map report_type to cadence
    cadence_map = {1: "hàng ngày", 2: "hàng tháng",
                   3: "hàng quý", 4: "hàng năm"}
    cadence = cadence_map.get(report_type)
    if not cadence:
        raise ValueError(f"Invalid report_type: {report_type}")

    # Rule: Build time string based on report_type
    time_str = ""
    if report_type == 1:
        # Assuming 'report_day' would be provided for daily reports
        report_day = kwargs.get("report_day")
        time_str = f"ngày {report_day} tháng {report_month} năm {report_year}"
    elif report_type == 2:
        time_str = f"tháng {report_month} năm {report_year}"
    elif report_type == 3:
        # Rule: Handle special quarterly reporting (cumulative)
        if isinstance(report_quarter, str):
            report_quarter = int(report_quarter)
        match report_quarter:
            case 6:
                time_str = f"6 tháng đầu năm {report_year}"
            case 9:
                time_str = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_str = f"quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    elif report_type == 4:
        time_str = f"năm {report_year}"

    # Rule: Incorporate industry_code if present
    industry_str = f" (ngành {industry_code})" if industry_code else ""

    # Rule: Handle NULL value case
    if norm_value is None:
        return (f"Giá trị {norm_type_name} {norm_name}{industry_str} "
                f"{time_str} là không xác định. "
                f"Số liệu được cập nhật {cadence}.")

    # Rule: Handle positive, negative, and zero values
    formatted_value = str(norm_value).replace('.', ',')
    verb = "là" if norm_value < 0 else "đạt"
    value_str = f"{verb} {formatted_value} {unit_code}"

    # Final description assembly
    description = (f"{norm_type_name} {norm_name}{industry_str} "
                   f"{time_str} {value_str}. "
                   f"Số liệu được cập nhật {cadence}.")

    return description


def build_context_97(**kwargs):
    """
    Creates a natural language description for crude oil import/export metrics.
    """
    # Baked-in variables
    norm_name = "Dầu thô"
    norm_type_name = "Nhập khẩu/xuất khẩu"

    # Retrieve variables from kwargs
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    report_month = kwargs.get("report_month")
    report_quarter = kwargs.get("report_quarter")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    industry_code = kwargs.get("industry_code")

    # Check for unit_code presence
    if unit_code is None or unit_code == "":
        return "Chỉ số này không thể dùng được do thiếu mã đơn vị."

    # Determine cadence description and time period string
    cadence_map = {1: "hàng ngày", 2: "hàng tháng",
                   3: "hàng quý", 4: "hàng năm"}
    cadence_desc = cadence_map.get(report_type, "")

    time_str = ""
    if report_type == 1:  # Daily
        report_day = kwargs.get("report_day")
        time_str = f"vào ngày {report_day} tháng {report_month} năm {report_year}"
    elif report_type == 2:  # Monthly
        time_str = f"vào tháng {report_month} năm {report_year}"
    elif report_type == 3:  # Quarterly
        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports.")
        if isinstance(report_quarter, str):
            report_quarter = int(report_quarter)

        match report_quarter:
            case 6:
                time_str = f"lũy kế 6 tháng đầu năm {report_year}"
            case 9:
                time_str = f"lũy kế 9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_str = f"vào quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    elif report_type == 4:  # Yearly
        time_str = f"vào năm {report_year}"

    # Handle industry code
    industry_str = f" cho ngành {industry_code}" if industry_code else ""

    # Handle norm_value
    if norm_value is None:
        value_str = "có giá trị không xác định"
    else:
        # The :.2f format ensures two decimal places. Using :g would be more general.
        # Let's use a format that handles commas for thousands and keeps decimals.
        value_str = f"đạt {norm_value:,.2f} {unit_code}".replace(
            ",", "X").replace(".", ",").replace("X", ".")

    # Combine into the final description
    description = (
        f"{norm_type_name} {norm_name.lower()}{industry_str} {time_str} {value_str}. "
        f"Dữ liệu được cập nhật {cadence_desc}."
    )

    return description


def build_context_98(**kwargs):
    """
    Generates a Vietnamese natural language description for import/export of rice.

    This function uses baked-in norm_name ('Gạo') and norm_type_name
    ('Nhập khẩu/xuất khẩu'). It dynamically constructs a sentence based on
    the provided time period, value, unit, and cadence.
    """
    # Baked-in variables as per requirements
    norm_name = "Gạo"
    norm_type_name = "Nhập khẩu/xuất khẩu"

    # Extract values from kwargs
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    industry_code = kwargs.get("industry_code")

    # Rule: Handle cases with no unit code
    if unit_code is None or unit_code == "":
        return "Chỉ số này không thể sử dụng do thiếu mã đơn vị."

    # Determine cadence and time period string based on report_type
    cadence = ""
    time_str = ""

    if report_type == 1:
        cadence = "hàng ngày"
        day = kwargs.get("report_day")
        month = kwargs.get("report_month")
        time_str = f"ngày {day} tháng {month} năm {report_year}"
    elif report_type == 2:
        cadence = "hàng tháng"
        month = kwargs.get("report_month")
        time_str = f"trong tháng {month} năm {report_year}"
    elif report_type == 3:
        cadence = "hàng quý"
        report_quarter = kwargs.get("report_quarter")

        if report_quarter is None:
            raise ValueError("Quarterly report is missing 'report_quarter'.")

        if isinstance(report_quarter, str):
            try:
                report_quarter = int(report_quarter)
            except (ValueError, TypeError):
                raise ValueError(
                    f"Invalid non-integer report_quarter: {report_quarter}")

        match report_quarter:
            case 6:
                time_str = f"trong 6 tháng đầu năm {report_year}"
            case 9:
                time_str = f"trong 9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_str = f"trong quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    elif report_type == 4:
        cadence = "hàng năm"
        time_str = f"trong năm {report_year}"
    else:
        raise ValueError(f"Invalid report_type: {report_type}")

    cadence_info = f"Dữ liệu được cập nhật {cadence}."
    industry_str = f" (ngành {industry_code})" if industry_code else ""
    description_start = f"{norm_type_name} {norm_name}{industry_str}"

    # Handle NULL norm_value
    if norm_value is None:
        return f"{description_start} {time_str} có giá trị không xác định. {cadence_info}"

    # Format value for Vietnamese locale (e.g., 1.234,56)
    formatted_value = "{:,.2f}".format(norm_value).replace(
        ",", "X").replace(".", ",").replace("X", ".")

    value_desc = ""
    if norm_value > 0:
        value_desc = f"đạt {formatted_value} {unit_code}"
    elif norm_value < 0:
        value_desc = f"là {formatted_value} {unit_code}"
    else:  # norm_value == 0
        value_desc = f"là 0 {unit_code}"

    return f"{description_start} {time_str} {value_desc}. {cadence_info}"


def build_context_99(**kwargs):
    """
    Creates a natural language description in Vietnamese for an economic metric.
    """
    # Baked-in variables derived from the norm_name and norm_type_name
    norm_name = "Cà phê"
    # The norm_type_name 'Nhập khẩu/xuất khẩu' is used to create a more descriptive metric name
    metric_name = f"Giá trị xuất khẩu {norm_name}"

    # Retrieve variables from kwargs
    norm_value = kwargs.get("norm_value")
    unit_code = kwargs.get("unit_code")
    report_type = kwargs.get("report_type")
    report_year = kwargs.get("report_year")
    industry_code = kwargs.get("industry_code")

    # Explicitly check if unit_code is None or an empty string
    if unit_code is None or unit_code == "":
        return "Chỉ số này không thể sử dụng do thiếu mã đơn vị."

    # Determine cadence and construct time period string
    time_period = ""
    cadence_text = ""

    if report_type == 1:  # daily
        cadence_text = "hàng ngày"
        report_day = kwargs.get("report_day")
        report_month = kwargs.get("report_month")
        time_period = f"ngày {report_day}/{report_month} năm {report_year}"
    elif report_type == 2:  # monthly
        cadence_text = "hàng tháng"
        report_month = kwargs.get("report_month")
        time_period = f"tháng {report_month} năm {report_year}"
    elif report_type == 3:  # quarterly
        cadence_text = "hàng quý"
        report_quarter = kwargs.get("report_quarter")

        if report_quarter is None:
            raise ValueError(
                "report_quarter is required for quarterly reports.")

        if isinstance(report_quarter, str):
            try:
                report_quarter = int(report_quarter)
            except (ValueError, TypeError):
                raise ValueError(
                    f"Invalid non-integer report_quarter: {report_quarter}")

        match report_quarter:
            case 6:
                time_period = f"6 tháng đầu năm {report_year}"
            case 9:
                time_period = f"9 tháng đầu năm {report_year}"
            case 1 | 2 | 3 | 4:
                time_period = f"quý {report_quarter} năm {report_year}"
            case _:
                raise ValueError(f"Invalid report_quarter: {report_quarter}")
    elif report_type == 4:  # yearly
        cadence_text = "hàng năm"
        time_period = f"năm {report_year}"
    else:
        raise ValueError(f"Invalid report_type: {report_type}")

    # Incorporate industry code if present
    industry_str = f" (ngành {industry_code})" if industry_code else ""

    # Handle NULL value case
    if norm_value is None:
        return f"{metric_name}{industry_str} trong {time_period} chưa có dữ liệu. Dữ liệu được cập nhật {cadence_text}."

    # Handle numeric values (positive, negative, or zero)
    # Using 'đạt' for positive values and 'là' for neutral/negative ones
    verb = "đạt" if norm_value > 0 else "là"
    # Format value with a comma for the decimal point for natural Vietnamese
    formatted_value = str(norm_value).replace('.', ',')

    return f"{metric_name}{industry_str} trong {time_period} {verb} {formatted_value} {unit_code}. Dữ liệu được cập nhật {cadence_text}."


build_context_funcs = {'((empty), Cán cân thương mại)': build_context_0,
                       '(TỔNG NGUỒN THU NSNN (dự toán), Cân đối Ngân sách Nhà nước)': build_context_1,
                       '(Chi bổ sung quỹ dự trữ tài chính (dự toán), Cân đối Ngân sách Nhà nước)': build_context_10,
                       '(Điện tử máy tính, Nhập khẩu/xuất khẩu)': build_context_100,
                       '(Máy móc thiết bị, Nhập khẩu/xuất khẩu)': build_context_101,
                       '(Máy móc thiết bị, phụ tùng, Nhập khẩu/xuất khẩu)': build_context_102,
                       '(Điện tử, máy tính và linh kiện, Nhập khẩu/xuất khẩu)': build_context_103,
                       '(Xăng dầu, Nhập khẩu/xuất khẩu)': build_context_104,
                       '(Hóa chất, Nhập khẩu/xuất khẩu)': build_context_105,
                       '(Sản phẩm hóa chất, Nhập khẩu/xuất khẩu)': build_context_106,
                       '(Sắt thép, Nhập khẩu/xuất khẩu)': build_context_107,
                       '(Vải, Nhập khẩu/xuất khẩu)': build_context_108,
                       '(Ô tô, Nhập khẩu/xuất khẩu)': build_context_109,
                       '(Dự phòng NSNN (dự toán), Cân đối Ngân sách Nhà nước)': build_context_11,
                       '(Thức ăn gia súc, Nhập khẩu/xuất khẩu)': build_context_110,
                       '(Tổng trị giá Xuất khẩu, Nhập khẩu/xuất khẩu)': build_context_111,
                       '(Tổng trị giá Xuất khẩu, Tổng quan)': build_context_111,
                       '(Tổng trị giá Nhập khẩu, Tổng quan)': build_context_112,
                       '(Tổng trị giá Nhập khẩu, Nhập khẩu/xuất khẩu)': build_context_112,
                       '(Khai khoáng, Sản xuất công nghiệp)': build_context_113,
                       '(Công nghiệp chế biến, chế tạo, Sản xuất công nghiệp)': build_context_114,
                       '(Sản xuất và Phân phối điện, Sản xuất công nghiệp)': build_context_115,
                       '(Cung cấp nước, hoạt động quản lý và xử lý rác thải, nước thải, Sản xuất công nghiệp)': build_context_116,
                       '(Toàn ngành công nghiệp, Sản xuất công nghiệp)': build_context_117,
                       '(Toàn ngành công nghiệp, Tổng quan)': build_context_117,
                       '(Tín dụng, Tín dụng)': build_context_118,
                       '(Tăng trưởng tín dụng (YTD)*, Tín dụng)': build_context_119,
                       '(Thu NSNN (dự toán), Cân đối Ngân sách Nhà nước)': build_context_12,
                       '(Tăng trưởng Cung tiền M2 (YTD)*, Tín dụng)': build_context_120,
                       '(Cung tiền M2, Tổng quan)': build_context_121,
                       '(Cung tiền M2, Tín dụng)': build_context_121,
                       '(Dân số, Tổng quan)': build_context_122,
                       '(Tỷ lệ thất nghiệp thành thị, Tổng quan)': build_context_123,
                       '(FDI Giải ngân, Tổng quan)': build_context_124,
                       '(FDI Giải ngân, Đầu tư trực tiếp nước ngoài)': build_context_124,
                       '(Giải ngân, Tổng quan)': build_context_124,
                       '(Giải ngân, Đầu tư trực tiếp nước ngoài)': build_context_124,
                       '(Tăng trưởng GDP, Tổng sản phẩm quốc nội)': build_context_125,
                       '(Tăng trưởng GDP, Tổng quan)': build_context_125,
                       '(Tổng GDP, Tổng sản phẩm quốc nội)': build_context_125,
                       '(Tổng GDP, Tổng quan)': build_context_125,
                       '(GDP theo giá hiện hành, Tổng sản phẩm quốc nội)': build_context_126,
                       '(GDP theo giá hiện hành, Tổng quan)': build_context_126,
                       '(GDP theo giá cố định (2010), Tổng quan)': build_context_127,
                       '(GDP theo giá cố định (2010), Tổng sản phẩm quốc nội)': build_context_127,
                       '(Nông nghiệp, Tổng sản phẩm quốc nội)': build_context_128,
                       '(Cơ cấu GDP theo giá hiện tại - Nông nghiệp, Tổng sản phẩm quốc nội)': build_context_128,
                       '(Cơ cấu GDP theo giá hiện tại - Công nghiệp, Tổng sản phẩm quốc nội)': build_context_129,
                       '(Công nghiệp, Tổng sản phẩm quốc nội)': build_context_129,
                       '(Chi chuyển nguồn sang năm sau (dự toán), Cân đối Ngân sách Nhà nước)': build_context_13,
                       '(Cơ cấu GDP theo giá hiện tại - Dịch vụ, Tổng sản phẩm quốc nội)': build_context_130,
                       '(Dịch vụ, Tổng sản phẩm quốc nội)': build_context_130,
                       '(Tăng trưởng thực của GDP - Nông nghiệp, Tổng sản phẩm quốc nội)': build_context_131,
                       '(Nông nghiệp, Tổng sản phẩm quốc nội)': build_context_131,
                       '(Tăng trưởng thực của GDP - Công nghiệp, Tổng sản phẩm quốc nội)': build_context_132,
                       '(Công nghiệp, Tổng sản phẩm quốc nội)': build_context_132,
                       '(Dịch vụ, Tổng sản phẩm quốc nội)': build_context_133,
                       '(Tăng trưởng thực của GDP - Dịch vụ, Tổng sản phẩm quốc nội)': build_context_133,
                       '(Giá trị GDP hiện hành - Nông nghiệp, Tổng sản phẩm quốc nội)': build_context_134,
                       '(Nông nghiệp, Tổng sản phẩm quốc nội)': build_context_134,
                       '(Công nghiệp, Tổng sản phẩm quốc nội)': build_context_135,
                       '(Giá trị GDP hiện hành - Công nghiệp, Tổng sản phẩm quốc nội)': build_context_135,
                       '(Dịch vụ, Tổng sản phẩm quốc nội)': build_context_136,
                       '(Giá trị GDP hiện hành - Dịch vụ, Tổng sản phẩm quốc nội)': build_context_136,
                       '(Nông nghiệp, Tổng sản phẩm quốc nội)': build_context_137,
                       '(Giá trị GDP (2010) - Nông nghiệp, Tổng sản phẩm quốc nội)': build_context_137,
                       '(Giá trị GDP (2010) - Công nghiệp, Tổng sản phẩm quốc nội)': build_context_138,
                       '(Công nghiệp, Tổng sản phẩm quốc nội)': build_context_138,
                       '(Giá trị GDP (2010) - Dịch vụ, Tổng sản phẩm quốc nội)': build_context_139,
                       '(Dịch vụ, Tổng sản phẩm quốc nội)': build_context_139,
                       '(Chi bổ sung từ NSTW cho NSĐP (dự toán), Cân đối Ngân sách Nhà nước)': build_context_14,
                       '(Chi nộp trả NSTW (dự toán), Cân đối Ngân sách Nhà nước)': build_context_15,
                       '(BỘI CHI NSNN/ KẾT DƯ NSNN (dự toán), Cân đối Ngân sách Nhà nước)': build_context_16,
                       '(Tỷ lệ bội chi so GDP (dự toán), Cân đối Ngân sách Nhà nước)': build_context_17,
                       '(Bội chi NSTW/Kết dư NSTW (dự toán), Cân đối Ngân sách Nhà nước)': build_context_18,
                       '(Bội chi NSĐP/Kết dư NSĐP (dự toán), Cân đối Ngân sách Nhà nước)': build_context_19,
                       '(Thu bổ sung từ NSTW (dự toán), Cân đối Ngân sách Nhà nước)': build_context_2,
                       '(KẾT DƯ NSĐP (dự toán), Cân đối Ngân sách Nhà nước)': build_context_20,
                       '(CHI TRẢ NỢ GỐC (dự toán), Cân đối Ngân sách Nhà nước)': build_context_21,
                       '(TỔNG MỨC VAY CỦA NSNN (dự toán), Cân đối Ngân sách Nhà nước)': build_context_22,
                       '(Thu nội địa (dự toán), Cân đối Ngân sách Nhà nước)': build_context_23,
                       '(Thu từ dầu thô (dự toán), Cân đối Ngân sách Nhà nước)': build_context_24,
                       '(Thu cân đối từ hoạt động xuất khẩu, nhập khẩu (dự toán), Cân đối Ngân sách Nhà nước)': build_context_25,
                       '(Thu viện trợ (dự toán), Cân đối Ngân sách Nhà nước)': build_context_26,
                       '(Thu chuyển nguồn từ năm trước chuyển sang (dự toán), Cân đối Ngân sách Nhà nước)': build_context_27,
                       '(Thu từ quỹ dự trữ tài chính (dự toán), Cân đối Ngân sách Nhà nước)': build_context_28,
                       '(Thu kết dư năm trước (dự toán), Cân đối Ngân sách Nhà nước)': build_context_29,
                       '(Thu từ cấp dưới nộp trả NSTW (dự toán), Cân đối Ngân sách Nhà nước)': build_context_3,
                       '(Cung cấp nước, hoạt động quản lý và xử lý rác thải, nước thải (so với kỳ trước), Chỉ số giá sản xuất)': build_context_30,
                       '(Dịch vụ (so với kỳ trước), Chỉ số giá sản xuất)': build_context_31,
                       '(Vận tải kho bãi (so với kỳ trước), Chỉ số giá sản xuất)': build_context_32,
                       '(Dịch vụ lưu trú và ăn uống (so với kỳ trước), Chỉ số giá sản xuất)': build_context_33,
                       '(Thông tin và truyền thông (so với kỳ trước), Chỉ số giá sản xuất)': build_context_34,
                       '(Giáo dục và đào tạo (so với kỳ trước), Chỉ số giá sản xuất)': build_context_35,
                       '(Y tế và hoạt động trợ giúp xã hội (so với kỳ trước), Chỉ số giá sản xuất)': build_context_36,
                       '(Nghệ thuật, vui chơi và giải trí (so với kỳ trước), Chỉ số giá sản xuất)': build_context_37,
                       '(Nông, lâm nghiệp và thủy sản (so với cùng kỳ), Chỉ số giá sản xuất)': build_context_38,
                       '(Nông, lâm nghiệp và thủy sản (so với kỳ trước), Chỉ số giá sản xuất)': build_context_39,
                       '(TỔNG CHI NSNN (dự toán), Cân đối Ngân sách Nhà nước)': build_context_4,
                       '(Nông nghiệp và dịch vụ có liên quan (so với cùng kỳ), Chỉ số giá sản xuất)': build_context_40,
                       '(Lâm nghiệp và dịch vụ có liên quan (so với cùng kỳ), Chỉ số giá sản xuất)': build_context_41,
                       '(Thủy sản khai thác, nuôi trồng (so với cùng kỳ), Chỉ số giá sản xuất)': build_context_42,
                       '(Công nghiệp (so với cùng kỳ), Chỉ số giá sản xuất)': build_context_43,
                       '(Khai khoáng (so với cùng kỳ), Chỉ số giá sản xuất)': build_context_44,
                       '(Công nghiệp chế biến, chế tạo (so với cùng kỳ), Chỉ số giá sản xuất)': build_context_45,
                       '(Sản xuất và phân phối điện, khí đốt, nước nóng, hơi nước và điều hòa không khí (so với cùng kỳ), Chỉ số giá sản xuất)': build_context_46,
                       '(Cung cấp nước, hoạt động quản lý và xử lý rác thải, nước thải (so với cùng kỳ), Chỉ số giá sản xuất)': build_context_47,
                       '(Dịch vụ (so với cùng kỳ), Chỉ số giá sản xuất)': build_context_48,
                       '(Vận tải kho bãi (so với cùng kỳ), Chỉ số giá sản xuất)': build_context_49,
                       '(Chi NSNN (dự toán), Cân đối Ngân sách Nhà nước)': build_context_5,
                       '(Nông nghiệp và dịch vụ có liên quan (so với kỳ trước), Chỉ số giá sản xuất)': build_context_50,
                       '(Dịch vụ lưu trú và ăn uống (so với cùng kỳ), Chỉ số giá sản xuất)': build_context_51,
                       '(Thông tin và truyền thông (so với cùng kỳ), Chỉ số giá sản xuất)': build_context_52,
                       '(Giáo dục và đào tạo (so với cùng kỳ), Chỉ số giá sản xuất)': build_context_53,
                       '(Y tế và hoạt động trợ giúp xã hội (so với cùng kỳ), Chỉ số giá sản xuất)': build_context_54,
                       '(Nghệ thuật, vui chơi và giải trí (so với cùng kỳ), Chỉ số giá sản xuất)': build_context_55,
                       '(Lâm nghiệp và dịch vụ có liên quan (so với kỳ trước), Chỉ số giá sản xuất)': build_context_56,
                       '(Thủy sản khai thác, nuôi trồng (so với kỳ trước), Chỉ số giá sản xuất)': build_context_57,
                       '(Công nghiệp (so với kỳ trước), Chỉ số giá sản xuất)': build_context_58,
                       '(Khai khoáng (so với kỳ trước), Chỉ số giá sản xuất)': build_context_59,
                       '(Chi đầu tư phát triển (dự toán), Cân đối Ngân sách Nhà nước)': build_context_6,
                       '(Công nghiệp chế biến, chế tạo (so với kỳ trước), Chỉ số giá sản xuất)': build_context_60,
                       '(Sản xuất và phân phối điện, khí đốt, nước nóng, hơi nước và điều hòa không khí (so với kỳ trước), Chỉ số giá sản xuất)': build_context_61,
                       '(Hàng ăn và dịch vụ ăn uống, Chỉ số giá tiêu dùng)': build_context_62,
                       '(Lương thực, Chỉ số giá tiêu dùng)': build_context_63,
                       '(Thực phẩm, Chỉ số giá tiêu dùng)': build_context_64,
                       '(Ăn uống ngoài gia đình, Chỉ số giá tiêu dùng)': build_context_65,
                       '(Đồ uống và thuốc lá, Chỉ số giá tiêu dùng)': build_context_66,
                       '(May mặc, giày dép mũ nón, Chỉ số giá tiêu dùng)': build_context_67,
                       '(Nhà ở và vật liệu xây dựng, Chỉ số giá tiêu dùng)': build_context_68,
                       '(Thiết bị và đồ dùng gia đình, Chỉ số giá tiêu dùng)': build_context_69,
                       '(Chi trả nợ lãi (dự toán), Cân đối Ngân sách Nhà nước)': build_context_7,
                       '(Thuốc và dịch vụ y tế, Chỉ số giá tiêu dùng)': build_context_70,
                       '(Giao thông, Chỉ số giá tiêu dùng)': build_context_71,
                       '(Bưu chính viễn thông, Chỉ số giá tiêu dùng)': build_context_72,
                       '(Giáo dục, Chỉ số giá tiêu dùng)': build_context_73,
                       '(Văn hóa, giải trí và du lịch, Chỉ số giá tiêu dùng)': build_context_74,
                       '(Đồ dùng và dịch vụ khác, Chỉ số giá tiêu dùng)': build_context_75,
                       '(Chỉ số giá tiêu dùng, Chỉ số giá tiêu dùng)': build_context_76,
                       '(Chỉ số giá tiêu dùng, Tổng quan)': build_context_76,
                       '(Đăng ký, Đầu tư trực tiếp nước ngoài)': build_context_77,
                       '(Thương nghiệp, Doanh số bán lẻ)': build_context_78,
                       '(Khách sạn nhà hàng, Doanh số bán lẻ)': build_context_79,
                       '(Chi viện trợ (dự toán), Cân đối Ngân sách Nhà nước)': build_context_8,
                       '(Du lịch, Doanh số bán lẻ)': build_context_80,
                       '(Dịch vụ, Doanh số bán lẻ)': build_context_81,
                       '(Tổng, Tổng quan)': build_context_82,
                       '(Tổng, Doanh số bán lẻ)': build_context_82,
                       '(Tăng trưởng bán lẻ, Tổng quan)': build_context_82,
                       '(Tăng trưởng bán lẻ, Doanh số bán lẻ)': build_context_82,
                       '(Liên ngân hàng, Lãi suất hối đoái)': build_context_83,
                       '(Tỷ giá trung tâm (từ 04/01/2016), Lãi suất hối đoái)': build_context_84,
                       '(Tỷ giá trung tâm (từ 04/01/2016), Tổng quan)': build_context_84,
                       '(Tỷ giá trung tâm, Lãi suất hối đoái)': build_context_84,
                       '(Tỷ giá trung tâm, Tổng quan)': build_context_84,
                       '(Qua đêm, Lãi suất ngân hàng)': build_context_85,
                       '( 1 tuần , Lãi suất ngân hàng)': build_context_86,
                       '( 2 tuần , Lãi suất ngân hàng)': build_context_87,
                       '( 1 tháng , Lãi suất ngân hàng)': build_context_88,
                       '( 3 tháng  , Lãi suất ngân hàng)': build_context_89,
                       '(Chi thường xuyên (dự toán), Cân đối Ngân sách Nhà nước)': build_context_9,
                       '( 6 tháng  , Lãi suất ngân hàng)': build_context_90,
                       '(9 tháng, Lãi suất ngân hàng)': build_context_91,
                       '((empty), Lạm phát)': build_context_92,
                       '(Dệt may, Nhập khẩu/xuất khẩu)': build_context_93,
                       '(Giày da, Nhập khẩu/xuất khẩu)': build_context_94,
                       '(Gỗ và sản phẩm gỗ, Nhập khẩu/xuất khẩu)': build_context_95,
                       '(Thủy sản, Nhập khẩu/xuất khẩu)': build_context_96,
                       '(Dầu thô, Nhập khẩu/xuất khẩu)': build_context_97,
                       '(Gạo, Nhập khẩu/xuất khẩu)': build_context_98,
                       '(Café, Nhập khẩu/xuất khẩu)': build_context_99}
