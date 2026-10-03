# QT Data Platform Repository and Infrastructure Specification

Status: specification complete. The platform owner authorized the local-only Terraform phase (tasks #11/#12, apply against LocalStack) on 2026-10-03, and extended it to task #13 (local-only PostgreSQL/catalog controls: local PostgreSQL 17 with self-signed TLS, migration of local apps to per-application databases and roles, local data disposable) on 2026-10-03. Task #14 is authorized local-only on 2026-10-03: the data-platform EKS cluster definition is applied to LocalStack Pro EKS, while application workloads stay on the script-managed k3d clusters. AWS deployment phases remain future design and are not yet authorized.

This specification consolidates the decisions from the infrastructure and repository-layout design sessions. It is intended to be published to the project issue tracker with the `ready-for-agent` label once that tracker and its triage vocabulary are configured.

## Problem Statement

The current proof-of-concept repository mixes Airflow DAGs, reusable Python code, Spark jobs, local infrastructure, generated data, and service configuration under a lab-oriented layout. It can demonstrate individual components, but it does not yet define a stable boundary between data-pipeline code and platform infrastructure, an immutable release contract, or a safe path from local development to AWS dev and production environments.

The platform owner needs two cooperating repositories that remain understandable and maintainable by one person. The data repository must own pipeline behavior without embedding environment infrastructure. The infrastructure repository must provide locally testable and AWS-deployable Terraform and GitOps configuration without claiming cloud verification before real AWS resources are available. Both repositories must support reproducible releases, least-privilege access, safe recovery, and incremental implementation without introducing speculative frameworks.

## Solution

Separate the system into a data-pipeline repository and an infrastructure repository with a small, explicit deployment contract between them.

The data-pipeline repository will contain thin Airflow DAGs, reusable Python modules, Glue/Spark jobs, pipeline configuration, tests, and build definitions. It will publish immutable Airflow container images and versioned Glue scripts. The infrastructure repository will contain Terraform, local platform orchestration, Kubernetes and Argo CD configuration, environment values, observability configuration, and runbooks.

Each AWS environment will use one VPC, two EKS clusters, one PostgreSQL RDS instance, one Iceberg warehouse bucket, and one platform bucket. AWS Glue will be the only Iceberg writer. Trino will provide read-only querying. Iceberg will use a JDBC catalog stored in PostgreSQL, while DataHub will provide discovery and lineage rather than acting as the table catalog.

Development will begin locally with LocalStack Pro, PostgreSQL, and k3d. The current Terraform phase is written for and applied to LocalStack only; no real AWS resources are available or in scope. Everything applied against LocalStack remains explicitly marked AWS-runtime-unverified until an AWS dev smoke test is completed, but lack of AWS evidence does not block local task acceptance: LocalStack acceptance replaces any real-AWS-apply prerequisite for tasks #11/#12. Production promotion is future design and will reuse the exact artifacts proven in dev.

## User Stories

1. As the platform owner, I want pipeline code and infrastructure code in separate repositories, so that each repository has a clear responsibility.
2. As the platform owner, I want one documented contract between the repositories, so that a release cannot silently combine incompatible versions.
3. As a data engineer, I want DAGs at the repository top level, so that the Airflow project follows the official layout without an unnecessary outer wrapper.
4. As a data engineer, I want lab and production DAGs separated, so that experimental workflows cannot be deployed to production accidentally.
5. As a data engineer, I want DAGs to contain orchestration only, so that transformation and connection behavior can be tested independently.
6. As a data engineer, I want reusable Airflow and Spark code in an importable Python package, so that DAG files do not carry implementation details.
7. As a data engineer, I want pipeline configuration separated from environment configuration, so that business behavior does not change merely because the deployment environment changes.
8. As a data engineer, I want generated fixtures outside the runtime image and Git history, so that builds remain small and deterministic.
9. As a data engineer, I want reproducible dependency constraints, so that Airflow and provider upgrades do not happen implicitly.
10. As a data engineer, I want DAG parse failures detected before merge, so that broken workflows never reach git-sync.
11. As a data engineer, I want Glue scripts published under immutable source revisions, so that every job run can be traced to exact code.
12. As a data engineer, I want the same transformation artifact exercised locally and in AWS, so that local tests validate real pipeline behavior rather than a duplicate implementation.
13. As a data engineer, I want every production pipeline to declare its write mode, so that append, overwrite, and merge behavior are never guessed.
14. As a data engineer, I want every production pipeline to declare its idempotency and replay behavior, so that retries cannot silently duplicate data.
15. As a data engineer, I want schema inference prevented from silently mutating production tables, so that upstream changes cannot break consumers unexpectedly.
16. As a data engineer, I want safe additive schema changes supported, so that nullable fields can evolve without full table rebuilds.
17. As a data engineer, I want breaking schema changes reviewed as migrations, so that compatibility and recovery are considered explicitly.
18. As a data engineer, I want partitioning selected per table, so that small tables are not partitioned needlessly and large tables can evolve based on evidence.
19. As a data engineer, I want post-write checks through Trino, so that a successful Glue status also proves that the committed snapshot is queryable.
20. As a data engineer, I want failed Iceberg writes to leave committed snapshots untouched, so that cleanup cannot destroy valid data.
21. As the platform owner, I want AWS Glue to be the only Iceberg writer, so that write concurrency and compatibility remain manageable.
22. As an analyst, I want Trino to query Iceberg read-only, so that interactive access cannot mutate warehouse tables.
23. As an analyst, I want stable bronze, silver, and gold namespaces, so that table purpose is understandable without learning physical S3 paths.
24. As the platform owner, I want Iceberg to own warehouse object layout, so that jobs and users do not manipulate metadata files directly.
25. As the platform owner, I want a PostgreSQL-backed Iceberg JDBC catalog, so that catalog metadata can be operated without an additional managed catalog service.
26. As the platform owner, I want Iceberg data and metadata files in S3 while catalog pointers remain in PostgreSQL, so that each storage system holds the state it is designed for.
27. As the platform owner, I want DataHub to ingest lineage from Airflow/OpenLineage and Trino, so that discovery reflects actual orchestration and query activity.
28. As the platform owner, I want DataHub's required services sized conservatively, so that the initial platform fits a low-usage environment.
29. As the platform owner, I want one RDS instance per environment with separate logical databases and application roles, so that operations remain simple without abandoning logical isolation.
30. As the platform owner, I want database connections encrypted and least-privileged, so that one application cannot read another application's database.
31. As the platform owner, I want database bootstrap to be idempotent, so that rebuilding a cluster does not require manual SQL edits.
32. As the platform owner, I want deletion protection and final snapshots in production, so that infrastructure changes cannot casually destroy the metadata plane.
33. As the platform owner, I want one VPC per environment shared by both clusters and RDS, so that networking is understandable while environments remain isolated.
34. As the platform owner, I want separate data-platform and management clusters, so that platform control services remain available independently of data workloads.
35. As the platform owner, I want system nodes isolated from application nodes, so that controllers retain capacity during workload bursts.
36. As the platform owner, I want Karpenter capacity bounded by configurable ceilings, so that the clusters can scale without unbounded cost.
37. As the platform owner, I want conservative initial compute sizes, so that unused capacity can be added later instead of paid for immediately.
38. As the platform owner, I want production spread across three availability zones, so that a single-zone failure does not remove every system replica.
39. As the platform owner, I want internal-only platform services, so that dashboards and control planes are not exposed publicly by default.
40. As the platform owner, I want the EKS API allowlisted and administratively bootstrapped from a known location, so that cluster management access is constrained.
41. As the platform owner, I want pod identity for workloads, so that applications do not depend on static AWS access keys.
42. As the platform owner, I want GitHub Actions to assume environment-scoped AWS roles through OIDC, so that CI credentials are short-lived.
43. As the platform owner, I want human administration through IAM Identity Center and EKS Access Entries, so that cluster access is auditable.
44. As the platform owner, I want default-deny network policies with explicit flows, so that namespace placement does not imply unrestricted communication.
45. As the platform owner, I want encrypted, versioned S3 buckets, so that data and deployment artifacts have recoverable history.
46. As the platform owner, I want two buckets per environment rather than a bucket per data layer, so that storage remains simple while warehouse and platform lifecycles stay independent.
47. As the platform owner, I want a dedicated encrypted Terraform state bucket, so that infrastructure state is isolated from application data.
48. As the platform owner, I want S3 lifecycle rules limited to known operational prefixes and old object versions, so that Iceberg snapshots are not corrupted by bucket lifecycle policies.
49. As the platform owner, I want CloudTrail management events and production S3 write/delete events retained, so that material changes can be audited without paying for all read events.
50. As the platform owner, I want Airflow remote task logs in S3, so that task history survives pod replacement.
51. As an operator, I want Fluent Bit on both clusters, so that workload and platform container logs reach CloudWatch from their source cluster.
52. As an operator, I want Prometheus in each cluster and Grafana in the management cluster, so that cluster-local collection and centralized viewing are both supported.
53. As an operator, I want short dev retention and longer production retention, so that observability cost follows environment importance.
54. As an operator, I want alert routing installed without blocking initial delivery on channel configuration, so that notification integration can be completed later.
55. As an operator, I want Spark UI event logs retained temporarily, so that failed Glue stages can be diagnosed without keeping debug data indefinitely.
56. As the platform owner, I want AWS budgets to alert at agreed thresholds, so that unexpected spending is visible without automated resource deletion.
57. As the platform owner, I want Terraform split into foundation, data-platform, and management-platform states, so that failures and plans remain bounded.
58. As the platform owner, I want native S3 state locking, so that a separate lock database is unnecessary.
59. As the platform owner, I want Terraform plans reviewed and the exact saved plan applied, so that approval matches the change executed.
60. As the platform owner, I want destructive Terraform changes guarded, so that a routine apply cannot remove protected production state.
61. As the platform owner, I want Argo CD in each management cluster, so that each environment can continue reconciling independently.
62. As the platform owner, I want Argo CD to manage application releases but not manage its own installation, so that bootstrap ownership is unambiguous.
63. As the platform owner, I want explicit Argo Applications and AppProjects, so that permitted repositories and destinations are visible without a custom generator.
64. As the platform owner, I want automatic reconciliation in dev and manual reconciliation in prod, so that development stays fast while production changes remain deliberate.
65. As the platform owner, I want critical production resources protected from automatic pruning, so that Git mistakes require confirmation before deletion.
66. As the platform owner, I want the management cluster to reach only its corresponding data cluster, so that cross-environment administration is prevented.
67. As the platform owner, I want immutable container tags and digest-based deployment, so that a running workload always identifies exact image bytes.
68. As the platform owner, I want source CI to open a narrowly scoped dev promotion PR, so that the source repository cannot edit unrelated infrastructure.
69. As the platform owner, I want one active automated dev promotion PR, so that rapid source merges do not create a queue of stale releases.
70. As the platform owner, I want production promotion to reuse artifacts already tested in dev, so that production is not built from different bytes.
71. As the platform owner, I want infrastructure changes separate from application promotions, so that each review has one operational purpose.
72. As the platform owner, I want one deployment at a time per environment, so that Terraform and GitOps operations do not race.
73. As the platform owner, I want release rollback performed through Git history, so that the desired state and audit trail remain aligned.
74. As the platform owner, I want weekly Terraform drift detection, so that console changes are visible without generating constant CI noise.
75. As the platform owner, I want local core and full profiles, so that normal pipeline development does not require starting every platform service.
76. As a developer, I want local shutdown to retain volumes and reset to require explicit confirmation, so that normal iteration does not destroy state.
77. As a developer, I want local secrets in ignored environment files with committed examples, so that setup is reproducible without leaking credentials.
78. As a developer, I want a single documented command surface for local startup, tests, reset, and validation, so that operating the lab does not require memorizing tool-specific commands.
79. As the platform owner, I want local tests to be labeled honestly, so that emulator success is not represented as AWS runtime verification.
80. As the platform owner, I want implementation delivered in independently verifiable phases, so that progress can stop safely after any phase.

## Implementation Decisions

### Repository ownership and layout

- The data-pipeline repository owns DAGs, pipeline configuration, reusable application code, Spark/Glue jobs, tests, fixture generation, and runtime build inputs.
- The infrastructure repository owns Terraform, GitOps, environment configuration, local platform orchestration, deployment contracts, monitoring configuration, and operational documentation.
- DAGs are top-level and divided into lab and production groups. There is no outer Airflow directory.
- Reusable Python code is installed as one package with Airflow, Spark, and common submodules.
- Airflow's plugins directory is reserved for actual plugin registration. Ordinary reusable classes live in the Python package.
- The unused transformation helper is removed rather than carried forward.
- Pipeline configuration is environment-agnostic. Environment values, endpoints, resource sizes, and credentials remain in infrastructure configuration.
- Generated source fixtures remain ignored and reproducible through the existing preparation script.
- The old roadmap is retained as clearly marked legacy documentation.
- Old directory paths are removed after the new layout passes migration checks; no permanent symlinks or wrappers are added.

### AWS environments and networking (future design — not current acceptance)

- This section describes the future AWS cloud architecture. It is retained as the design contract for a later, separately authorized phase and is not part of the current LocalStack-only acceptance criteria. Current local acceptance is defined in "Local development and operational boundaries".
- AWS Region is US East (N. Virginia).
- Dev and prod are initially deployed in one AWS account but use separate VPCs, KMS keys, IAM roles, buckets, clusters, databases, and CI roles. Modules remain portable to separate accounts.
- Dev uses CIDR `10.10.0.0/16`, two availability zones, and one NAT Gateway.
- Prod uses CIDR `10.20.0.0/16`, three availability zones, and one NAT Gateway per availability zone.
- Each environment has a data-platform EKS cluster and a management EKS cluster.
- EKS API endpoints are private and public, with public access restricted by required administrative CIDR inputs.
- Platform applications are internal-only. Public DNS and certificates are deferred until real domain names exist.
- An S3 Gateway endpoint is included initially. Other VPC endpoints are added only when cost or network evidence justifies them.

### Kubernetes capacity and storage

- Each cluster has a managed system node group using `m7i.large` instances.
- Dev system node groups use minimum 1, desired 2, maximum 3 nodes. Prod uses minimum and desired 3, maximum 5.
- System nodes carry a system workload label and `NoSchedule` taint. Controllers receive explicit tolerations; applications use Karpenter capacity.
- Karpenter starts with one general-purpose On-Demand NodePool per cluster, amd64 AL2023, current generation 6 or newer general, compute, or memory families, and excludes GPU, metal, and burstable families.
- Initial Karpenter limits are 16 CPU/32 GiB for dev data, 8 CPU/16 GiB for dev management, 32 CPU/64 GiB for prod data, and 16 CPU/32 GiB for prod management.
- Dev consolidates empty or underutilized nodes after five minutes. Prod consolidates only empty nodes after ten minutes. Nodes expire after 720 hours.
- Production uses a tested and pinned AL2023 AMI.
- Stateful volumes use encrypted gp3. Dev reclaim policy is Delete and prod is Retain. Binding waits for the first consumer.
- Production workloads use resource requests/limits, disruption budgets, topology spread, and anti-affinity where required.

### S3 and encryption

- Each environment has one warehouse bucket and one platform bucket. A shared Terraform state bucket is separate, for five AWS buckets total.
- Bucket names contain project, environment, account ID, and purpose, but omit the region suffix.
- LocalStack uses only dev warehouse, dev platform, and state buckets with its fixed local account ID. These are new foundation resources isolated from the existing `airflow-lab` lab bucket, which remains untouched by Terraform.
- Warehouse buckets contain Iceberg-managed objects under one warehouse prefix. There is no separate raw bucket or generic CSV zone.
- Platform buckets contain Airflow task logs, versioned Glue jobs, Glue temporary files and Spark UI events, releases, and audit logs.
- All buckets use versioning, block public access, KMS encryption, and project/environment/owner/classification tags.
- Operational lifecycle defaults are configurable. Glue temporary and Spark UI files expire after 14 days; task logs use 30 days in dev and 90 days in prod; versioned job and release artifacts remain at least one year.
- Warehouse noncurrent versions expire after 30 days in dev and 365 days in prod. Platform noncurrent versions expire after 30 days in dev and 90 days in prod. Terraform state noncurrent versions expire after 365 days.
- Incomplete multipart uploads are aborted after seven days.
- Current Iceberg objects have no age-based deletion. Iceberg maintenance owns snapshot and orphan cleanup.
- CloudTrail records management events in both environments and S3 write/delete data events in prod. S3 read data events are excluded initially.
- Cross-region replication is not included.

### PostgreSQL and catalog

- Each environment uses one RDS PostgreSQL 17.11 instance with separate logical databases and least-privilege application roles for Airflow, DataHub, and the Iceberg catalog.
- Dev uses `db.t4g.medium`, gp3 storage starting at 50 GiB and scaling to 200 GiB, single-AZ, and seven-day backups.
- Prod uses `db.r7g.large`, gp3 storage starting at 100 GiB and scaling to 1 TiB, Multi-AZ, and 35-day backups.
- Automatic minor upgrades are allowed. Major upgrades are manual and require a pre-upgrade snapshot.
- Production enables deletion protection, Terraform lifecycle protection, and a final snapshot.
- TLS uses full certificate and hostname verification. SSL is forced by the database parameter group.
- The parameter group enables statement statistics and scheduled partition maintenance plus connection, disconnection, lock-wait, and one-second slow-query logging. Further tuning requires evidence.
- Airflow uses PgBouncer. Other applications use their native connection pools. RDS Proxy is not included initially.
- Database Insights Standard, enhanced monitoring, and PostgreSQL log export are enabled. Connection usage alerts at 70 percent.
- The RDS-managed master secret is limited to bootstrap. Application passwords are generated by Terraform, stored in Secrets Manager, and rotated manually on a 180-day operational schedule.
- A one-time idempotent bootstrap job creates logical databases, roles, required extensions, grants, and Iceberg JDBC catalog tables, then deletes itself after success.
- The Iceberg JDBC catalog uses schema version V1 and catalog identity `qt_data`.
- RDS security groups accept database traffic only from the data cluster, Glue network connection, and explicit bootstrap path.

### Iceberg, Glue, and Trino

- Iceberg stores data and table metadata files in S3. PostgreSQL stores JDBC catalog pointers and commit metadata. DataHub is not the table catalog.
- Logical namespaces are bronze for durable staging, silver for business entities, and gold for data products.
- AWS Glue is the sole data writer. Trino's Iceberg connector is configured read-only.
- Glue uses version 5.1 with Spark 3.5.6, Python 3.11, Java 17, and the bundled Iceberg 1.10.0 library. No custom Iceberg JAR is added initially.
- All new tables explicitly use Iceberg format version 2, Parquet, ZSTD compression, and a configurable default target file size of 256 MiB.
- Spark enables Iceberg and configures a JDBC `SparkCatalog`, PostgreSQL URI, catalog identity, warehouse URI, and S3 file IO. The Glue Data Catalog metastore flag is absent.
- Static Glue runtime and Spark configuration is owned by infrastructure. Airflow supplies only approved per-run values such as logical date, run ID, target, declared write mode, and pipeline configuration revision.
- Secret values never appear in Glue arguments. Jobs resolve secrets from Secrets Manager or the managed Glue connection.
- Glue connects to private RDS using a network connection and one configurable primary subnet per environment.
- Default Glue capacity is `G.1X` with Auto Scaling, maximum two workers in dev and five in prod. Jobs can override this when metrics justify it.
- Glue defaults to Standard execution, one concurrent run, no automatic retry, and timeouts of 60 minutes in dev and 180 minutes in prod.
- Continuous CloudWatch logs with the standard filter, metrics, job insights, and Spark UI event logs are enabled.
- Each production pipeline declares write mode, keys where applicable, idempotency, and replay behavior. Pipelines lacking this contract remain lab-only.
- Safe nullable column additions can follow an explicitly committed schema contract. Rename, drop, and narrowing type changes require a migration review.
- Partition specifications are per pipeline and can be absent for small tables. Partition evolution requires evidence and review.
- A failed Iceberg commit does not trigger direct S3 prefix deletion. Downstream publication stops, and later Iceberg maintenance handles orphan files.
- Maintenance automation begins disabled. Production enablement requires retention values, a restore test, and a runbook for snapshot expiration, orphan cleanup, and file rewriting.
- Glue, Iceberg format, JDBC schema, and Trino upgrades are treated as one compatibility bundle and pass a cross-engine acceptance test before promotion.

### Airflow and pipeline behavior

- Airflow uses version 3.3.1 on Python 3.12 with Helm chart 1.22.0 and KubernetesExecutor.
- The Airflow image includes reusable source, plugins, pipeline configuration, providers, and integration code. It excludes DAGs, tests, fixtures, documentation, and local environment files.
- AWS DAG delivery uses git-sync pinned to an exact tested Git SHA and explicit DAG subdirectory. Local development uses a read-only host mount.
- Dev exposes both lab and production DAG groups as intended for testing. Prod exposes only production DAGs.
- Dev starts with one replica of each required Airflow control component. Prod starts with two where the chart supports safe horizontal availability.
- Default task pods request 1 CPU and 2 GiB and remain configurable per task.
- Airflow can start and observe Glue jobs and write task logs but cannot read or write the Iceberg warehouse directly.
- Glue job maximum concurrency and Airflow DAG maximum active runs both default to one until table-level concurrency is needed.
- After a successful Glue commit, Airflow uses Trino to validate table visibility, expected schema, and a configurable minimum row-count condition.

### DataHub, Trino, and observability

- DataHub metadata ingestion initially covers Airflow/OpenLineage and Trino.
- DataHub uses PostgreSQL-backed queueing and disables unused actions, managed ingestion scheduling, and change-data-capture features.
- Queue retention is seven days with hourly maintenance and required PostgreSQL extensions.
- Dev uses one replica of each required DataHub service. Prod uses two.
- OpenSearch uses the official chart with one 2 GiB node in dev and three 4 GiB nodes in prod.
- Trino dev uses a 1 GiB coordinator and one 4 GiB worker. Prod uses a 4 GiB coordinator and two 8 GiB workers, one worker per node with anti-affinity.
- Prometheus runs in both clusters with seven-day/30 GiB dev retention and 30-day/100 GiB prod retention.
- Grafana runs in the management cluster with one replica and a 10 GiB volume. Dashboards are stored in Git and query internal datasources from both clusters.
- Fluent Bit runs on both clusters and sends container/platform logs to CloudWatch with seven-day dev and 30-day prod retention.
- Alertmanager is installed. Notification-channel customization is documented but deferred.

### Terraform, identity, and GitOps

- Terraform uses conventional modules and environment roots without Terragrunt.
- Terraform version is 1.16.1 and the AWS provider constraint is `~> 6.62`. Provider locks are committed.
- Current-phase Terraform is confined to LocalStack: the AWS provider is configured with explicit local `endpoints` overrides, `s3_use_path_style = true`, and `skip_metadata_api_check`; credentials are dummy static values and the account ID is LocalStack's fixed `000000000000`. Credential/account handling permits exactly two confined alternatives: either set `skip_credentials_validation` and `skip_requesting_account_id`, or perform explicit account verification through local STS against the local endpoints using the fixed dummy credentials and `allowed_account_ids = ["000000000000"]`. Both alternatives remain local-only: STS verification must target the LocalStack endpoint, must never reach real AWS, and does not relax the endpoint, backend, or no-AWS-fallback confinement. No configuration may resolve to a real AWS endpoint or require real AWS credentials.
- The state backend is likewise confined: the S3 backend points at the LocalStack endpoint only, with the same dummy credentials and no real-AWS fallback.
- Bootstrap first creates the encrypted state bucket from local state and then migrates bootstrap state into the same bucket under a separate key. This bootstrap migration runs locally against LocalStack S3; it must not touch the existing `airflow-lab` warehouse bucket or lab data, which remain untouched. New Terraform state and dev foundation resources live in isolated buckets/keys.
- S3 native lock files are used; no separate lock database is created. Local validation includes a zero-change plan after state migration (plan output shows no adds, changes, or destroys) and a recovery check that restores an exact S3 object version of the Terraform state, then verifies state lineage and serial number and a zero-change plan. Pinned Terraform and provider versions from the committed lock file remain an independent requirement.
- Committed environment variable files contain no secrets. Account ID, administrative CIDRs, budget values, email recipients, and credentials are required external inputs for the future AWS phase only; the local phase uses fixed dummy values. Local dummy supplied inputs and future real deployment inputs are explicitly distinct: local dummy values (for example fixed account `000000000000`, dummy budget amount, dummy notification email) are supplied to exercise variable plumbing and contract tests locally and carry no operational meaning, while real deployment inputs remain mandatory for any future AWS apply. Supplying local dummy inputs does not waive the budget input contract: the task #12 acceptance requirement that budget amount is a positive mandatory number, the notification email is non-empty and valid, and all four alert thresholds (50 percent actual, 80 percent forecast, 100 percent actual, 120 percent actual) are configured remains testable locally through the native mocked contract tests required in "Testing Decisions".
- Future dev/prod environment values (sizes, CIDRs, retention, budgets) are preserved in this specification and in committed configuration as contracts. Future AWS deployments using these values are unapplied. In the current phase, local dev configuration is exercised against LocalStack where supported, and prod variants are validated statically (format, validation, lint, scan) or through mocks.
- Thin local modules composing pinned upstream AWS modules for networking, storage, PostgreSQL, EKS, workload identity, GitHub OIDC, and budgets are future AWS-phase policy, not a requirement to overbuild the local phase. In the current phase, LOCAL roots may use minimal direct provider resources without introducing a new generic module framework.
- Each environment has foundation, data-platform, and management-platform state. State readers are read-only across layers. In the current phase the bootstrap root and then the dev foundation root are applied, both confined to LocalStack.
- Validation includes formatting, Terraform validation and tests, linting, and configuration vulnerability scanning. Policy engines, infrastructure cost tooling, and broad integration-test frameworks are deferred until evidence requires them.
- Of the identity and GitOps decisions below, ECR repositories and the networking/audit APIs that LocalStack supports can be applied locally in the current phase. Decisions that depend on real AWS workload identities or controllers (Pod Identity, OIDC roles, IAM Identity Center, Argo CD) remain future AWS-phase design covered locally by static checks; no emulator parity is claimed.
- Workloads use EKS Pod Identity with narrow roles. Node roles are minimal and instances enforce IMDSv2 with hop limit one.
- Separate GitHub OIDC roles cover planning, dev apply, prod apply, and artifact publication. Trust policies are scoped by repository, branch, and environment.
- Human access uses IAM Identity Center, EKS Access Entries, MFA, and a documented emergency role.
- The External Secrets Operator uses a distinct role and secret prefix per cluster.
- Kubernetes namespaces begin with default-deny NetworkPolicy. Pod Security Admission starts at baseline enforcement and restricted warnings, then application namespaces move to restricted enforcement before production.
- ECR repositories use immutable tags, scanning, and seven-day deletion for untagged images. Tagged release images remain retained.
- Infrastructure uses long-lived `dev` and `main` branches, mapping to dev and prod. Source uses `main` plus feature branches; the current lab branch is temporary for migration.
- Argo CD is installed once per environment in the management cluster by Terraform. Terraform retains ownership of the Argo Helm release and bootstrap credentials.
- Terraform creates AppProjects, repository credentials, data-cluster registration, and two root Applications. Argo manages application and controller releases after bootstrap.
- Explicit Application manifests are used. ApplicationSet and custom umbrella charts are excluded.
- Dev enables automated sync, self-heal, and prune. Prod requires manual sync and does not prune by default. Critical production resources require prune confirmation.
- CRDs have one declared owner and are not automatically deleted when a chart is removed.
- Argo uses a read-only SSH deploy key per environment. Management-to-data cluster access uses pod identity, an environment-bound role assumption, and EKS Access Entries rather than legacy authentication maps.
- Sync waves order namespaces/projects, controllers/CRDs, identities/secrets/storage, database bootstrap, search, applications, then dashboards/alerts.
- Rollback uses a Git revert to known desired state. Infrastructure failures use forward fixes rather than state manipulation.

### Release contract and CI/CD

- Source pull requests run linting, DAG and Spark tests, import checks, image builds when needed, and dependency/container vulnerability scans.
- Merging source `main` publishes immutable artifacts and records provenance.
- DAG-only changes update the DAG revision without rebuilding the Airflow image, provided they pass compatibility tests against the deployed image.
- Changes to reusable source, plugins, dependencies, or runtime configuration rebuild the image and update image digest and source revision atomically.
- Glue artifacts begin as versioned standalone scripts. A shared wheel is added only when multiple real jobs share code.
- A single environment release document carries source revision, Airflow image digest, DAG revision, and each Glue script URI and SHA256.
- Source automation authenticates to the infrastructure repository through a narrowly installed GitHub App and can change only the dev release document.
- Automation updates one persistent dev promotion branch and pull request rather than opening one pull request per source commit.
- Infrastructure pull requests verify the release schema, source revision, ECR digest, S3 object, and script checksum using read-only credentials.
- Dev promotion follows normal infrastructure validation. Production promotion copies exact tested artifact identities into the prod release document without rebuilding.
- Application promotion and infrastructure/resource changes use separate pull requests.
- GitHub deployment environments gate environment credentials. Dev has no manual approval. Prod requires approval and temporarily permits self-approval because there is one operator.
- Concurrency permits one Terraform and one GitOps deployment per environment. A running Terraform apply is never cancelled by a newer run.
- Native artifact attestation is used when the account plan supports it. Immutable digest, checksum, and workflow provenance remain the fallback.
- Weekly read-only Terraform plans report drift. Argo continuously reports Kubernetes desired-state drift.

### Local development and operational boundaries

- Docker Compose runs LocalStack Pro and external PostgreSQL. Applications run on two k3d clusters in the full profile.
- The core profile starts LocalStack, PostgreSQL, the data cluster, Airflow, and Trino. The full profile adds DataHub, OpenSearch, the management cluster, observability, and Argo CD.
- LocalStack scope covers supported S3, Glue, Secrets Manager, KMS, identity/token, and CloudWatch Logs APIs, and may expand only for supported foundation APIs (for example IAM, S3control, EC2, CloudTrail, ECR). AWS Budgets is unsupported by the emulator, so Budgets resources are disabled during local apply; this is an emulator capability limitation only and is not a waiver of the budget input contract. Budget input behavior must still be covered by the native mocked contract tests required in "Testing Decisions" (positive mandatory amount, non-empty valid email, and all four thresholds 50 actual/80 forecast/100 actual/120 actual, including prod variants). RDS is represented by external PostgreSQL rather than an emulated instance. EKS cluster definitions (cluster, managed node groups, access entries, pod identity associations, add-ons) are applied to LocalStack Pro EKS, which runs its own k3s cluster; application workloads remain on the script-managed k3d clusters, and settings the emulator cannot apply (for example node-group launch templates) are covered by native mocked tests.
- Local Terraform applies against LocalStack only. Where an API used by task #12 is not supported by the emulator, coverage is made explicit through mocks or static checks, and the unsupported API is listed as such. Static-only API coverage documents that an API is unsupported; it does not waive the budget input contract tests, which must run as native mocked Terraform tests regardless of emulator support. The emulator provides no network isolation, no cost alert delivery, and no IAM, KMS, or TLS parity with AWS; none of these may be claimed from local runs.
- Real AWS roots, when they exist later, receive static validation locally and are never described as locally applied. In the current phase there is no real AWS root to apply, and none is required for task #11/#12 acceptance. No local acceptance requirement depends on a pre-existing AWS account CloudTrail or any other AWS operational prerequisite; those are deferred to the AWS phase. Local operation coverage belongs to local auditing and configuration checks against the emulator.
- Local acceptance starts Glue through the emulated API, reads generated fixtures, commits through the JDBC catalog, writes Iceberg to S3, queries through Trino, and retrieves logs.
- Local and cloud use the same Glue script artifact. Endpoint, warehouse, database, and credential configuration varies by environment.
- Each repository has an ignored local environment file and a committed example. Secrets are not copied between the two repositories.
- Normal local shutdown preserves volumes. Explicit reset validates the exact targets and never uses broad container or volume pruning.
- No scheduled dev destruction is included.

### Availability, recovery, and cost

- The initial platform is single account and single region. Regional and account-level disaster recovery are not claimed.
- Provisional RDS objectives are RPO no more than five minutes and RTO no more than four hours. EKS/application RTO is no more than eight hours. Pipeline SLA remains undefined until business requirements exist.
- EKS and applications are rebuilt from Terraform and Argo desired state. Prometheus history is disposable, while dashboards remain in Git.
- DataHub search indexes are rebuilt from PostgreSQL and may lose derived search timeseries.
- Iceberg catalog recovery validates PostgreSQL pointers against S3 metadata before pipelines resume.
- Restore exercises occur before first production launch, every six months for RDS, after major DataHub changes for index rebuilds, and annually for cluster reconstruction.
- AWS Budgets are created per environment with 50 percent actual, 80 percent forecast, 100 percent actual, and 120 percent actual alerts. Budgets do not automatically stop resources.
- Budget amount and notification email are mandatory deployment inputs.

### Version and delivery policy

- Kubernetes uses EKS 1.35 under standard support with manual dev-first upgrades. Local k3s stays close to the deployed Kubernetes version.
- Exact chart and module versions are selected during implementation after schema inspection, rendering, and local validation, then recorded with their test date.
- Versions are pinned exactly; `latest` is not used for deployable dependencies.
- Security and patch review occurs monthly, planned upgrades quarterly, and critical fixes immediately.
- AWS-only controllers are disabled or substituted locally rather than mocked with custom implementations.
- Implementation proceeds through documentation, data-repository layout migration, local core, Terraform foundation, local full/GitOps, AWS dev preparation, AWS dev smoke testing, and finally production readiness. The owner has authorized the current local-only Terraform phase (foundation applied to LocalStack); AWS dev preparation and later phases remain future design pending separate authorization.

## Testing Decisions

- Tests assert externally observable behavior rather than private helper structure.
- The highest integration seam is one local pipeline run: Airflow starts a Glue job through the emulated API, the job reads a fixture and commits an Iceberg table through the JDBC catalog, and Trino successfully validates the resulting table.
- The layout migration has a narrower acceptance seam because it must preserve behavior before platform replacement: all existing DAGs parse, reusable modules import from the runtime image, configuration loads, and no runtime reference points to the retired layout.
- Existing DAG parse testing is retained and expanded to every DAG group. Tests check import errors, duplicate DAG identifiers, lab/production exposure, and forbidden heavy work during parsing.
- Spark tests validate externally visible schema, row counts, table properties, and deterministic transformation results using the smallest representative fixtures.
- Pipeline configuration tests validate required fields, allowed write modes, schema contract references, and rejection of secret/environment-only values.
- Iceberg integration tests validate explicit format version 2, Parquet/ZSTD properties, JDBC catalog visibility, append behavior, and read-after-write through Trino.
- A commit failure test verifies that the current snapshot remains readable and that the pipeline does not directly delete the table prefix.
- Compatibility tests exercise Glue/Spark create-write-append, Trino discover-read, and a subsequent Glue update before upgrading any member of the runtime compatibility bundle.
- Release contract tests validate required immutable identifiers and reject tags without digests, missing checksums, mutable Glue paths, and production references not previously accepted in dev.
- Infrastructure release validation performs read-only checks against the source commit, ECR digest, S3 artifact, and artifact checksum.
- Terraform modules use formatting, validation, native Terraform tests where useful, linting, and security configuration scanning. Broad cloud integration tests are deferred until an AWS test environment exists.
- Budget input contract coverage is a mandatory exception to "native Terraform tests where useful": native mocked Terraform contract tests must exercise the budget inputs even though the Budgets API itself is unsupported locally and Budgets are disabled during local apply. These tests must cover valid inputs (positive mandatory budget amount, non-empty valid notification email, and all four thresholds 50 percent actual, 80 percent forecast, 100 percent actual, 120 percent actual), missing required inputs (amount or email absent must fail validation), and invalid required inputs (non-positive or non-numeric amount, empty or malformed email must fail validation), for both dev and prod variants. Local dummy supplied inputs are used as test fixtures; this local coverage does not replace real deployment inputs in the future AWS phase, and static-only or lint/scan coverage of the Budgets API does not waive these input tests.
- Helm and Kubernetes changes are rendered and schema-validated before reconciliation. Argo Applications are checked for allowed repositories, destinations, sync policy, and dependency waves.
- Local core is the required end-to-end development gate. Local full proves management-to-data reconciliation, secret delivery, metrics, logs, and dashboards.
- AWS dev smoke testing is required before any component is labeled AWS-runtime-verified. It covers network access, pod identity, Glue-to-RDS connectivity, encrypted S3 writes, Trino reads, logging, and release rollback. It is a future-phase gate: absence of AWS evidence must not block acceptance of local-only tasks, which are gated on LocalStack acceptance instead.
- Production readiness requires an RDS restore exercise, DataHub index rebuild exercise, cluster reconstruction evidence, Iceberg catalog recovery runbook, configured maintenance retention, budget inputs, and protected release workflow.
- Resource sizing is validated through observed CPU, memory, worker utilization, job duration, and connection metrics. Larger defaults are not introduced without evidence.

## Out of Scope

- Exact ingestion layout, replay policy, and source-specific contracts for exported Massive and Norgate files.
- Delivery from this platform into downstream external warehouse systems.
- Any streaming ingestion architecture or related resources.
- Custom data-quality framework beyond baseline table visibility, schema, and row-count checks.
- Custom table-lock service before multiple jobs demonstrably write the same table.
- A shared Glue wheel before multiple real jobs share implementation code.
- Automated Iceberg maintenance until retention and recovery behavior are tested.
- Public DNS, certificates, public ingress, and final service hostnames.
- Regional failover, cross-region S3 replication, and multi-account disaster recovery.
- Automatic dev shutdown or environment destruction.
- RDS Proxy, managed backup orchestration, cluster-volume backup tooling, policy-as-code engines, infrastructure cost estimation, and large Terraform integration-test frameworks.
- Production deployment or AWS runtime verification before real AWS resources and required deployment inputs are available. Any real AWS apply is out of scope for the current phase; Terraform in this phase targets LocalStack exclusively.
- Pipeline-specific business SLAs and business data-quality rules.
- Notification-channel implementation beyond retaining the operational requirement and integration seam.

## Further Notes

- The platform is intentionally optimized for one operator. Logical isolation, immutable releases, recovery protection, and secret handling are not simplified away, while speculative frameworks and duplicate deployment paths are excluded.
- Required deployment-time inputs are AWS account ID, administrative CIDRs, budget amount, notification email, GitHub App credentials, and later any real domain names.
- Dev is the first AWS target. Prod reuses the same modules and tested artifacts with separate sizing, state, identities, and approval gates.
- The local environment proves orchestration and data semantics, not managed AWS runtime parity. Documentation and status reporting must preserve that distinction.
- The current data repository is clean before migration. Generated CSV fixtures are already untracked and should remain so.
- Writing the infrastructure repository requires that repository to be added as a writable workspace or separately authorized when implementation begins.
- Implementation must not begin until the platform owner explicitly confirms that the shared understanding is correct and authorizes work. The owner authorized the local-only Terraform phase (tasks #11/#12 against LocalStack) on 2026-10-03; all AWS-runtime phases remain unauthorized future design. Infrastructure-only changes in this phase require no pipeline runtime change.
