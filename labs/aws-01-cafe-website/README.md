# AWS Lab 1 · A café website that takes orders

[← All labs](../../README.md) · [▶ Watch the animation](https://claude.ai/artifact/7AdLCcxVES35FRbDijB9h1)

A café wants customers to order online. In this lab you rent a computer from Amazon, and it becomes the café's website.

You type **one small command at a time**. After each command, check what you see. Then go on.

## The whole picture

![The customer orders on your computer in Virginia. The computer shows its badge to open the safe with the password. A photo of the computer makes a copy in Oregon.](pictures/whole-picture.svg)

| Step | What you do |
|---|---|
| 0 | Install the tools |
| 1 | Get your key |
| 2 | Build a firewall |
| 3 | Rent a computer that becomes the café website |
| 4 | Put the password in a safe |
| 5 | Give the computer a badge, so it can open the safe |
| 6 | Copy the website to Oregon |
| 7 | Clean up |

**You need:** a Linux PC and about 60 minutes. Accept the **AWS Academy** invitation in your VIT email first.

---

## Step 0 · Install the tools (only once)

![You type a command. Your PC sends it to Amazon's computers.](pictures/step-0.svg)

The **terminal** is a window where you type commands. You type one line, press `Enter`, and the computer does it.

**0.1** Open the terminal: press `Ctrl` + `Alt` + `T`.

**0.2** Try your first command. Type this and press `Enter`:
```bash
ls
```
`ls` means **list**: show me the files that are here. **You see:** the names of your files and folders.

**0.3** Download the lab files:
```bash
git clone https://github.com/ajaygunalan/cse3091-labs
```
`git clone` means **download a copy**. **You see:** `Receiving objects: 100%`.

It says `already exists`? You have the files from before. That is fine: go on.

**0.4** Look again:
```bash
ls
```
**You see:** a new folder, `cse3091-labs`.

**0.5** Go into the folder of this lab:
```bash
cd ~/cse3091-labs/labs/aws-01-cafe-website
```
`cd` means **change directory**: go into this folder. A directory is a folder.

**0.6** Get the newest files:
```bash
git pull
```
**You see:** `Already up to date`, or a list of new files.

**0.7** Install the AWS tool:
```bash
bash install-tools.sh
```
`bash` means **run this file**. The file downloads and installs the tool for you.

**You see:** two ✅ lines. If you see ❌, read the line and call your teacher.

**0.8** Close the terminal. Open a new one.

**0.9** A new terminal always starts in your home folder. So go into the lab folder again:
```bash
cd ~/cse3091-labs/labs/aws-01-cafe-website
```
> [!IMPORTANT]
> Do **0.9** every time you open a new terminal.

---

## Step 1 · Get your key (every class)

![Copy your key from the AWS Academy website and paste it in your terminal. AWS says: I know you.](pictures/step-1.svg)

AWS must know who you are. So AWS Academy gives you a key. It works for one class only.

**1.1** Open the lab page and log in: **[Café lab on AWS Academy](https://awsacademy.instructure.com/courses/203000/assignments/2472735)**

**1.2** Click **Start Lab**. Wait until the dot beside **AWS** is **green**. It can take 10 minutes.

**1.3** Click **AWS Details**. Then click **Show** beside "AWS CLI".

**1.4** Copy the whole text, from `[default]` to the end.

**1.5** In the terminal, type:
```bash
bash new-key.sh
```
**1.6** Paste your key: `Ctrl` + `Shift` + `V`. Press `Enter`. Then press `Ctrl` + `D`.

**You see:** `✅ Your key works.` Now you are inside AWS.

> [!CAUTION]
> The key is like a password. Do not give it to anyone. Do not put it on GitHub.

---

## Step 2 · Build a firewall

![The customer enters through door 80, which is open. A bad visitor finds the other doors closed.](pictures/step-2.svg)

A firewall is a guard. It keeps every door of your computer closed. You will open one door for the customers.

**2.1** Make the firewall:
```bash
aws ec2 create-security-group --group-name cafe-web --description "cafe firewall"
```

| Part | Meaning |
|---|---|
| `aws ec2` | Talk to the part of AWS that rents computers |
| `create-security-group` | Make a firewall |
| `--group-name cafe-web` | Its name is `cafe-web` |
| `--description "cafe firewall"` | A note for yourself |

**You see:** a code that starts with `sg-`. That is your firewall.

**2.2** Open door 80. Websites use door 80:
```bash
aws ec2 authorize-security-group-ingress --group-name cafe-web --protocol tcp --port 80 --cidr 0.0.0.0/0
```

| Part | Meaning |
|---|---|
| `authorize-security-group-ingress` | Let visitors in |
| `--group-name cafe-web` | At this firewall |
| `--protocol tcp --port 80` | Through door 80 |
| `--cidr 0.0.0.0/0` | From anywhere in the world |

**You see:** `True`. The door is open.

---

## Step 3 · Rent a computer that becomes the café website

![Your order form and to-do list rent a new, empty computer. It does the list by itself and becomes the café website. Home works, Menu shows an error.](pictures/step-3.svg)

Renting a computer is like ordering in a restaurant. You fill in an **order form**. A new computer is empty, so you also give it a **to-do list**. Both are ready for you.

**3.1** Read the order form:
```bash
cat virginia.yaml
```
`cat` means **show me this file**. (It has nothing to do with cats.)

**You see:** which system, how big, how many, which firewall, and the name `cafe-dev`.

**3.2** Read the to-do list:
```bash
cat install-cafe.sh
```
**You see:** four jobs. You don't need to understand each line.
1. Install a web server and a database.
2. Download the café's website.
3. Fill the database with the menu.
4. Put the pages where customers can see them.

**3.3** Send the order:
```bash
aws ec2 run-instances --cli-input-yaml file://virginia.yaml --user-data file://install-cafe.sh --query "Instances[0].InstanceId"
```

| Part | Meaning |
|---|---|
| `aws ec2 run-instances` | Rent a computer |
| `--cli-input-yaml file://virginia.yaml` | Here is my order form |
| `--user-data file://install-cafe.sh` | Here is its to-do list |
| `--query "Instances[0].InstanceId"` | Show me only its ID |

**You see:** a code that starts with `i-`. This is the **ID** of your computer.

**3.4** Ask where your computer is:
```bash
bash status.sh
```
**You see:** its name, its **ID** and its **web** address. Use this command whenever you need them.

**3.5** Wait 2 minutes. Then open the **web** address in your browser.

**You see:** the café's home page. Your computer is a website now!

**3.6** Click **Menu**.

**You see:** an error. Why? The menu is in the database, and the website **does not know the password** of the database. Step 4 fixes that.

---

## Step 4 · Put the password in a safe

![You put the password in the safe. Your computer is not allowed to open it.](pictures/step-4.svg)

You could write the password in the website's code. But then everyone who reads the code knows it. So AWS has a **safe** for passwords. It is called **Secrets Manager**.

**4.1** Put the café's seven settings in the safe. One of them is the password:
```bash
bash make-secrets.sh us-east-1
```
`us-east-1` is AWS's name for **Virginia**. Your computer is there.

**You see:** seven ✅ lines.

**4.2** Look in the safe:
```bash
aws secretsmanager list-secrets --query "SecretList[].Name"
```
**You see:** seven names, such as `/cafe/dbPassword`.

**4.3** Refresh the **Menu** page.

**You see:** still an error! The password is in the safe. But your computer is **not allowed to open the safe**. Step 5 fixes that.

---

## Step 5 · Give the computer a badge

![You give the badge to your computer. It opens the safe, and the Menu page works.](pictures/step-5.svg)

In an office, a badge opens doors. In AWS, a badge is called a **role**. AWS Academy made one for you: `CafeRole`. It opens the safe.

**5.1** Give the badge to your computer. Put your ID in place of `PASTE-ID` (`bash status.sh` shows it):
```bash
aws ec2 associate-iam-instance-profile --iam-instance-profile Name=CafeRole --instance-id PASTE-ID --query "IamInstanceProfileAssociation.State"
```

| Part | Meaning |
|---|---|
| `associate-iam-instance-profile` | Give a badge to a computer |
| `--iam-instance-profile Name=CafeRole` | This badge |
| `--instance-id` | This computer |

**You see:** `associating`.

**5.2** Wait 30 seconds. Refresh the **Menu** page.

**You see:** croissants, coffee and prices. **The café is open!**

**5.3** Order something. Then click **Order History**.

**You see:** your order. The database remembers it.

---

## Step 6 · Copy the website to Oregon

![Take a photo of your computer, send it to Oregon, and rent a new computer from it.](pictures/step-6.svg)

The café wants to try new ideas, but it must not break the real website. So it needs **two** websites.

You don't install everything again. You take a **photo** of the whole computer and make a second computer from it. AWS calls this photo an **image**.

**6.1** Take the photo. Put your ID in place of `PASTE-ID`:
```bash
aws ec2 create-image --name cafe-image --instance-id PASTE-ID --query ImageId
```
**You see:** a code that starts with `ami-`. This is the **photo ID**. Write it down.

It says `Duplicate`? You took a photo before. Write `cafe-image-2` in place of `cafe-image`, here and in 6.3.

**6.2** Wait until the photo is ready. Put your photo ID in place of `PASTE-PHOTO-ID`:
```bash
aws ec2 wait image-available --image-ids PASTE-PHOTO-ID
```
**You see:** nothing for a few minutes. When you can type again, it is ready.

**6.3** Send the photo to Oregon. AWS's name for Oregon is `us-west-2`:
```bash
aws ec2 copy-image --name cafe-image --source-region us-east-1 --region us-west-2 --source-image-id PASTE-PHOTO-ID --query ImageId
```
**You see:** a **new** `ami-` code. This is the **Oregon photo ID**. Write it down.

**6.4** Wait until it arrives:
```bash
aws ec2 wait image-available --region us-west-2 --image-ids PASTE-OREGON-PHOTO-ID
```
It says `Max attempts exceeded`? The photo needs more time. Run the same command again.

**6.5** Oregon does not know your firewall. Make one there:
```bash
aws ec2 create-security-group --region us-west-2 --group-name cafe-web --description "cafe firewall"
```

**6.6** Open door 80 there:
```bash
aws ec2 authorize-security-group-ingress --region us-west-2 --group-name cafe-web --protocol tcp --port 80 --cidr 0.0.0.0/0
```

**6.7** Oregon has its own safe. Fill it:
```bash
bash make-secrets.sh us-west-2
```

**6.8** Read the order form for Oregon:
```bash
cat oregon.yaml
```
**You see:** almost the same form. It has the name `cafe-prod`, and it already asks for the **badge**.

**6.9** Send the order, with your photo:
```bash
aws ec2 run-instances --region us-west-2 --cli-input-yaml file://oregon.yaml --image-id PASTE-OREGON-PHOTO-ID --query "Instances[0].InstanceId"
```

| Part | Meaning |
|---|---|
| `--region us-west-2` | In Oregon |
| `--cli-input-yaml file://oregon.yaml` | Here is my order form |
| `--image-id` | Start from this photo |

It needs no to-do list, because everything is in the photo.

**You see:** an ID that starts with `i-`.

**6.10** Wait 2 minutes. Then type:
```bash
bash status.sh
```
**You see:** two computers, one in `us-east-1` and one in `us-west-2`.

**6.11** Open the **web** address of the Oregon computer. Click **Menu**, and order something.

**You did it.** The café has two websites, in two places.

**Think:** Order History in Oregon also shows your first order from Virginia. Why?

---

## Submit

Send these through your teacher's form:
1. A screenshot of `bash status.sh` with both computers.
2. A screenshot of **Order History** in Oregon.
3. Your answer in 2 lines: in 4.3 the password was already in the safe. Why did Menu still fail?

---

## Step 7 · Clean up, or start again

![start-again.sh deletes everything you made. Then you can practise again from Step 2.](pictures/step-7.svg)

**7.1** This deletes your computers, your firewalls and what is in the safes:
```bash
bash start-again.sh
```
**7.2** Type `yes` and press `Enter`.

**You see:** `us-east-1 is clean` and `us-west-2 is clean`. Your photos stay until you click **End Lab**.

- **Want to practise again?** Go back to **Step 2**. You can do this as many times as you like.
- **Finished?** Click **End Lab** on the lab page.

---

## Stuck?

| You see | Do this |
|---|---|
| `aws: command not found` | Close the terminal, open a new one, and do 0.9 |
| `No such file or directory` | You are in the wrong folder. Do 0.9 |
| `❌ This is an old key` | Reload the lab page. Copy the key again. Do 1.5 |
| `ExpiredToken` or `UnauthorizedOperation` | Your key is old. Do Step 1 again |
| `already exists` or `Duplicate` | You made it before. Run `bash start-again.sh`, then start at Step 2 |
| `InvalidInstanceID` or `InvalidAMIID` | Check the ID that you pasted. Did you leave the word `PASTE` in? |
| The website does not open | Wait one more minute. The address must start with `http://`, not `https://` |
| Menu still fails after Step 5 | Wait one minute and refresh |
| The dot stays yellow for more than 15 minutes | Click **End Lab**, wait 5 minutes, and click **Start Lab** |

---

<sub>The café story and the café website come from the AWS Academy Cloud Architecting course, Module 5. The website is downloaded from AWS and is not part of this repo.</sub>
