# Obrix.Cloud — Reseller Panel V10

A hosting reseller management platform developed by Obrix.Cloud.

## System Requirements

- Ubuntu VPS
- Root or sudo access
- Git
- Python 3
- Python virtual environment
- Nginx

## Installation Guide

### 1. Install dependencies

```bash
apt update && apt upgrade -y
apt install -y git python3 python3-pip python3-venv nginx
```

### 2. Clone the repository

```bash
git clone https://github.com/itznotmatrix/obrix-reseller.git /opt/obrix-reseller
cd /opt/obrix-reseller
```

For private repositories, configure authorized GitHub SSH access first.

### 3. Install the panel

```bash
ls -la
```

If a compatible fresh installation script is included, run:

```bash
bash install.sh
```

Do not use an upgrade-only installer on a fresh server.

### 4. Configuration

- Configure the panel domain.
- Configure the required API integrations.
- Configure environment variables.
- Configure Nginx and SSL.
- Keep all credentials private.

## Service Management

Start the panel:

```bash
systemctl start obrix-reseller
```

Stop the panel:

```bash
systemctl stop obrix-reseller
```

Restart the panel:

```bash
systemctl restart obrix-reseller
```

Check status:

```bash
systemctl status obrix-reseller
```

View live logs:

```bash
journalctl -u obrix-reseller -f
```

## Updating

Back up your configuration and database before updating.

```bash
cd /opt/obrix-reseller
git pull
```

Follow the release-specific upgrade instructions.

## Security

- Never expose API keys.
- Enable HTTPS.
- Maintain regular backups.
- Keep dependencies updated.

## Official Links

- Website: https://obrix.cloud
- Billing: https://obrix.cloud/client
- GitHub: https://github.com/itznotmatrix/obrix-reseller

---

Developed and maintained by **Obrix.Cloud**.


---

A self-hosted Flask workspace for hosting providers and resellers. It includes orders, inventory, customer accounts, staff access, prepaid credits and support tickets.

## Installation on Ubuntu 24.04

Use a fresh server or isolated staging host. Run these commands as root. If you already use the V10 systemd service, skip the fresh install and see **V11 upgrade**. Keep your production environment, database, provider files and backup copies outside Git.

### 1. Install packages and clone

Use an SSH key authorized for this repository. Replace the Git hostname with your SSH alias if needed.

```bash
apt-get update
apt-get install -y git python3-venv python3-pip nginx certbot python3-certbot-nginx
git clone git@github.com:itznotmatrix/obrix-reseller.git /opt/obrix-reseller
cd /opt/obrix-reseller
test -f providers.py && test -f templates/main.html && test -f app.py
```

Stop if any file is missing. The backend requires the original providers.py with its inventory function. Use the matching source from the working installation.

### 2. Set up the runtime

```bash
cd /opt/obrix-reseller
id obrixreseller >/dev/null 2>&1 || useradd --system --home /var/lib/obrix-reseller --shell /usr/sbin/nologin obrixreseller
install -d -m 700 -o obrixreseller -g obrixreseller /var/lib/obrix-reseller
python3 -m venv venv
if test -f requirements.txt; then venv/bin/pip install -r requirements.txt; fi
venv/bin/pip install Flask gunicorn pyotp requests segno
venv/bin/python -c 'from providers import inventory'
```

Install any extra dependencies required by your provider adapter before continuing. Leave source files owned by root and readable by the service account.

### 3. Create private configuration once

```bash
(
set -eu
umask 077
test ! -e /etc/obrix-reseller.env
test ! -e /etc/obrix-panels.json
printf '{}\n' >/etc/obrix-panels.json
chown root:obrixreseller /etc/obrix-panels.json
chmod 640 /etc/obrix-panels.json
cat >/etc/obrix-reseller.env <<CONFIG
DEMO=0
DATABASE=/var/lib/obrix-reseller/panel.sqlite
PANELS=/etc/obrix-panels.json
SESSION_KEY=$(python3 -c 'import secrets; print(secrets.token_hex(48))')
CONFIG
)
```

An empty JSON object starts with no inventory providers. Keep SESSION_KEY stable between restarts. Never use demo mode in production.

### 4. Create the first owner

```bash
cd /opt/obrix-reseller
systemd-run --wait --collect --pty -p User=obrixreseller -p WorkingDirectory=/opt/obrix-reseller -p EnvironmentFile=/etc/obrix-reseller.env /opt/obrix-reseller/venv/bin/python app.py init
```

