# Security operations (Flipping Magic LLC / AlphaDog Styles)

- **Vulnerability scans:** workflow `security-scan` runs on the 1st and 15th of every month (every 14 days) and on every release to main: CodeQL code scanning (JavaScript + Python), npm audit, pip-audit, secret scan. Each run commits a dated report to docs/security/ (kept 12+ months in git history).
- **Remediation:** critical findings within 7 days, high within 30 days.
- **Release gate / test environment:** store-deploy runs a `verify` job first on a clean runner without production credentials (syntax check, dependency audit, secret scan); deploy only proceeds if it passes.
- **Audit log:** every read of buyer address data is appended to audit/buyer-data-access-YYYY-MM.log (time, action, order id - no personal data). Kept 12+ months.
- **Review:** a scheduled review of the audit log and the scan reports every 14 days; findings are fixed or documented in docs/security/reviews/.
- **Penetration test:** annual; the first is the CodeQL + dependency review above, plus an external test each year.
