# Deploying Online Mobile Store to Amazon EC2 (Ubuntu + Gunicorn + Nginx)

This guide walks through deploying the project on a single **Amazon EC2** Ubuntu instance using **Gunicorn**, **Nginx**, **SQLite** (`backend/db.sqlite3`), and local **media/static** storage.

---

## 1. Launch an EC2 Instance

1. Open the **AWS Console** -> **EC2** -> **Launch Instance**.
2. Choose **Ubuntu Server 24.04 LTS** (or **22.04 LTS**), `64-bit (x86)`.
3. Instance type: `t3.micro` (or `t2.micro` — Free Tier eligible).
4. Create or select an SSH **Key Pair** (`.pem` file).
5. **Network / Security Group** — allow inbound traffic on:
   - **SSH (22)**: Your IP (`My IP`)
   - **HTTP (80)**: Anywhere (`0.0.0.0/0`)
   - **HTTPS (443)**: Anywhere (`0.0.0.0/0`) *(optional, for SSL later)*
6. Storage: `16 GB` or `20 GB` `gp3` (default `8 GB` also works, `16+ GB` leaves comfortable headroom).
7. Click **Launch Instance** and note your **Public IPv4 address** (referred to below as `<EC2_IP>`).

---

## 2. Upload the Project to EC2

From Windows PowerShell in your project folder (`c:\Users\jimab\OneDrive\Desktop\online_mobile_store`):

### Option A: Upload via `scp` (no GitHub repo needed)

First, create a clean archive excluding your Windows `venv`:

```powershell
tar --exclude="venv" --exclude=".venv" --exclude="__pycache__" --exclude="online mobile store" -czvf online_mobile_store.tar.gz .
scp -i "C:\path\to\your-key.pem" online_mobile_store.tar.gz ubuntu@<EC2_IP>:/home/ubuntu/
```

Then SSH into your EC2 instance and extract it:

```bash
ssh -i /path/to/your-key.pem ubuntu@<EC2_IP>
mkdir -p /home/ubuntu/online_mobile_store
tar -xzvf /home/ubuntu/online_mobile_store.tar.gz -C /home/ubuntu/online_mobile_store
rm /home/ubuntu/online_mobile_store.tar.gz
```

*(Option B: If you push the repo to GitHub, SSH into EC2 and `git clone <repo-url> /home/ubuntu/online_mobile_store`. Note that `.gitignore` ignores `.env`, `venv/`, and `backend/staticfiles/`, while `backend/db.sqlite3` and `frontend/media/` remain included unless you choose to exclude them.)*

---

## 3. Run the Automated EC2 Setup Script

On the EC2 instance:

```bash
cd /home/ubuntu/online_mobile_store
sed -i 's/\r$//' deploy/ec2/setup_ec2.sh
chmod +x deploy/ec2/setup_ec2.sh
./deploy/ec2/setup_ec2.sh
```

What `setup_ec2.sh` does:
1. Installs `python3`, `python3-venv`, `python3-pip`, `nginx`, and `git`.
2. Creates `/home/ubuntu/online_mobile_store/venv` and installs `requirements.txt` (Django, Pillow, Gunicorn, WhiteNoise).
3. Creates `.env` from `.env.example`, generates a fresh `DJANGO_SECRET_KEY`, and auto-fills your EC2 public IP.
4. Runs `python manage.py migrate --noinput` and `python manage.py collectstatic --noinput`.
5. Sets directory/file permissions for `ubuntu:www-data` so Gunicorn can write to `backend/db.sqlite3` and `frontend/media/`, and Nginx can serve `/static/` and `/media/`.
6. Installs and starts the systemd service (`/etc/systemd/system/online_mobile_store.service`) and Nginx site (`/etc/nginx/sites-available/online_mobile_store`).

> **Note:** If you started with an empty database (no `backend/db.sqlite3` uploaded), seed sample products and demo users on EC2:
> ```bash
> cd /home/ubuntu/online_mobile_store/backend
> ../venv/bin/python seed_data.py
> sudo chown ubuntu:www-data db.sqlite3
> sudo chmod 664 db.sqlite3
> sudo systemctl restart online_mobile_store
> ```
> Remember to change the default `admin` password (`admin123`) after logging in at `/admin/` or `/dashboard/`.

---

## 4. Verify the Deployment

1. Open `http://<EC2_IP>/` in your browser.
2. Check that product images (`/media/...`) and CSS/JS (`/static/...`) load properly.
3. Verify the services on EC2 if needed:

```bash
sudo systemctl status online_mobile_store
sudo systemctl status nginx
```

If you need to update `.env` (for example, to add a custom domain name):

```bash
nano /home/ubuntu/online_mobile_store/.env
sudo systemctl restart online_mobile_store
```

---

## 5. Optional: Enable HTTPS with a Domain Name (Let's Encrypt)

Once you point a domain (e.g., `store.example.com`) to `<EC2_IP>`:

1. Update `/etc/nginx/sites-available/online_mobile_store` -> set `server_name store.example.com;`.
2. Update `/home/ubuntu/online_mobile_store/.env`:
   ```env
   DJANGO_ALLOWED_HOSTS=store.example.com,<EC2_IP>,localhost,127.0.0.1
   DJANGO_CSRF_TRUSTED_ORIGINS=https://store.example.com
   DJANGO_USE_HTTPS=True
   ```
3. Install Certbot and issue a free SSL certificate:
   ```bash
   sudo apt-get install -y certbot python3-certbot-nginx
   sudo certbot --nginx -d store.example.com
   sudo systemctl restart online_mobile_store
   ```

---

## Troubleshooting

- **Gunicorn application logs:**
  ```bash
  sudo journalctl -u online_mobile_store -n 100 --no-pager
  ```
- **Nginx error logs:**
  ```bash
  sudo tail -n 100 /var/log/nginx/error.log
  ```
- **CSRF 403 error on login/checkout:** Ensure `DJANGO_CSRF_TRUSTED_ORIGINS` in `.env` includes the exact scheme + host you use in the browser (e.g., `http://<EC2_IP>` or `https://store.example.com`), then run `sudo systemctl restart online_mobile_store`.
- **SQLite `attempt to write a readonly database`:** Re-run:
  ```bash
  sudo chown ubuntu:www-data /home/ubuntu/online_mobile_store/backend /home/ubuntu/online_mobile_store/backend/db.sqlite3
  sudo chmod 775 /home/ubuntu/online_mobile_store/backend
  sudo chmod 664 /home/ubuntu/online_mobile_store/backend/db.sqlite3
  sudo systemctl restart online_mobile_store
  ```
