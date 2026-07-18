#!/bin/bash

# Ensure we are inside our project directory root context
cd "$(dirname "$0")"

REPORT_FILE="security_report.txt"
ZAP_HTML_REPORT="docs/zap_vulnerability_report.html"

clear
echo "======================================================================"
echo "          🔒 APPSEC AUTOMATION SUITE: REGRESSION PIPELINE 🔒          "
echo "======================================================================"

# 1. Start OWASP ZAP in Headless Daemon Mode
echo "[*] Launching headless OWASP ZAP core engine in background..."
# -daemon starts ZAP without GUI, -config disables the API key for easier local testing
zaproxy -daemon -port 8080 -config api.disablekey=true > /dev/null 2>&1 &
ZAP_PID=$!

echo "[*] Waiting for ZAP proxy initialization (15-second grace period)..."
sleep 15

# Initialize clean format logs
echo "======================================================================" > $REPORT_FILE
echo "          🔒 APPLICATION SECURITY AUTOMATED RECOGNITION REPORT         " >> $REPORT_FILE
echo "======================================================================" >> $REPORT_FILE
echo "Generated On: $(date)" >> $REPORT_FILE
echo "Target Environment VM: http://192.168.64.24:3000" >> $REPORT_FILE
echo "----------------------------------------------------------------------" >> $REPORT_FILE

echo "----------------------------------------------------------------------"
echo "👉 RUNNING TEST CASE 02: SENSITIVE DATA EXPOSURE (JWT LEAK)"
echo "----------------------------------------------------------------------"
echo "## TEST CASE 02: SENSITIVE DATA EXPOSURE (JWT LEAK)" >> $REPORT_FILE
JWT_LOGS=$(python3 tests/test_jwt_leak.py 2>&1)
echo "$JWT_LOGS"

if echo "$JWT_LOGS" | grep -q "CRITICAL APPSec FAILURE"; then
    echo "STATUS: 🔴 FAILED (Vulnerability Active)" >> $REPORT_FILE
else
    echo "STATUS: 💚 PASSED (Secure)" >> $REPORT_FILE
fi
echo "----------------------------------------------------------------------" >> $REPORT_FILE

echo "----------------------------------------------------------------------"
echo "👉 RUNNING TEST CASE 05: BROKEN OBJECT LEVEL AUTHORIZATION (IDOR)"
echo "----------------------------------------------------------------------"
echo "## TEST CASE 05: BROKEN OBJECT LEVEL AUTHORIZATION (IDOR/BOLA)" >> $REPORT_FILE
IDOR_LOGS=$(python3 tests/test_basket_idor.py 2>&1)
echo "$IDOR_LOGS"

if echo "$IDOR_LOGS" | grep -q "CRITICAL APPSec FAILURE"; then
    echo "STATUS: 🔴 FAILED (Vulnerability Active)" >> $REPORT_FILE
else
    echo "STATUS: 💚 PASSED (Secure)" >> $REPORT_FILE
fi
echo "======================================================================" >> $REPORT_FILE

# 2. Extract OWASP ZAP HTML Report via REST API call
echo "[*] Selenium automation complete. Querying ZAP API for HTML vulnerability report..."
mkdir -p docs
curl -s "http://127.0.0" > $ZAP_HTML_REPORT

# 3. Gracefully terminate background ZAP process
echo "[*] Tearing down background security proxy engine..."
kill -9 $ZAP_PID

echo ""
echo "======================================================================"
echo "🏁 Execution Cycle Finished. Summary artifacts generated successfully!"
echo "👉 View text metrics: cat security_report.txt"
echo "👉 Open interactive report: xdg-open $ZAP_HTML_REPORT"
echo "======================================================================"
