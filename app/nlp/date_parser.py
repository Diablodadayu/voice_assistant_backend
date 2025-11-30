import dateparser
from datetime import datetime, date
from typing import Optional

def convert_to_datestr(date_string: str) -> str:
    """
    Converts a natural language date string (e.g., "tomorrow", "next Monday", 
    "in 3 weeks") into a standard Python datetime object.

    Args:
        date_string: The fuzzy date string to parse.

    Returns:
        A datetime.datetime object representing the parsed date, or None if 
        the string cannot be parsed.
    """
    # dateparser.parse() is highly flexible.
    # It takes the input string and tries to deduce the date relative to the current time.
    parsed_date = dateparser.parse(
        date_string,
        settings={
            # Prefer a future date if the string is ambiguous (e.g., "Saturday")
            'PREFER_DATES_FROM': 'future',
            # Return None if parsing fails, instead of raising an error
            'RETURN_AS_TIMEZONE_AWARE': False # Ensures a naive datetime is returned
        }
    )
    
    if parsed_date:
        return parsed_date.strftime("%Y-%m-%d")
    
    return ""

def is_valid_date_format(date_string: str, date_format: str = "%Y-%m-%d") -> bool:
    """
    Checks if a date string strictly follows a specific format (default: "YYYY-MM-DD").
    
    It uses datetime.strptime, which validates both the pattern and the date's 
    validity (e.g., "2023-02-30" would fail).

    Args:
        date_string: The string to validate.
        date_format: The expected format string (e.g., "%Y-%m-%d").
        
    Returns:
        True if the string is a valid date in the specified format, False otherwise.
    """
    try:
        # Attempt to parse the string using the strict format
        datetime.strptime(date_string, date_format)
        return True
    except ValueError:
        return False

# --- Example Usage ---

if __name__ == '__main__':
    # List of fuzzy strings to test
    date_phrases = [
        "tomorrow",
        "next week",
        "in 5 days",
        "last Friday",
        "Dec 25th",
        "next Monday",
        "the 1st of January",
        "not a valid date string"
    ]

    print(f"Current Date and Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    print("--- Parsing Results ---")

    for phrase in date_phrases:
        result_str = convert_to_datestr(phrase) 
        if result_str:
            print(f"{phrase:} -> SUCCESS: {result_str}")
        else:
            print(f"{phrase:} -> Failure")
