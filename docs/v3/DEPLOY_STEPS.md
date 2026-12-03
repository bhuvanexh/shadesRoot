# Deploying Shades on AWS — your checklist

A step-by-step list for the owner. **Part A** you can do now. **Part B** deploys it with the Phase 13
files in `deploy/`. Tick the boxes as you go.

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
- [ ] ~~**MapTiler**~~ — no longer needed (Phase 14: our own areas and places list). Was: create a key that works server-side (the local one is rejected,
  NOTICED N59).
- [ ] **Contact email for MusicBrainz/Open Library** (`CATALOG_CONTACT`) — any address you read; they
  ask apps to identify themselves.
- [ ] *(Optional)* **Umami analytics** — free hobby plan at cloud.umami.is → add website → copy the
  script URL and website ID.
- [ ] *(Optional)* **Uptime monitor** — free UptimeRobot account; you'll add the check in Part B.

When A1–A8 are done, tell the agent: **Elastic IP, bucket name, domain**. Keys stay with you; you paste
them into the server's `.env` in B2.

---

## Part B — deploy (Phase 13)

**First on the Elastic IP, domain later.** Until you buy the domain, the site runs at
**`https://3-111-10-201.sslip.io`**: sslip.io is a free public name that points at the IP inside it, so
Caddy can get a real HTTPS certificate for it (browsers need HTTPS for "near me" location). What doesn't
work there yet: **Google sign-in** (Google refuses sslip.io addresses), so only guest sign-in works, and
**admin** waits for the domain (admin needs a Google-signed-in user). Emails are logged, not sent, until
Resend has your domain. Everything else (globes, events, profiles, guest dots, chat) works.

All server commands run over SSH as `ubuntu` (`ssh -i shades-prod.pem ubuntu@3.111.10.201`).

### B0. Before you start
- [ ] SSH works (A3). The security group `shades-web` allows **22, 80 and 443** from anywhere.
- [ ] You pushed all three repos to GitHub (root and backend on branch `v3`, frontend on `v3`), and the
  server has them in `/srv/shades`, `/srv/shades/backend`, `/srv/shades/frontend` (A5), each on `v3`:
  ```bash
  cd /srv/shades && git checkout v3 && (cd backend && git checkout v3) && (cd frontend && git checkout v3)
  ```
- [ ] The AWS command-line tool (for backups) and the role from A6:
  ```bash
  sudo snap install aws-cli --classic
  aws s3 ls s3://shades-backups-bhuvanesh-2026   # no error = the server can reach the bucket
  ```

### B1. Production settings
```bash
cd /srv/shades
cp deploy/.env.prod.example deploy/.env.prod
chmod 600 deploy/.env.prod
openssl rand -hex 48   # run twice: one value for JWT_SECRET, one for EMAIL_TOKEN_SECRET
nano deploy/.env.prod
```
Fill in: `JWT_SECRET`, `EMAIL_TOKEN_SECRET` (fresh, never your local ones), `VITE_MAPBOX_TOKEN`,
`TMDB_ACCESS_TOKEN`, `CATALOG_CONTACT`, `LISTENBRAINZ_TOKEN`, `YT_API_KEY`, `GEMINI_API_KEY`.
The address lines are already set for `3-111-10-201.sslip.io`, and the bucket name is
filled in. Leave the Google lines empty for now. Save with Ctrl+O, Enter, Ctrl+X.

In the Mapbox dashboard, add `https://3-111-10-201.sslip.io/*` to the token's URL restrictions (or the
map stays blank).

### B2. First start
```bash
cd /srv/shades && ./deploy/deploy.sh
```
The first build takes about 10 minutes on this server. It builds the website and API image, starts
MongoDB and Redis, runs the migrations, starts the API, the worker and Caddy, and waits until they're
healthy. Then open **https://3-111-10-201.sslip.io** (the first HTTPS certificate can take a minute).

If something fails: `./deploy/admin.sh logs api` (or `worker`, `caddy`) and send the agent the output.

### B3. Music index (from your laptop, once)
Copies your local music, film and book index so search works on day one. On the laptop, in PowerShell,
with the local Docker database running:
```powershell
docker exec backend-mongo-1 mongodump --nsInclude "shades.catalogitems" --nsInclude "shades.catalogcoreartists" --nsInclude "shades.catalogimportartists" --gzip --archive=/tmp/catalog.archive.gz
docker cp backend-mongo-1:/tmp/catalog.archive.gz "$HOME\Downloads\catalog.archive.gz"
scp -i "$HOME\Downloads\shades-prod.pem" "$HOME\Downloads\catalog.archive.gz" ubuntu@3.111.10.201:~/
```
Then on the server:
```bash
cd /srv/shades && ./deploy/catalog-import.sh ~/catalog.archive.gz && rm ~/catalog.archive.gz
```
It replaces only the catalogue (no users, shades or events come across) and clears what local testing
left in it: typed "add as text" items and the pick and trending counts.

