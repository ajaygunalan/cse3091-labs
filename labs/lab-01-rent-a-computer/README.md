# Lab 1 · Put a web page on a rented cloud computer

**Today:** rent a Linux computer in the cloud, look inside it, install a web server, and put Ticket Rush's first page on it.

[← Back to the start page](../../README.md)

## Step 0 · Pick your version
All three teach the same thing. Use the one your teacher names.

| Version | Your rented computer | Sign in with | Public link? | Sheet |
|---|---|---|---|---|
| **A** | GitHub Codespaces | GitHub account | ✅ yes | **[Open A](codespaces.md)** |
| **B** | Google Cloud Shell | personal Gmail | ❌ only you can see it | **[Open B](google-cloud-shell.md)** |
| **C** | AWS EC2 (Amazon's rented virtual machines) | AWS Academy invite, or your own AWS account | ✅ yes, a real public IP | **[Open C](aws-ec2.md)** |

Every version has the same parts:

| | What you do |
|---|---|
| Part A | Start your cloud computer (your version's sheet) |
| Part B | Look inside it: CPUs, memory, disk (your version's sheet) |
| Part C | Put the page on the internet (your version's sheet) |
| [Part D](#part-d--compare-prices-everyone) | Compare prices at AWS, Azure, Google (below, everyone) |
| [Submit](#submit) | Send your link or screenshot and answers (below) |

## Part D · Compare prices (everyone)
Your machine is one rented computer. Find the same kind of machine at the three big providers. You only read their public price pages; no account is needed.

| | Your machine | AWS EC2 | Microsoft Azure | Google Cloud |
|---|---|---|---|---|
| Price page | A: [Codespaces billing](https://docs.github.com/en/billing/concepts/product-billing/github-codespaces) · B: free · C: see AWS EC2 | [EC2 on-demand](https://aws.amazon.com/ec2/pricing/on-demand/) | [Linux VMs](https://azure.microsoft.com/en-in/pricing/details/virtual-machines/linux/) | [VM pricing](https://cloud.google.com/compute/vm-instance-pricing) |
| Smallest machine with 2 vCPUs: its name | | | | |
| Memory (GB) | from Part B | | | |
| Price per hour (USD), Mumbai region where offered | | | | |
| Free tier (what, how long) | | | | |

📖 vCPU = one virtual CPU, a share of a real core. Every provider rents the same three things you measured in Part B: CPU, memory, disk.

✅ Checkpoint: your table has a name and a price in every cell.

## Result questions (graded)
Answer in 1–3 lines each.
1. Look at the service-model picture (Handbook Fig 3.1, p. 66). Which layers did **you** manage in this lab, and which did the provider manage? Why does that make this IaaS (Infrastructure as a Service: you rent raw machines)?
2. If Ticket Rush used PaaS (Platform as a Service: you bring only code) instead, which of your steps (install nginx, start it, copy the page) would disappear? What would SaaS (Software as a Service: you just use the app) remove?
3. Name the five NIST cloud actors (consumer, provider, carrier, broker, auditor) in what you just did. Who or what plays each role? Write "nobody yet" if a role is empty.
4. From your Part D table: which provider would you pick to run Ticket Rush, and why? Give one reason that is not the price.
5. Nobody bought this machine. Using Capex→Opex, explain in one line why that suits an app that is quiet most days and swamped at 10:00:00 on sale day.

## Submit
Through the Google Form ([TODO: LA1 form link](https://forms.gle/TODO-LA1)):
- **Version A or C:** your **public link** (keep the machine running until your teacher checks it). **Version B:** a **screenshot** of the page with the URL bar visible;
- your machine's numbers (CPUs, memory, disk);
- your Part D table (a screenshot is fine);
- your answers to the Result questions.

Labs 1 and 2 are graded together as **LA1**.

## 📚 Reading for this lab
All pages below are in the Module 1 reading PDF (`module-1-introduction-to-cloud-ecosystem.pdf`).
- Raj, *Cloud Enterprise Architecture*: Ch 2 pp. 41–50 (why cloud, Capex→Opex, elasticity; **Fig 2.1, the cloud stack, p. 45**) and Ch 3 pp. 82–85.
- *Solutions Architect's Handbook*, 3rd ed.: Ch 3 pp. 63–71 (public cloud, who manages what, cloud-native).
- NIST SP 800-145, *The NIST Definition of Cloud Computing* (free): pp. 2–3, the five characteristics and service models.
- NIST SP 500-292, *Cloud Computing Reference Architecture* (free): pp. 3–9, the five cloud actors.
