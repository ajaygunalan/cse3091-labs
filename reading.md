# Reading list (before CAT 1)

Read the pages for a lab **before** that lab. Page numbers are for the editions named here.

- **Raj** = Pethuru Raj, *Cloud Enterprise Architecture*, the prescribed text.
- **Handbook** = *Solutions Architect's Handbook*, 3rd ed. (2024). Page numbers are the book's printed pages.

## Module 1 · Introduction to Cloud Ecosystem (Labs 1–2)
- **Raj, Ch 2, pp. 42–50.** Why companies move to the cloud: Capex→Opex and elasticity. Your Lab 1 answers lean on this.
- **Raj, Ch 2, Fig 2.1 (the cloud stack), p. 45.** The layer picture you use to say who manages what in IaaS, PaaS and SaaS.
- **Raj, Ch 3, pp. 83–84.** Service infrastructures and cloud infrastructures (the dynamic data centre): what actually sits under the machine you rent in Lab 1.
- **Handbook, Ch 3, pp. 65–72.** Public cloud and cloud-native in modern terms; explains why Lab 2's one-command setup matters.
- **NIST SP 500-292, *Cloud Computing Reference Architecture* (free, nist.gov).** The source of the five actors (consumer, provider, carrier, broker, auditor) you name in Lab 1.

## Module 4 · Cloud Data Architecture (Lab 5)
- **Raj, Ch 6, pp. 183–212.** Big-data infrastructure, IOA (Information-Oriented Architecture), BI middleware and data integration: the exact terms you map your dashboard onto.
- **Handbook, Ch 12, pp. 349–375.** How today's cloud data platforms do the same job, so you can name the managed services that replace your PostgreSQL + Metabase.

## Module 5 · Cloud Technology Architecture (Lab 5)
- **Raj, Ch 7, pp. 227–264.** Cloud types, connected clouds, cloud bursting, the broker, appliances and deployment strategy: the vocabulary for Lab 5's last three questions.
- **Handbook, Ch 2, pp. 31–45.** Scaling and high availability as design principles; why scaling out beats scaling up.
- **Handbook, Ch 6, pp. 199–203.** Load balancers and auto-scaling in practice: what your nginx and manual `--scale` would become in a real cloud.
- **Alex Xu, "Scale From Zero To Millions Of Users" (ByteByteGo, free online).** One story from a single server to many: the clearest picture of what Lab 5 does.
