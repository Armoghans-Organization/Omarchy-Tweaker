# Security and Privacy

## Protect sensitive information

Do not include secret values such as:
- Passwords and passphrases.
- API keys and access tokens.
- Private keys and certificates containing private material.
- Session cookies and authentication headers.
- Sensitive environment variable values.
- Recovery codes and account secrets.

Also minimize personal information, confidential documents, proprietary details, and sensitive infrastructure information.

## Reporting approach

- Redact values while preserving enough context to explain the issue.
- Summarize sensitive findings when full details are unnecessary.
- Include only the minimum information needed for accountability.
- Follow the user's and organization's distribution requirements.
- Do not invent a confidentiality classification.
- If report distribution sensitivity is material but unknown, disclose the uncertainty or ask.

## Security findings

For security work, communicate impact and remediation responsibly. Do not include exploit-enabling details in a broadly distributed report when a safer summary is sufficient. Do not claim a system is secure based on a limited check.
