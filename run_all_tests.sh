#!/bin/bash

# Ensure we are inside our project directory root context
cd "$(dirname "$0")"

REPORT_FILE="security_report.txt"
ZAP_HTML_REPORT="docs/zap_vulnerability_report.html"

# DYNAMIC PARSING: Extract Target App URL and ZAP proxy settings straight from the .env file
if [ -f .env ]; then
    TARGET_APP_URL=$(grep -E "^JUICE_SHOP_URL=" .env | cut -d'=' -f2- | tr -d '\r')
    ZAP_HOST=$(grep -E "^ZAP_PROXY_HOST=" .env | cut -d'=' -f2 | tr -d '\r')
    ZAP_PORT=$(grep -E "^ZAP_PROXY_PORT=" .env | cut -d'=' -f2 | tr -d '\r')
fi

# Clean up hash-routing URL anchors to show a clean Base Target App URL in reports
CLEAN_BASE_URL=$(echo "$TARGET_APP_URL" | sed 's/\/#\/login//g')

# Fallback values if environment configurations return an empty string
ZAP_HOST=${ZAP_HOST:-127.0.0.1}
ZAP_PORT=${ZAP_PORT:-8080}
CLEAN_BASE_URL=${CLEAN_BASE_URL:-"Dynamic Lab Environment Target"}

clear
echo "======================================================================"
echo "          🔒 APPSEC AUTOMATION SUITE: REGRESSION PIPELINE 🔒          "
echo "======================================================================"

# 1. Start OWASP ZAP in Headless Daemon Mode matching your target environment parameter
echo "[*] Launching headless OWASP ZAP core engine on dynamic target: $ZAP_HOST:$ZAP_PORT..."
zaproxy -daemon -host "$ZAP_HOST" -port "$ZAP_PORT" -config api.disablekey=true > /dev/null 2>&1 &
ZAP_PID=$!

echo "[*] Waiting for ZAP proxy initialization (15-second grace period)..."
sleep 15

# Initialize clean format logs using ONLY the dynamic values read from your env file
echo "======================================================================" > $REPORT_FILE
echo "          🔒 APPLICATION SECURITY AUTOMATED RECOGNITION REPORT         " >> $REPORT_FILE
echo "======================================================================" >> $REPORT_FILE
echo "Generated On: $(date)" >> $REPORT_FILE
echo "Target Target Application: $CLEAN_BASE_URL" >> $REPORT_FILE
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

# Automated Sync Wait Verification Loop for Passive Scanning Completion
echo "[*] Selenium automation complete. Waiting for passive scans to settle..."
while true; do
    RECORDS=$(curl -s "http://$ZAP_HOST:$ZAP_PORT/JSON/pscan/view/recordsToScan/")
    COUNT=$(echo "$RECORDS" | grep -o -E '"recordsToScan":"?[0-9]+"' | grep -o -E '[0-9]+' | head -n 1)
    
    if [ -z "$COUNT" ] || [ "$COUNT" -eq 0 ]; then
        echo "[+] ZAP engine queue dropped to 0 records. Processing completed!"
        break
    fi
    echo "[*] Passive queue actively processing: $COUNT records left. Waiting..."
    sleep 3
done

# 2. Extract ZAP HTML Report matching configuration tracking parameters
echo "[*] Querying ZAP Reporting Engine for dynamic HTML artifact..."
mkdir -p docs
curl -s "http://$ZAP_HOST:$ZAP_PORT/OTHER/reports/other/report/?template=traditional-html&theme=light" > $ZAP_HTML_REPORT

# 3. Gracefully terminate background ZAP process
echo "[*] Tearing down background security proxy engine..."
kill -9 $ZAP_PID

echo ""
echo "======================================================================"
echo "🏁 Execution Cycle Finished. Summary artifacts generated successfully!"
echo "👉 View text metrics: cat security_report.txt"
echo "👉 Open interactive report: xdg-open $ZAP_HTML_REPORT"
echo "======================================================================"
