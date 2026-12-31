# AWS Lab 1 · A café website that takes orders: EC2, Secrets Manager and a copy in a second Region

[← All labs](../../README.md)

A café wants customers to order online. Its page must change with every order, so a plain file is not enough. It needs a *dynamic website*: a program that builds each page, and a *database* that remembers the orders.

You rent a computer on the real AWS, called an *EC2 instance*, and install the website on it. The database password does not belong in the code, so you keep it in *Secrets Manager*, AWS's safe for passwords.

Last, you copy the whole machine to another *Region*, a group of AWS data centres in another part of the world. Now the café has one website for testing and one for customers.

**You do everything in the terminal.** You use the AWS Academy website only to start the lab and copy your key.

## The whole picture

```mermaid
flowchart LR
  PC["Your PC<br>aws commands + ssh"]
  B["Customer's browser"]
  subgraph E["Region us-east-1 (Virginia)"]
    subgraph M1["cafe-dev (EC2)"]
      W1["Web server + café app"] --> D1[("Database")]
    end
    S1["Secrets Manager"]
  end
  subgraph O["Region us-west-2 (Oregon)"]
    M2["cafe-prod (EC2)<br>a copy"]
    S2["Secrets Manager"]
  end
  PC --> M1
  B --> W1
  M1 -- "password?" --> S1
  M1 -. "image (AMI)" .-> M2
  M2 -- "password?" --> S2
```

| Word | What it is |
|---|---|
| **EC2 instance** | A computer you rent from AWS |
| **Security group** | Its firewall: which doors (ports) are open |
| **Key pair** | Your login key for that computer |
| **Secrets Manager** | A safe for passwords |
| **IAM role** | A badge that lets a machine use other AWS services |
| **AMI** | A saved copy of a whole machine |
| **Region** | A group of AWS data centres, such as Virginia or Oregon |

**You need:** a Linux PC, about 60 minutes, and your AWS Academy invitation accepted. Copy each command exactly. Do not go on until you see the check.

---

## Step 0 · Install the tools (once per computer)

Open a terminal (`Ctrl`+`Alt`+`T`) and paste:
```bash
git clone https://github.com/ajaygunalan/cse3091-labs ~/cse3091-labs 2>/dev/null || git -C ~/cse3091-labs pull
bash ~/cse3091-labs/labs/aws-01-cafe-website/install-tools.sh
```
- Line 1 gets the lab files. If you have them already, it updates them.
- Line 2 checks `curl`, `unzip` and `ssh`, and installs the AWS CLI (the `aws` command). You need no admin password.

> 🍎 Mac: run `brew install awscli` first.

Check: you see three ✅ lines. **Close the terminal and open a new one.**

## Step 1 · Start the lab and connect your key

AWS must know who you are. AWS Academy gives you a key that works for this lab session only.

**On the website:**
1. Log in to AWS Academy. Open **Modules → Module 5 → Challenge (Cafe) lab: Creating a Dynamic Website for the Café**.
2. Click **Start Lab**. Wait until the dot beside **AWS** is **green**.
3. Click **AWS Details**, then **Show** beside "AWS CLI". Copy the whole text, from `[default]` to the end.

**In the terminal:** type this line and press `Enter`.
```bash
mkdir -p ~/.aws && chmod 700 ~/.aws && cat > ~/.aws/credentials
```
Now paste the key (`Ctrl`+`Shift`+`V`), press `Enter`, then press `Ctrl`+`D`. `cat >` saves what you paste in the file `~/.aws/credentials`.

Ask AWS who you are:
```bash
chmod 600 ~/.aws/credentials
aws sts get-caller-identity
```
Check: you see `"Account"` with 12 digits, and `voclabs` in the last line. You are in.

> [!CAUTION]
> The key is a password. Do not share it, and never put it on GitHub. It stops working when the session ends: next time, do Step 1 again.

## Step 2 · Rent a computer