The account name is Owner. Choose a password of at least 14 characters. Add the private key to a time-based authenticator and enter its current six-digit code. Keep this terminal private. Run init only once. Additional owners can be invited through Settings.

### 5. Run with systemd

```bash
cat >/etc/systemd/system/obrix-reseller.service <<'UNIT'
[Unit]
Description=Obrix Cloud reseller workspace
After=network-online.target

[Service]
User=obrixreseller
Group=obrixreseller
WorkingDirectory=/opt/obrix-reseller
EnvironmentFile=/etc/obrix-reseller.env
ExecStart=/opt/obrix-reseller/venv/bin/gunicorn --workers 2 --bind 127.0.0.1:5088 app:app
Restart=on-failure
UMask=0077
NoNewPrivileges=yes
PrivateTmp=yes

[Install]
WantedBy=multi-user.target
UNIT
systemctl daemon-reload
systemctl enable --now obrix-reseller
curl --retry 8 --retry-connrefused -fsS -o /dev/null http://127.0.0.1:5088/login
```

### 6. Connect a domain with HTTPS

Set DNS for reseller.obrix.cloud to the server first. Substitute your own domain if needed. For Cloudflare Tunnel, route the public HTTPS hostname to http://127.0.0.1:5088 and skip this direct Nginx example. Use HTTPS in the browser because session cookies require it.

```bash
cat >/etc/nginx/sites-available/obrix-reseller <<'NGINX'
server {
 listen 80;
 server_name reseller.obrix.cloud;
 location / {
  proxy_pass http://127.0.0.1:5088;
  proxy_set_header Host $host;
  proxy_set_header X-Forwarded-Proto $scheme;
  proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
 }
}
NGINX
ln -s /etc/nginx/sites-available/obrix-reseller /etc/nginx/sites-enabled/obrix-reseller
nginx -t && systemctl reload nginx
certbot --nginx -d reseller.obrix.cloud
```

### 7. Optional Discord sign-in

Register https://reseller.obrix.cloud/oauth/discord/callback under OAuth2 redirects in the Discord Developer Portal. If hosting on another domain, update discord_url in app.py to match. Add RESELLER_DISCORD_ID and RESELLER_DISCORD_SECRET to the private systemd environment file, one NAME=value per line. Use the application secret, not a bot token. Restart the service. Sign in with your password first, then connect Discord in Settings. Linked Discord sign-ins also require a fresh authenticator code.

## V11 upgrade

Check app.py for qr11. If absent, the repository is still on V10. The separate V11 update package installs local QR generation, the new template and styles on a running V10 instance. Run bash R11/install.sh from the extracted package. The update includes a local copy of Segno with its license. This guide alone does not update the application.

Open Settings → Authenticator app. Choose Set up authenticator or Replace authenticator. Confirm your identity. Scan the private QR code or expand manual setup, then confirm the code from the new app within ten minutes. Keep the old entry until you confirm. After saving, sign in again with a fresh code. For new invitations use Activate an invitation on the sign-in page. Never post QR screenshots, private setup keys or invitation tokens.

## Maintenance

```bash
systemctl status obrix-reseller --no-pager
journalctl -u obrix-reseller -n 50 --no-pager
systemctl restart obrix-reseller
```

Keep private backups of the SQLite database using SQLite backup, environment file and provider configuration. Test restoration in isolation. Check time synchronization if codes consistently fail. Wait for the next code when the current one was already used. Do not post service logs without checking for private information.

## Business features
## First use

1. Use a staging copy before real money or servers. Leave Automation rules on Manual. Check owner and reseller views, sign-in, MFA, account isolation and requests. Existing V8 assignments have no automatic billing.
2. Wallet is a private INR credit ledger. Owners post credits after independently confirming payment and can enter corrections as a debit or credit. There is no payment gateway or automatic bank verification. Use a reason on every entry. Reports show service sales less refunds and manually entered expenses, excluding deposits. An order is counted when debited, including pending deployments. Totals are lifetime and charts are UTC. Wallet invoices open in a separate page. Use Print / Save PDF in the browser. These are transaction records without tax calculation.
3. Team grants named permission sets to existing reseller accounts. Support can read/reply to all tickets, reports can see all transaction entries, inventory can see all resources, announcements can publish globally. Only owners can edit balances, roles and automation. Security lists signed-in browsers since V9 with activity within the last hour. Revoke a browser or use Settings to sign out everywhere.
4. Tickets are internal between accounts and staff. Inbox shows account events and announcements. Do not include secrets in tickets or announcements.
5. An owner can place a PNG/WebP/JPG in the app static directory, e.g. /static/team.png. Set the logo, name, accent and optional approved hostname in Branding. To connect a domain, first arrange DNS, TLS and a reverse proxy forwarding the original Host header to the same service, restrict accepted hosts, then add the lowercase hostname and numeric account ID to domains. Branding is visual. Hostnames do not create separate databases or restrict account access. Discord OAuth uses reseller.obrix.cloud and its host-only session. Use the main hostname for OAuth. Custom domains support password login.

