# Deploying Shades on AWS — your checklist

A step-by-step list for the owner. **Part A** you can do now. **Part B** needs the Phase 13 deploy files
(Dockerfile, compose, `deploy.sh`, backups), which the agent builds next. Tick the boxes as you go.

AWS consoles change their wording now and then; the flow stays the same. **Region everywhere: Asia
Pacific (Mumbai) `ap-south-1`** (top-right region picker in the console).

Costs: about **$18–19 a month** (t4g.small server ~$12, public IP ~$3.6, 30 GB disk ~$3), paid from the
credits, so **₹0 for about 6 months with the full $200**.

---

## Part A — do now

### A1. Earn the other $100 of credits (≈ 30 min)

Start each activity **from the credits page** (so AWS counts it), then **delete what it created**
straight after it shows "Completed". Leftovers cost money.

- [ ] **Set up a cost budget (AWS Budgets)** — do this first. *Billing and Cost Management → Budgets →
  Create budget → Monthly cost budget*, amount **$20**, alerts to your email at 50%, 80% and 100%.
  Keep this one; it's our safety net.
- [ ] **Create your first DynamoDB table** — any name, partition key `id` (String), defaults. Once the
  activity shows Completed: **delete the table**.
- [ ] **Create a web app using AWS Lambda** — follow the guided "hello world" flow it opens. When
  Completed: **delete the function** (and its function URL / API if it made one).
- [ ] **Use a foundation model in the Bedrock playground** — open the playground, pick any small,
  cheap text model (for example an Amazon Nova "Micro"/"Lite" model; request access if asked), send
  one short prompt. Costs a fraction of a cent. Nothing to delete.
- [ ] **Create an Aurora or RDS database** — **careful, this is the one that costs money if left
  running.** Choose *Standard create → PostgreSQL → Templates: Free tier*, instance `db.t4g.micro`,
  20 GB storage, **no automated backups, no Multi-AZ, no public access**. When the activity shows
  Completed: *Actions → Delete*, **untick "Create final snapshot"**, tick the acknowledgement, delete.
  Double-check under *RDS → Snapshots* that nothing remains.
- [ ] **The 6th activity** (likely "Launch an EC2 instance") — this one is our real server in A3, so
  start it from the credits page when you get there.

Check *Billing → Credits* afterwards: it should show ~$200 total.

### A2. Make sure our server size is allowed (2 min)

- [ ] *EC2 → Instances → Launch instance → Instance type*: search **t4g.small**. If the free plan
  greys it out, tell the agent (fallback: **Lightsail 2 GB plan**, ~$12/mo with IP and disk included).

### A3. Launch the server (≈ 15 min)

1. [ ] *EC2 → Key pairs → Create key pair*: name `shades-prod`, type **ED25519**, format **.pem**.
   Save the downloaded file somewhere safe (e.g. `C:\Users\<you>\.ssh\shades-prod.pem`). **It's the only
   way in.**
2. [ ] *EC2 → Instances → Launch instance*:
   - Name: `shades-prod`
   - AMI: **Ubuntu Server 24.04 LTS**, architecture **64-bit (Arm)**
   - Instance type: **t4g.small**
   - Key pair: `shades-prod`
   - Network settings → *Edit*: create a security group `shades-web` with three inbound rules:
     **SSH (22) from "My IP"**, **HTTP (80) from Anywhere**, **HTTPS (443) from Anywhere**
   - Storage: **30 GiB gp3**
   - *Launch instance*
3. [ ] *EC2 → Elastic IPs → Allocate Elastic IP address* → *Actions → Associate* → pick `shades-prod`.
   Write the IP down; it never changes now. **Send it to the agent.**
4. [ ] Lock down the key file on Windows (PowerShell):
   ```powershell
   icacls "$HOME\.ssh\shades-prod.pem" /inheritance:r /grant:r "$($env:USERNAME):R"
   ```
5. [ ] Connect (PowerShell):
   ```powershell
   ssh -i "$HOME\.ssh\shades-prod.pem" ubuntu@<ELASTIC_IP>
   ```
   Type `yes` the first time. You're in when the prompt reads `ubuntu@ip-…`.

> Your home IP may change (most Indian broadband does). If SSH stops connecting one day, edit the
> `shades-web` security group and set the SSH rule to "My IP" again.

### A4. Prepare the server (≈ 10 min, copy-paste on the server)

