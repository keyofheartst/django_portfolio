# End-to-End Development of UIC Report System (Aug 2023 – Present)

## 1. Project Context & Problem Statement

This project was initiated to address major performance and scalability issues in a legacy insurance core system that had been in operation for more than 15 years.

Reports were generated directly inside the core system using Oracle 10g. Over time, the database schema and reporting queries became difficult to maintain due to multiple teams working on the system and heavy use of nested SQL and subqueries.

Performance issues were frequent. Reports often timed out, which caused connection pool exhaustion and so-called zombie queries where the application had already failed but database queries were still running in the background. This situation affected both application stability and database availability.

Reporting logic was originally delivered by the core system vendor. Performance problems were not treated as defects but as change requests that required additional cost. As a result, the company decided to regain control over reporting and data structures instead of relying on vendor-owned report logic.

From a functional perspective, existing reports were mainly Excel-based and not suitable for deeper analysis or dashboarding. Business users lacked flexibility and depended heavily on predefined reports.

The main goal of this project was to decouple reporting from the legacy core system, improve performance, and build a sustainable foundation for analytics.

---

## 2. Target Architecture Overview

### High-level Architecture

Oracle Core + File Extracts  
→ ETL / ELT Pipelines  
→ On-premise Data Warehouse (MySQL)  
→ Reporting & Analytics

- Metabase for internal users
- Cloud-based reporting layer for the parent company

### Data Layers

- Raw layer: 1-to-1 summarized tables extracted from source systems (not full table copies)
- Staging layer: cleaned and standardized data
- Mart layer: business-oriented schemas optimized for reporting

### Domain Separation

- Policy (core domain)
- Finance / Premium
- Claim
- Reinsurance

Policy was treated as the central domain, and other domains were designed to depend on it.

---

## 3. As a Data Engineer

### Data Modeling

The data warehouse was designed using a star schema aligned with business analysis needs rather than source system structure.

- Core fact tables: policy, premium, claim
- Major dimensions: coverage, reinsurance, product, customer, time, and supporting reference data

This model allowed flexible slicing and aggregation across multiple business dimensions.

---

### Incremental Load Strategy

Data extraction was based on update_timestamp from the source system.

Because the legacy Oracle 10g system did not support CDC, pure incremental loading was not reliable. To avoid missing late updates, pipelines were designed to always reprocess data from the current date back to the closing date of the previous accounting month.

This approach prioritized data correctness over aggressive optimization.

---

### Handling Data Consistency

Business data could be updated asynchronously across multiple tables. Instead of incremental updates at the individual record level, data was reprocessed by accounting month.

This ensured consistency across related entities, especially in cases of late-arriving data or out-of-order updates.

---

### Partitioning & Performance Optimization

Warehouse tables were partitioned by accounting month, which matched reporting requirements.

The update_timestamp field was used only for extraction logic, not for reporting semantics.

Pre-aggregation tables and materialized views were introduced to support heavy reports and reduce query execution time.

---

## 4. As a Full-stack / System Engineer

### ETL Orchestration

ETL pipelines were orchestrated using Apache Airflow with a daily DAG.

The DAG was structured into independent logical blocks, each responsible for a specific domain or transformation step.

---

### Failure Handling & Idempotency

Each block was designed to be idempotent.

When a failure occurred, only the affected block needed to be rerun instead of the entire pipeline. This significantly reduced recovery time and operational risk.

---

### Technology Choices

On-premise processing mainly used Python with Pandas.

Spark was introduced in the cloud environment where larger-scale data standardization and processing were required.

SQL was used for business transformations, while orchestration, monitoring, and operational control were handled at the application level.

---

## 5. As a Technical Leader

At the early stage of the project, the system was under real operational pressure.
Reporting issues were already affecting both business users and core system stability,
so an immediate, low-risk stabilization approach was required before any large architectural changes could be implemented.

As a short-term solution, reporting workloads were logically isolated from core transactional flows.
Separate connection pools were configured for reporting and transactional operations,
with adjusted timeout settings to prevent long-running report queries from exhausting shared resources.
For the heaviest reports, additional batch jobs were introduced to pre-prepare aggregated datasets overnight,
reducing runtime pressure during business hours.

These measures did not fundamentally change the reporting architecture,
but they significantly reduced system instability and bought the team enough time to design a proper long-term solution.

Once the system was stabilized, the project moved into the long-term phase.
Instead of continuing to optimize reports inside the legacy core,
a dedicated data warehouse was built and reporting was fully decoupled from the core system.
This allowed reporting performance, data modeling, and scalability to be addressed systematically
without being constrained by vendor-owned report logic or legacy database design.

### Canonical Data Model

Reporting requirements were considered long-lived and should not be rebuilt whenever the core system changes.

The canonical model provided a stable contract between source systems and reporting layers. Aggregated 1-to-1 reference datasets were also exported to files for reconciliation and cross-system validation.

---

### Working with Business

Business users often requested “one report that answers everything.”

Clear trade-offs were communicated between flexibility, performance, and maintainability. Reporting scope was controlled by aligning it with accounting rules and clearly defined domain boundaries.

---

## 6. Measured Impact

- Report execution time reduced from 7–13 minutes to around 2 minutes in worst cases
- More than 120 active users
- Enabled self-service reporting instead of IT-dependent workflows

---

## 7. Boundary & Limitations    

This architecture works well for batch reporting, accounting-driven analytics, and moderate data volumes.

It is not suitable for real-time or near-real-time use cases due to ETL latency and accounting-based snapshot design.

The current bottleneck is no longer query performance but the ability to evolve the architecture if real-time or large-scale data requirements emerge.

---

## 8. Key Takeaway

The main value of this project was not only performance improvement, but decoupling business reporting from a fragile legacy core system while laying a foundation that can survive future system changes.