First, a login key and a firewall. The firewall opens two doors: 22 for you (SSH), and 80 for customers (web).
```bash
mkdir -p ~/cafe && cd ~/cafe
aws ec2 create-key-pair --key-name cafe-key --query KeyMaterial --output text > cafe-key.pem
chmod 600 cafe-key.pem
SG=$(aws ec2 create-security-group --group-name cafe-web --description "Cafe website" --query GroupId --output text)
aws ec2 authorize-security-group-ingress --group-id $SG --protocol tcp --port 22 --cidr 0.0.0.0/0 --query Return
aws ec2 authorize-security-group-ingress --group-id $SG --protocol tcp --port 80 --cidr 0.0.0.0/0 --query Return
```
- `create-key-pair` makes the key and saves it in `cafe-key.pem`. `chmod 600` lets only you read it.
- `SG=$(…)` makes the firewall and remembers its ID.
- `authorize-security-group-ingress` opens one door. `0.0.0.0/0` = from anywhere.

Check: the last two lines each print `true`.

Now rent the machine:
```bash
aws ec2 run-instances --instance-type t3.small --key-name cafe-key --security-group-ids $SG \
  --image-id resolve:ssm:/aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64 \
  --tag-specifications 'ResourceType=instance,Tags=[{Key=Name,Value=cafe-dev},{Key=Lab,Value=cafe}]' \
  --query 'Instances[0].InstanceId' --output text
```
- `t3.small` = a small machine: 2 CPUs, 2 GB memory.
- `--image-id resolve:ssm:…al2023…` = the newest Amazon Linux.
- `--tag-specifications` gives it the name `cafe-dev`.

You see a code that starts with `i-`. Wait 30 seconds, then ask for its address:
```bash
bash ~/cse3091-labs/labs/aws-01-cafe-website/status.sh
```
Check: `cafe-dev (us-east-1) running`, with a **login** line and a **web** line. Run this command whenever you need them.

**Problem →** Open the web address. Nothing answers: the machine is empty. It needs a **web server**.

## Step 3 · A web server and a database

Copy the **login** line from the check above and run it. Type `yes` if it asks. Your prompt changes to `ec2-user@…`: you are on the rented machine.

```bash
sudo dnf install -y -q httpd php php-mysqlnd mariadb105-server unzip
sudo systemctl enable --now httpd mariadb
echo '<h1>Hello from the café</h1>' | sudo tee /var/www/html/index.html
```
- `httpd` is the web server (Apache). `php` runs the café's program. `mariadb` is the database.
- `systemctl enable --now` starts them now, and after every restart.
- `/var/www/html` is the folder that the web server gives out.

Check: refresh the web address. You see **Hello from the café**. Use `http://`, not `https://`.

**Problem →** This page is a plain file. It cannot take an order. It needs the **café app**.

## Step 4 · Install the café app

You are still on the rented machine:
```bash
curl -fsSO https://raw.githubusercontent.com/ajaygunalan/cse3091-labs/main/labs/aws-01-cafe-website/install-cafe.sh
bash install-cafe.sh
```
The script downloads the café app from AWS, copies its pages into the web folder, and creates the database with the menu.

Check: `✅ The café app is installed: 9 products on the menu`. Open your web address with `/cafe/` at the end. The café's home page opens.

**Problem →** Click **Menu**. It fails. The app does not know the database password. It looks in **Secrets Manager**, and the safe is empty.

## Step 5 · Put the password in the safe

Open a **second terminal, on your PC**. Keep the first one.
```bash
bash ~/cse3091-labs/labs/aws-01-cafe-website/make-secrets.sh us-east-1
aws secretsmanager list-secrets --query 'SecretList[].Name'
```
The script runs `aws secretsmanager create-secret` seven times: one for each setting, such as the database name, user and password.

Check: you see seven names that start with `/cafe/`.

**Problem →** Refresh **Menu**. It still fails! The password is in the safe, but the machine is not allowed to open it. It needs a **badge**.

## Step 6 · Give the machine a badge (IAM role)

AWS Academy made a badge for you, called `CafeRole`. It can read secrets. Give it to your machine:
```bash
ID=$(aws ec2 describe-instances --filters Name=tag:Name,Values=cafe-dev Name=instance-state-name,Values=running --query 'Reservations[0].Instances[0].InstanceId' --output text)
aws ec2 associate-iam-instance-profile --instance-id $ID --iam-instance-profile Name=CafeRole --query 'IamInstanceProfileAssociation.State'
```
You see `"associating"`. Wait 30 seconds, then refresh **Menu**.

Check: you see croissants, coffee and prices. Order something, then open **Order History**: your order is there. **The café is open.**

**Problem →** The café wants to try new ideas without breaking the real site. It needs **two** websites.

