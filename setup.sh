#!/bin/bash

echo "[*] Starting CTF Environment Setup..."

# ==========================================
# 1. SUID Configuration (find binary)
# ==========================================
echo "[*] Setting SUID bit on /usr/bin/find..."
chmod u+s /usr/bin/find

# ==========================================
# 2. Vulnerable Cron Job Configuration
# ==========================================
echo "[*] Creating vulnerable cleanup script..."
SCRIPT_PATH="/usr/local/bin/cleanup.sh"

cat << 'EOF' > $SCRIPT_PATH
#!/bin/bash
# Dummy cleanup task
echo "Cleaning up temp files..." > /dev/null
EOF

# Make the script writable by everyone (www-data)
chmod 777 $SCRIPT_PATH
echo "[+] Created $SCRIPT_PATH with 777 permissions."

echo "[*] Configuring the cron schedule..."
CRON_FILE="/etc/cron.d/cleaning"

# Tell cron to run the script every minute as the 'root' user
echo "* * * * * root $SCRIPT_PATH" > $CRON_FILE
chmod 0644 $CRON_FILE
echo "[+] Created cron configuration at $CRON_FILE."

# ==========================================
# 3. Flag Generation & Placement
# ==========================================
echo "[*] Generating unique CTF flags..."

# Generate random MD5 hashes for the flags
USER_HASH=$(echo "user_$RANDOM$(date)" | md5sum | awk '{print $1}')
ROOT_HASH=$(echo "root_$RANDOM$(date)" | md5sum | awk '{print $1}')

# Setup the www-data (User) Flag
USER_FLAG_PATH="/var/www/html/flag.txt"
mkdir -p /var/www/html
echo "FLAG{$USER_HASH}" > $USER_FLAG_PATH
chown www-data:www-data $USER_FLAG_PATH
chmod 444 $USER_FLAG_PATH
echo "[+] User flag placed at $USER_FLAG_PATH"

# Setup the Root Flag
ROOT_FLAG_PATH="/root/flag.txt"
mkdir -p /root
echo "FLAG{$ROOT_HASH}" > $ROOT_FLAG_PATH
chown root:root $ROOT_FLAG_PATH
chmod 400 $ROOT_FLAG_PATH
echo "[+] Root flag placed at $ROOT_FLAG_PATH"

# ==========================================
# 4. Remove Apache Namespace / Sandbox Isolation
# ==========================================
echo "[*] Disabling Apache systemd home/root directory isolation..."
mkdir -p /etc/systemd/system/apache2.service.d/

cat << 'EOF' > /etc/systemd/system/apache2.service.d/override.conf
[Service]
ProtectHome=no
InaccessiblePaths=
ReadOnlyPaths=
EOF

# Reload systemd and restart Apache to apply the fix immediately
systemctl daemon-reload
systemctl restart apache2
echo "[+] Apache sandbox override applied and service restarted."

# ==========================================
# Output generated flags for the CTF Creator
# ==========================================
echo ""
echo "=== GENERATED FLAGS FOR YOUR RECORDS ==="
echo "User Flag: FLAG{$USER_HASH}"
echo "Root Flag: FLAG{$ROOT_HASH}"
echo "========================================"
echo "[*] Setup complete! Your CTF box is ready."