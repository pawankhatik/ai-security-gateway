import re

def mask_pii(text: str) -> str:

    # Email
    text = re.sub(r'\S+@\S+', '[EMAIL_MASKED]', text)

    # Phone numbers (10 digits)
    text = re.sub(r'\b\d{10}\b', '[PHONE_MASKED]', text)

    # IP Address
    text = re.sub(r'\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b', '[IP_MASKED]', text)

    # AWS Account ID (12 digits)
    text = re.sub(r'\b\d{12}\b', '[AWS_ACCOUNT_MASKED]', text)

    # Credit card (13–16 digits)
    text = re.sub(r'\b\d{13,16}\b', '[CARD_MASKED]', text)

    return text