## Step 7 · Copy the machine to Oregon

You do not install everything again. You save the machine as an image (AMI), copy the image to Oregon, and start a new machine from it. On your PC:
```bash
AMI=$(aws ec2 create-image --instance-id $ID --name cafe-image --query ImageId --output text)
aws ec2 wait image-available --image-ids $AMI
AMI2=$(aws ec2 copy-image --region us-west-2 --source-region us-east-1 --source-image-id $AMI --name cafe-image --query ImageId --output text)
aws ec2 wait image-available --region us-west-2 --image-ids $AMI2 && echo "The image is in Oregon"
```
- `create-image` saves the machine. It restarts, so the website stops for a moment.
- `copy-image` sends the image to Oregon. An image lives in one Region only.
- `wait` waits until AWS is ready. Both waits together take several minutes.

Oregon knows nothing about your firewall or your secrets. Make them there too, then start the copy:
```bash
SG2=$(aws ec2 create-security-group --region us-west-2 --group-name cafe-web --description "Cafe website" --query GroupId --output text)
aws ec2 authorize-security-group-ingress --region us-west-2 --group-id $SG2 --protocol tcp --port 22 --cidr 0.0.0.0/0 --query Return
aws ec2 authorize-security-group-ingress --region us-west-2 --group-id $SG2 --protocol tcp --port 80 --cidr 0.0.0.0/0 --query Return
bash ~/cse3091-labs/labs/aws-01-cafe-website/make-secrets.sh us-west-2
aws ec2 run-instances --region us-west-2 --image-id $AMI2 --instance-type t3.small --security-group-ids $SG2 \
  --iam-instance-profile Name=CafeRole \
  --tag-specifications 'ResourceType=instance,Tags=[{Key=Name,Value=cafe-prod},{Key=Lab,Value=cafe}]' \
  --query 'Instances[0].InstanceId' --output text
```
This time the machine gets its badge at the start: `--iam-instance-profile`.

Wait one minute, then run `status.sh` again:
```bash
bash ~/cse3091-labs/labs/aws-01-cafe-website/status.sh
```
Check: you see two machines, `cafe-dev` in Virginia and `cafe-prod` in Oregon. Open the Oregon address with `/cafe/` at the end, and order something.

**Think:** your first order is in Oregon's **Order History** too, but a new order in Oregon is not in Virginia. Why?

## Submit

Through your teacher's form, send:
1. A screenshot of the terminal with the output of `status.sh`.
2. A screenshot of **Order History** in Oregon.
3. In 2–3 lines: why did **Menu** fail in Step 5, although the password was already in the safe?

## Start again, or clean up

Did something go wrong, or do you want to practise again? Delete everything you made, in both Regions:
```bash
bash ~/cse3091-labs/labs/aws-01-cafe-website/start-again.sh
```
Type `yes`. Then go back to Step 2.

Before you leave, run it once more, then click **End Lab** on the website.

## Stuck?

| You see | Do this |
|---|---|
| `aws: command not found` | Close the terminal and open a new one. Still there? Run Step 0 again |
| `Unable to locate credentials` | Do Step 1 again |
| `ExpiredToken` or `InvalidClientTokenId` | Your key is old. Click **Start Lab**, then copy the new key (Step 1) |
| `"Account": "000000000000"` | You are talking to the old simulator. Open a new terminal, or run Step 0 again |
| `InvalidKeyPair.Duplicate` or `InvalidGroup.Duplicate` | You did Step 2 before. Run `start-again.sh`, then Step 2 |
| `Permission denied (publickey)` | Use `ec2-user@`, and the key `~/cafe/cafe-key.pem` |
| `ssh` waits and nothing happens | Wait 30 seconds and try again. Still nothing? Your network may block port 22: call your teacher |
| The page does not open | Use `http://`, not `https://`. Check that door 80 printed `true` |
| **Menu** still fails after Step 6 | Wait one minute and refresh |
| `CafeRole` is invalid | The lab is not ready, or it is another lab. The dot must be green, in the **café** lab |
| The dot stays yellow, or the lab says "failed" | Click **End Lab**, wait 5 minutes, then **Start Lab** |

---

<sub>The café story and the app come from the AWS Academy Cloud Architecting course (Module 5). The app is downloaded from AWS and is not part of this repo.</sub>
