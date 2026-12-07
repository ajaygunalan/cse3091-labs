# Lab 1 · Version C: AWS EC2

[← Lab 1 start](README.md)

Your rented computer: an **EC2 instance**. EC2 (Elastic Compute Cloud) is Amazon Web Services' service for renting virtual machines by the hour. This is real IaaS: the machine gets a **public IP address** that anyone can open.

## Part A · Start your cloud computer

### Step 1 · Open the AWS console
Pick the way your teacher gives you:
- **AWS Academy (no card):** open the invite email from `notifications@instructure.com` → **Get Started**. Then at [awsacademy.com/LMS_Login](https://www.awsacademy.com/LMS_Login) → **Student Login** → your course → **Modules** → **Launch AWS Academy Learner Lab** → **Start Lab**. When the dot turns green, click **AWS**.
- **Your own AWS account** (needs a card): sign in at [console.aws.amazon.com](https://console.aws.amazon.com).

✅ Checkpoint: you see the AWS Console home page.

### Step 2 · Pick the region
Top-right, next to your name, choose the region:
- AWS Academy: **US East (N. Virginia)**, the region Learner Lab allows.
- Own account: **Asia Pacific (Mumbai)**.

📖 A region is a group of AWS data centres in one area. Your machine runs there.

### Step 3 · Launch a virtual machine
In the search bar type **EC2** → open it → **Launch instance**. Fill in:

| Setting | Choose |
|---|---|
| Name | `ticket-rush-1` |
| Application and OS image | **Ubuntu** (Ubuntu Server 24.04 LTS) |
| Instance type | **t3.micro** (or t2.micro if t3 is not offered) |
| Key pair | **Proceed without a key pair** (you will connect from the browser) |
| Network settings | ✅ Allow SSH traffic from Anywhere · ✅ **Allow HTTP traffic from the internet** |
| Storage | leave as it is (8 GiB) |

Click **Launch instance**, then **View all instances**.

📖 An instance is one rented virtual machine. "Allow HTTP" opens door (port) 80 so anyone can see your web page.

✅ Checkpoint: your instance shows **Running**, and after a minute or two **2/2 checks passed**.

## Part B · Look inside it

### Step 4 · Connect from the browser
Tick your instance → **Connect** → tab **EC2 Instance Connect** → **Connect**.

✅ Checkpoint: a black terminal opens with a prompt like `ubuntu@ip-172-31-…:~$`.

### Step 5 · Ask the machine about itself
Type each command and write down the numbers:
```bash
uname -a
nproc
free -h
df -h /
```
📖 `uname` shows the OS (Linux) · `nproc` the vCPUs (virtual CPUs, usually 2) · `free -h` the memory (about 1 GB) · `df -h /` the disk (about 8 GB). These are exactly what you chose when you launched it.

## Part C · Put Ticket Rush's page on the internet

### Step 6 · Install nginx
```bash
sudo apt-get update
sudo apt-get install -y nginx
```
📖 nginx (a web server) sends web pages to anyone who asks. On Ubuntu it starts by itself.

✅ Checkpoint: `systemctl is-active nginx` prints `active`.

### Step 7 · Put YOUR Ticket Rush page in place
```bash
git clone https://github.com/ajaygunalan/cse3091-labs
bash cse3091-labs/labs/lab-01-rent-a-computer/make-page.sh
curl -s http://localhost | head -5
```
The script asks your **name** and **register number** and puts them on the page.

✅ Checkpoint: HTML that includes `<title>Ticket Rush`.

### Step 8 · Open it from anywhere
Back in the EC2 console, select your instance and copy its **Public IPv4 address**. Open `http://` followed by that address on your **phone** (type `http://`, not `https://`).

✅ Checkpoint: your page opens with your name and a QR code. Anyone can scan that QR code to open it. This is your **live link**: a real machine in an Amazon data centre, reachable by anyone.

## Next
➡️ Go back to **[Lab 1 start → Part D](README.md#part-d--look-closer-compute-storage-network-everyone)** and do Parts D, E, F, then Submit.

## Before you leave the lab: stop paying
A running instance keeps using credit or money every hour.
1. After your teacher has checked your link: select the instance → **Instance state** → **Terminate (delete) instance**.
2. AWS Academy: also click **End Lab**.

✅ Checkpoint: the instance shows **Terminated**.
