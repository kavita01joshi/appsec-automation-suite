# 🔒 Automated AppSec Security Regression Testing Suite

A professional DevSecOps automation framework engineered to extend standard functional QA testing into automated security regression pipelines. This framework automatically coordinates headless security scanning proxies with Selenium automated test scripts to intercept, decode, and assert against OWASP Top 10 vulnerabilities.

## 🚀 Key Architectural Features
*   **Modular Architecture (POM Variant):** Built a reusable authentication and interaction library (`auth_helper.py`) utilizing **Explicit Waits** and **JavaScript DOM injection overrides** to gracefully handle and dismiss UI overlays (cookie consent models, layout notifications).
*   **Cryptographic Failure Assertion (OWASP A05):** Programmatically scrapes browser session storage targets, decodes base64 JWT tokens, parses payload claims matrices, and asserts against active database password hash leaks.
*   **API Boundary Penetration (OWASP API 1 - BOLA/IDOR):** Injects browser-level asynchronous JavaScript fetches to simulate unauthorized lateral resource indexing checks against protected endpoint layers (`/rest/basket/2`).
*   **DevSecOps Pipeline Orchestration:** Features a unified master bash core shell workflow orchestrator (`run_all_tests.sh`) that spins up headless **OWASP ZAP Daemons**, routes cross-platform **ARM64 Chromium** automation traffic through proxy listeners, and automatically compiles custom engineering execution reports alongside interactive **HTML Vulnerability Artifacts**.

## 📁 Repository Layout
```text
appsec-automation-suite/
├── .env                        # Local target environmental variables (Git ignored)
├── .gitignore                  # Git privacy rule mappings
├── run_all_tests.sh            # Master pipeline orchestration bash driver
├── security_report.txt         # Automated text compliance handoff report
├── docs/
│   ├── SECURITY_TEST_CASES.md  # Detailed manual security bug logging registry
│   └── zap_vulnerability_report.html # Interactive scanned HTML report asset
└── tests/
    ├── auth_helper.py          # Reusable browser interaction module library
    ├── test_basket_idor.py     # Independent API access authorization validation rule
    └── test_jwt_leak.py        # Cryptographic user storage validator script
```

## ⚙️ How To Execute the Framework Local Pipeline
1. Ensure your isolated virtual python development environment sandbox is fully triggered active:
   ```bash
   source env/bin/activate
   ```
2. Fire off the complete integrated runtime cycle orchestrator block:
   ```bash
   ./run_all_tests.sh
   ```
3. Read the extracted engineering backlog logs:
   ```bash
   cat security_report.txt
   ```