```bash
# Updates, and security updates applied automatically from now on
sudo apt update && sudo apt -y upgrade
sudo apt -y install unattended-upgrades git curl
sudo dpkg-reconfigure -f noninteractive unattended-upgrades

# 4 GB swap (the server has 2 GB RAM; builds and MongoDB need the headroom)
sudo fallocate -l 4G /swapfile && sudo chmod 600 /swapfile
sudo mkswap /swapfile && sudo swapon /swapfile
echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab

# Docker (official script) and permission for the ubuntu user
curl -fsSL https://get.docker.com | sudo sh
sudo usermod -aG docker ubuntu

# India time for logs and backups
sudo timedatectl set-timezone Asia/Kolkata

# Reboot so everything takes effect, then reconnect with the ssh command from A3
sudo reboot
```

After reconnecting, `docker run --rm hello-world` should print "Hello from Docker!".

- [ ] Done

### A5. Let the server read the code from GitHub (≈ 10 min)

The code lives in three private repos (root/docs, backend, frontend). The server gets one read-only
**deploy key per repo** (GitHub won't reuse one key across repos).

- [ ] Push all three repos to GitHub (private) if they aren't there yet.
- [ ] On the server, make three keys:
  ```bash
  for r in root backend frontend; do ssh-keygen -t ed25519 -N "" -C "shades-prod-$r" -f ~/.ssh/shades_$r; done
  for r in root backend frontend; do echo "== $r"; cat ~/.ssh/shades_$r.pub; done
  ```
- [ ] For each repo on GitHub: *Settings → Deploy keys → Add deploy key*, paste the matching `.pub`
  line, **leave "Allow write access" off**.
- [ ] Tell SSH which key goes with which repo (replace `<you>` and the repo names):
  ```bash
  cat >> ~/.ssh/config <<'EOF'
  Host gh-root
    HostName github.com
    User git
    IdentityFile ~/.ssh/shades_root
  Host gh-backend
    HostName github.com
    User git
    IdentityFile ~/.ssh/shades_backend
  Host gh-frontend
    HostName github.com
    User git
    IdentityFile ~/.ssh/shades_frontend
  EOF
  ```
- [ ] Clone into the same layout as your laptop:
  ```bash
  sudo mkdir -p /srv/shades && sudo chown ubuntu:ubuntu /srv/shades
  git clone gh-root:<you>/<root-repo>.git /srv/shades
  git clone gh-backend:<you>/<backend-repo>.git /srv/shades/backend
  git clone gh-frontend:<you>/<frontend-repo>.git /srv/shades/frontend
  ```

### A6. Backups bucket (≈ 10 min)

- [ ] *S3 → Create bucket*: name `shades-backups-<something-unique>`, region Mumbai, **Block all public
  access: on** (default).
- [ ] In the bucket: *Management → Create lifecycle rule* → apply to all objects → **Expire current
  versions after 14 days**.
- [ ] *IAM → Roles → Create role* → trusted entity **AWS service: EC2** → skip the permissions list →
  name `shades-backup-writer` → create. Then open the role → *Add permissions → Create inline policy →
  JSON*:
  ```json
  {
    "Version": "2012-10-17",
    "Statement": [
      { "Effect": "Allow", "Action": ["s3:PutObject", "s3:GetObject", "s3:ListBucket"],
        "Resource": ["arn:aws:s3:::shades-backups-<something-unique>",
                     "arn:aws:s3:::shades-backups-<something-unique>/*"] }
    ]
  }
  ```
  Name it `shades-backups-bucket`.
- [ ] *EC2 → Instances → shades-prod → Actions → Security → Modify IAM role* → `shades-backup-writer`.
  (The server can now write backups without any keys stored on it.)
- [ ] Send the bucket name to the agent.

### A7. Domain and Cloudflare (≈ 20 min + DNS wait)

- [ ] Buy the domain (Cloudflare Registrar sells at cost; any registrar is fine).
- [ ] Add it to Cloudflare (free plan). If bought elsewhere, change the registrar's nameservers to the
  two Cloudflare gives you, and wait for "Active".
- [ ] *DNS → Add record*: type **A**, name **@**, value **your Elastic IP**, proxy **on (orange cloud)**.
  Add another: **A**, name **www**, same IP, proxied.
- [ ] *SSL/TLS → Overview*: mode **Full (strict)**.
- [ ] *SSL/TLS → Origin Server → Create certificate*: defaults (RSA, your domain and `*.domain`, 15
  years). Copy the **certificate** and the **private key** into two text files (`origin.pem`,
  `origin.key`). Keep them private; they go on the server in Part B. (This lets the server speak HTTPS
  behind Cloudflare without certificate renewals.)
- [ ] *Network*: **WebSockets on** (it is by default). Chat and live notifications need it.

### A8. Accounts and keys for the real domain (≈ 45 min)

Collect these into a private note (not in git). `example.in` below means your domain.

- [ ] **Google sign-in** — *Google Cloud Console → APIs & Services → Credentials → Create credentials →
  OAuth client ID → Web application*. Authorized JavaScript origins: `https://example.in` and
  `https://www.example.in`. Copy the **Client ID**. Then *OAuth consent screen*: add your domain,
  privacy and terms links if asked, and **Publish app** (in "Testing" only listed test users can sign in).
- [ ] **Mapbox** — *Account → Tokens → Create a token*: default public scopes, **URL restrictions**
  `https://example.in/*` and `https://www.example.in/*`. Copy the token. (This is the main cost risk if
  the token leaks; the restriction stops that.) Optionally set a usage alert in Mapbox billing.
- [ ] **Resend (email)** — *Domains → Add domain* (e.g. `example.in` or `mail.example.in`), add the DNS
  records it shows in Cloudflare with **proxy off (grey cloud)**, wait for **Verified**. Create an API
  key. Decide the sender, e.g. `Shades <hello@example.in>`.
- [ ] **TMDb** — your existing read access token works (Settings → API).
- [ ] **ListenBrainz** — your token (Profile → User token).
- [ ] **YouTube Data API key** — Google Cloud → Credentials → API key, restricted to *YouTube Data API v3*.
- [ ] **Gemini** — API key from Google AI Studio.
- [ ] **MapTiler** (venue search) — create a key that works server-side (the local one is rejected,
  NOTICED N59).
- [ ] **Contact email for MusicBrainz/Open Library** (`CATALOG_CONTACT`) — any address you read; they
  ask apps to identify themselves.
- [ ] *(Optional)* **Umami analytics** — free hobby plan at cloud.umami.is → add website → copy the
  script URL and website ID.
- [ ] *(Optional)* **Uptime monitor** — free UptimeRobot account; you'll add the check in Part B.

When A1–A8 are done, tell the agent: **Elastic IP, bucket name, domain**. Keys stay with you; you paste
them into the server's `.env` in B2.

---

## Part B — after Phase 13 is built (the agent will update this section with final commands)

### B1. Get the deploy files
```bash
cd /srv/shades && git pull && (cd backend && git pull) && (cd frontend && git pull)
```

### B2. Fill in the production settings
- Copy `deploy/.env.prod.example` to `deploy/.env.prod` and fill it in: the keys from A8, your domain,
  the bucket name, and two fresh secrets made on the server with `openssl rand -hex 48` (one for
  `JWT_SECRET`, one for `EMAIL_TOKEN_SECRET`). Never reuse your local ones.
- Put the Cloudflare origin certificate files from A7 into `deploy/certs/origin.pem` and
  `deploy/certs/origin.key` (`chmod 600` the key).

### B3. First start
```bash
cd /srv/shades && ./deploy/deploy.sh
```
It builds the image, starts MongoDB, Redis, the API, the worker and Caddy, runs the migrations, and
waits until `https://example.in/api/v1/health` answers.

### B4. Music index
Copy your local music index to the server with the transfer script (run from your laptop; it uses the
SSH key from A3), instead of re-importing from scratch for days.

### B5. Make yourself admin, then the starting data
1. Sign in on the live site with your Google account (creates your user).
2. On the server: `./deploy/admin.sh promote <your-username>`.
3. In `/admin`: create the real **event types** and **organising groups** (production starts empty:
   no demo people, events or types). Optionally add the first events.

### B6. Launch checks (phone and laptop)
- [ ] Site loads over HTTPS on `example.in` and `www.example.in`
- [ ] Google sign-in and guest sign-in work; claiming a dot works
- [ ] People globe and Events globe load; near me, Plans panel, an event page, a group page
- [ ] /b/ chat delivers live; a fist bump shows a live notification
- [ ] An email arrives (e.g. an event submission notice to admins)
- [ ] Sharing a profile, event or test link in WhatsApp shows a preview card
- [ ] Share card downloads
- [ ] `/admin` works

### B7. Keep it running
- [ ] UptimeRobot: HTTP monitor on `https://example.in/api/v1/health` every 5 minutes, email alerts.
- [ ] After the first night, check the S3 bucket has a backup file; do one test restore with the agent.
- [ ] Updates: push to GitHub as usual, then on the server run `./deploy/deploy.sh` (it rolls back by
  itself if the new version doesn't come up healthy).
- [ ] Check *Billing → Credits* monthly.
- [ ] **Calendar reminder at month 5:** the free plan ends at 6 months (or when credits run out). Before
  then, either upgrade the account to paid (~₹1,500/month for this setup) or move to another server
  (about an hour with our scripts).
