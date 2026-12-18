# CSE3091 Cloud Ecosystem · Labs

**Lab: AB1-206**

![A concert crowd at Bridgestone Arena, Nashville](labs/lab-01-localhost-to-cloud/site/nashville-crowd.jpg)
<sub>Photo: Hart1300caleigh, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Jonas_Brothers_Nashville_Concert.jpg).</sub>

**Sabrina Carpenter Live in Nashville:** build the ticket site, scale it for the 10:00 AM rush, run it every day, then secure it and recover it when disaster hits.

### Before you start (once, on the lab PC)

Open a terminal (`Ctrl`+`Alt`+`T`) and paste:
```bash
git clone https://github.com/ajaygunalan/cse3091-labs ~/cse3091-labs
echo 'export PATH=~/cse3091-labs/bin:$PATH' >> ~/.bashrc && source ~/.bashrc
docker run --rm hello-world
bash ~/cse3091-labs/bin/lab-pull &
```
> 🍎 Mac: open a terminal with `Cmd`+`Space`, "Terminal"; in line 2, write `~/.zshrc` for `~/.bashrc` (both times)

✅ `Hello from Docker!` appears. You start Floci, the AWS simulator, in Lab 1, Step 3.

### 1 · Build it
1. 👉 **This week:** [From localhost to the cloud: web hosting, reverse proxy and database under load](labs/lab-01-localhost-to-cloud/)
2. ⏭️ **Finished Lab 1? Start this one:** [Containerising the stack: Docker, Docker Compose and PostgreSQL](labs/lab-02-containers/)
3. Concurrency control: transactions, row locks and idempotent payments

### 2 · Scale it
4. Horizontal scaling: load balancing and stateless replicas
5. Elasticity: autoscaling, a virtual waiting room and serverless functions

### 3 · Run it
6. Orchestration: Kubernetes self-healing and rolling updates
7. Continuous delivery: CI/CD with GitHub Actions and GitOps with Argo CD
8. Observability: Prometheus, Grafana, SLOs and a live sales dashboard

### 4 · Secure and recover
9. Security: HTTPS, web application firewall, bot defence and secrets
10. Disaster recovery: Infrastructure as Code with Terraform and a region failover drill

### Additional lab exercises for MLOps, CloudOps and DevOps

> [!CAUTION]
> Only these three exercises use **Windows** (or Mac). **All other labs use Linux**, because cloud servers run Linux. You need Docker Desktop only for exercise 3 here.

| | Exercise | What you do |
|---|---|---|
| 1 | [**Basic Networking, Part 1**](labs/networking-basics/README.md) | Run a web server, open it from your phone, chat between two laptops, find out why a webpage does not open |
| 2 | [**Basic Networking, Part 2**](labs/networking-basics/part-2.md) | IP addresses, ports and performance: why a website becomes slow |
| 3 | [**Basic Docker**](labs/docker-basics/README.md) | Pack your server from Part 2 into a box, start three servers from it, change it, and connect two containers |

### Other universities' cloud courses
- [IISc DS 252: Introduction to Cloud Computing](https://cds.iisc.ac.in/ds252/): containers, Kubernetes, CI/CD, Terraform, MLOps and LLMOps
- [CMU 15-319/619: Cloud Computing](https://www.cs.cmu.edu/~msakr/15619-s25/): large projects on real clouds, Spark and Kafka
- [MIT 6.5840: Distributed Systems](https://pdos.csail.mit.edu/6.824/): the theory under the cloud, with labs in Go
- [Stanford CS 40: Cloud Infrastructure](https://infracourse-web.pages.dev/info): deploying a full app on AWS step by step