## Optional private integrations

Credentials stay on the VPS. The app reads /etc/obrix-reseller-v9.json. No file is needed for manual use. Create an empty config.example.json containing {} in a private directory, then run as root:

```bash
group=$(ps -o group= -p "$(systemctl show obrix-reseller -p MainPID --value)" | xargs)
test -e /etc/obrix-reseller-v9.json || install -m640 -o root -g "$group" config.example.json /etc/obrix-reseller-v9.json
```

Use the actual Gunicorn worker group if different. Only grant read access to the service. Edit a private copy, validate JSON and install atomically. Do not place keys in public files, screenshots or chat. A configuration example follows. Replace all placeholders. Omit unused entries.

```json
{
 "domains": {"partners.example.com": 2},
 "webhook": "",
 "panels": {
  "GP": {
   "url": "https://gp.obrix.cloud",
   "application": "APPLICATION_API_KEY",
   "client": "CLIENT_API_KEY",
   "users": {"2": 42},
   "suspend": false
  }
 },
 "templates": {
  "1": {
   "panel": "GP",
   "body": {
    "egg": 1,
    "docker_image": "REPLACE_WITH_EGG_IMAGE",
    "startup": "REPLACE_WITH_EGG_STARTUP",
    "environment": {},
    "limits": {"memory": 2048, "swap": 0, "disk": 10240, "io": 500, "cpu": 100},
    "feature_limits": {"databases": 0, "backups": 1, "allocations": 1},
    "deploy": {"locations": [1], "dedicated_ip": false, "port_range": []}
   }
  }
 }
}
```

GP must be the exact existing panel name. Pterodactyl requires numeric application server IDs in inventory. Verify this before enabling controls. Map reseller IDs to Pterodactyl user IDs. The example maps reseller 2 to provider user 42, not to their end customer. Template keys are local plan IDs. Provide your actual egg, required environment, allocation policy, startup and limits. Use a dedicated client account with permission to control the servers. The application key creates servers and resolves IDs. Console opens the provider's authenticated console. Resource graphs collect samples only while you view the service. Never put a client token in the browser.

For staff Discord alerts, put a private Discord webhook URL in webhook. This is separate from Discord OAuth. Staff receive order, ticket, renewal, announcement and suspension notices including account numbers. Enabling it also forwards unsent events from the past day. Disable by clearing the value. Failed posts may retry.

## Automation and failure handling

Use one inexpensive test plan and a test account first. Rules are per plan. A new request must explicitly opt into wallet charges. Manual requests, insufficient funds and unavailable pools stay pending without billing. A manual assignment remains unbilled. Pool rules assign a clean, pre-existing asset to the reseller panel record only. They do not create a VM, wipe storage, transfer credentials or change provider ownership. Reserve only appropriate resources. Sync within 60 minutes and release a reservation before manual assignment. Virtualizor, Proxmox and cPanel retain the existing sync/assignment flow.

The creation rule uses Pterodactyl only. It debits the wallet and queues a creation request. A background thread starts on the first HTTP request after each worker restart. A local file lock keeps one worker processing each cycle. Allow roughly a minute. Keep Gunicorn running, and monitor the queue, systemd and worker logs. This is an in-process worker for one VPS, not a durable external task scheduler. For a missing mapping or ambiguous failure, check the provider for external ID obrix-ORDERNUMBER. Do not retry blindly. If no server exists, confirm and refund in Automation. Sending orders are held at least ten minutes before refund. If a server exists after a timeout, reconcile it manually with the provider before cancelling. No automatic retry on ambiguous creation.

New automatic leases renew every 30 days from wallet credit. A reminder is generated within 72 hours of expiry. Wallet lets the billed account switch auto-renew off. No renewal or insufficient balance marks the lease expired. Remote suspension only runs on mapped Pterodactyl panels with boolean suspend set true. Otherwise the remote service keeps running. Active inventory counts include assigned but expired resources. Owners can restore expired/suspended leases with customer approval and balance. Checking or Check provider states require manual investigation before further billing. Disabling a plan rule stops new automatic orders only. It does not cancel existing leases. Review all active leases before changing infrastructure or rolling back.

