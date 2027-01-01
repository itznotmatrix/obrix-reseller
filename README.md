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