### B4. Backups
```bash
cd /srv/shades && ./deploy/backup.sh          # one now, to check it works
crontab -e                                     # add the line below, save
30 3 * * * /srv/shades/deploy/backup.sh >> /home/ubuntu/backup.log 2>&1
```
Nightly at 3:30 IST to `s3://shades-backups-bhuvanesh-2026/mongo/`; the bucket deletes copies after 14
days. To restore one (replaces the live data, asks first):
`./deploy/admin.sh restore shades-YYYY-MM-DD-HHMM.archive.gz`.

### B5. Checks on the IP address (phone and laptop)
- [ ] `https://3-111-10-201.sslip.io` loads with a padlock; `http://` redirects to `https://`
- [ ] Guest sign-in works; claiming a dot works; "near me" asks for location
- [ ] People globe and Events globe load; Plans panel, a profile, a group page
- [ ] Music, film and book search find things
- [ ] /b/ chat delivers live between two browsers; a fist bump shows a live notification
- [ ] Sharing a profile link in WhatsApp shows a preview card
- [ ] `https://3-111-10-201.sslip.io/api/v1/health` answers `ok`

### B6. When you have the domain
1. A7 (Cloudflare, origin certificate) and A8 (Google sign-in, Mapbox, Resend for the domain).
2. Put the certificate files on the server: `deploy/certs/origin.pem` and `deploy/certs/origin.key`
   (`chmod 600 deploy/certs/origin.key`).
3. In `deploy/.env.prod`: `SITE_ADDRESS=shadesofdelhi.com, www.shadesofdelhi.com`,
   `CADDYFILE=Caddyfile.cloudflare`; `CORS_ORIGIN`, `APP_PUBLIC_URL`, `API_PUBLIC_URL` to
   `https://shadesofdelhi.com`; `VITE_API_URL=https://shadesofdelhi.com/api/v1`; `GOOGLE_CLIENT_ID` and
   `VITE_GOOGLE_CLIENT_ID`; `EMAIL_TRANSPORT=resend`, `RESEND_API_KEY`, `EMAIL_FROM`.
4. `./deploy/deploy.sh --no-pull` (the website is rebuilt with the new address).
5. Sign in with Google on the live site, then make yourself admin:
   `./deploy/admin.sh promote <your-username>`. In `/admin`, check the eight starting **event types** (Music, Comedy, …;
   created on first start) and create the real **organising groups** (no demo people or events).
6. Run the B5 checks again on the domain, plus: Google sign-in, an email arrives, `/admin` works.

### B7. Keep it running
- [ ] Updates: push to GitHub as usual, then on the server `cd /srv/shades && ./deploy/deploy.sh`. If the
  new version doesn't come up healthy, it switches back to the previous one by itself.
- [ ] Visitor stats (Umami): create a free account at cloud.umami.is, add `shadesofdelhi.com`, and put
  the script URL and website id in `deploy/.env.prod` (`VITE_ANALYTICS_PROVIDER=umami`,
  `VITE_ANALYTICS_SRC=https://cloud.umami.is/script.js`, `VITE_ANALYTICS_SITE_ID`). In Umami enable
  the website's Share URL and paste it into `VITE_ANALYTICS_DASHBOARD_URL`. Run `./deploy/deploy.sh`
  (the website is rebuilt). The privacy policy should mention cookie-free visit counts.
- [ ] UptimeRobot (free): HTTP monitor on `/api/v1/health` every 5 minutes, email alerts.
- [ ] After the first night, check the bucket has a backup; do one test restore with the agent.
- [ ] Check *Billing → Credits* monthly; the spend limit stops new launches if credits run out.
- [ ] Disk: `df -h /` now and then (Docker images; `deploy.sh` prunes old ones).

### B8. AI event drafts (Phase 31)
1. On the server: `openssl rand -hex 32`, and put the value in `deploy/.env.prod` as `SECRETS_KEY=`.
   Keep it: if it changes, every AI key saved in the panel has to be pasted again.
2. `./deploy/deploy.sh`.
3. In `/admin?tab=ai`, add providers in the order you want them tried (for example Gemini, then Groq,
   then OpenRouter): paste each key and press **Test**. Test lists the models that key can use, so
   pick from it with Edit if the default model name has changed. The `GEMINI_API_KEY` already in
   `.env.prod` runs last either way.
4. In `/admin?tab=drafts`, press **New draft from a post**, paste a caption (and the post's link and
   screenshots), and check the draft before publishing.

### B9. Instagram watching (Phase 32)
1. In developers.facebook.com, open your app → App settings → Basic: copy the **App ID** and the
   **App Secret** (press Show).
2. In Graph API Explorer, pick the app, press **Generate Access Token**, tick your Page and Instagram
   account, keep the four permissions (plus `business_management` if your Page belongs to a business
   portfolio). Copy the token.
3. In `/admin?tab=ai`, in the **Instagram** card, paste the three and press **Connect Instagram**.
   It shows "Connected as @…" and starts scanning your groups; drafts appear in a few minutes.
4. After that the server checks every group at 09:00, 14:00 and 20:00 IST by itself.
