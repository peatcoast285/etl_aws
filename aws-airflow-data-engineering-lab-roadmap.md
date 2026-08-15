# AWS Airflow / Data Engineering Lab Roadmap

> เป้าหมาย: ฝึกสร้าง data pipeline ที่เริ่มจาก local development แล้วไปถึง AWS และ Kubernetes แบบ production-like โดยคุมค่าใช้จ่ายให้เหมาะกับ lab คนเดียว

## คำแนะนำเรื่อง LocalStack ก่อนเริ่ม

**แนะนำให้ใช้** แต่ให้ใช้เป็น *local development และ fast feedback loop* ไม่ใช่ตัวแทน AWS จริงทั้งหมด

> **สำคัญ:** Apache Iceberg คือ table format ที่เพิ่ม ACID transaction, snapshot/time travel และ schema/partition evolution บน S3; มันไม่ใช่ query engine. Roadmap นี้ใช้ **AWS Glue Spark SQL** สำหรับเขียน Iceberg table และใช้ **Trino** เป็น SQL query layer สำหรับ exploration/validation. ทั้งคู่ใช้ AWS Glue Data Catalog เดียวกัน จึงไม่ต้องย้ายข้อมูลหรือสร้าง catalog ซ้ำ.

LocalStack เหมาะสำหรับการรันซ้ำเร็ว ๆ ระหว่างเขียนโค้ด: สร้าง S3 bucket, Glue Catalog, Iceberg/Spark test path, IAM-like API และ ECS task โดยไม่ต้องสร้าง resource บน AWS ทุกครั้ง. เอกสารปัจจุบันรองรับ Glue (รวม ETL job) และ ECS/Fargate emulation แล้ว แต่ความเข้ากันได้ไม่เท่ากับ AWS ทุก API/behavior จึงต้องมี integration test บน AWS จริงเสมอ โดยเฉพาะ IAM, networking, Spark/Glue runtime, Iceberg catalog และ deployment behavior. [LocalStack services](https://docs.localstack.cloud/aws/services/) · [Glue](https://docs.localstack.cloud/aws/services/glue/) · [ECS](https://docs.localstack.cloud/aws/services/ecs/)

แนวทางที่พอดีที่สุด:

```text
LocalStack + Docker Compose  →  unit/integration test เร็ว, ทำงาน offline
AWS dev account              →  validate จริงก่อน merge/release
AWS lab environment          →  ฝึก deploy, IAM, network, observability และ cost control
```

เริ่ม LocalStack ที่ Phase 0 และใช้ต่อใน CI ได้ แต่ **อย่าใช้เวลานานเพื่อทำ emulator ให้เหมือน production**; เมื่อ flow ผ่าน local แล้วให้ยืนยันบน AWS dev account หนึ่งครั้ง

---

## ภาพรวมลำดับการทำ

```text
Phase 0 Local foundation
  → Phase 1 AWS data lake + Glue/Iceberg
  → Phase 2 Airflow + Trino บน ECS Fargate
  → Phase 3 Terraform/IaC + CI/CD
  → Phase 4 EKS production-like + Argo CD GitOps
  → Phase 5 Astro (managed Airflow) comparison
  → Phase 6 แยก core / infra repo เมื่อมีเหตุผลจริง
```

## Cost guardrails (ทำตั้งแต่วันแรก)

- ใช้ AWS Budgets และ Cost Anomaly Detection; ตั้ง alert ก่อนสร้าง compute
- tag ทุก resource: `project=airflow-lab`, `environment=lab`, `owner=<name>`
- ยุบ/ลบ resource ที่คิดรายชั่วโมงทันทีหลังทดลอง โดยเฉพาะ EKS, NAT Gateway, load balancer, Fargate task และ database
- ใช้ข้อมูลเล็ก, เขียนผลเป็น Iceberg table บน S3 และจัด partition ให้เหมาะกับ query pattern
- ตัวเลขทั้งหมดเป็น **estimate เพื่อวางงบ** (USD, โดยเทียบ base pricing ใน us-east-1); region, exchange rate, storage, NAT/egress, logs และ resource ที่เปิดทิ้งไว้ทำให้จริงต่างออกไป

## Repository baseline (ก่อน Phase 0)

อ่าน `AGENTS.md` ก่อนเริ่มแก้ไขเสมอ และเริ่มเป็น monorepo ตาม directory boundary ที่กำหนดไว้: `airflow/dags/`, `airflow/tests/`, `spark/jobs/`, `spark/tests/`, `docker/`, `local/`, และ `infra/terraform/`. เพิ่ม `gitops/` เฉพาะเมื่อเริ่ม Phase 3–4 และมี Helm values หรือ Argo CD Application จริงแล้ว

ตอนนี้ repository มี roadmap เท่านั้น จึงยังไม่มีคำสั่ง build, test, formatter หรือ CI ที่รันได้. Phase 0 ต้องสร้าง entry point ของ local stack และเขียนคำสั่งจริงไว้ข้างไฟล์นั้นก่อนอ้างถึงในเอกสารหรือ CI. ใช้ Python `snake_case`, Terraform format มาตรฐาน, job/DAG ที่รับ `run_date` และ idempotent; ห้ามเก็บ credential ใน Git. Test อยู่ข้าง component: DAG parse ใน `airflow/tests/`, PySpark/data-quality ใน `spark/tests/`, และ Trino smoke query สำหรับ Iceberg path.

## Phase 0 — Local foundation: Docker, Airflow, PySpark, Trino, LocalStack

**Objective:** ทำ pipeline เล็ก ๆ ให้รันบนเครื่องได้ซ้ำและทดสอบได้ก่อนเสียเงินบน cloud

| หัวข้อ | ทำอะไร |
|---|---|
| Services/tools | Docker Compose, Apache Airflow, PySpark, Trino, LocalStack, AWS CLI/SDK |
| Dataset | CSV/JSON ขนาดเล็ก เช่น orders + customers |
| Pipeline | ingest → validate → PySpark transform → Iceberg → Trino query/check |
| Tests | schema/row-count/data-quality แบบง่าย, Trino query smoke test และ Airflow DAG parse test |
| Learning goals | Docker image, Airflow DAG/operator, Spark DataFrame, Trino SQL, S3/Glue/Iceberg concepts, idempotency |
| ค่าใช้จ่าย | $0 cloud; ใช้ทรัพยากรเครื่อง local |

**Definition of done:** รันคำสั่งเดียวแล้วได้ Iceberg table และผล Trino query ที่ตรวจสอบได้; rerun แล้วไม่เขียนข้อมูลซ้ำผิดพลาด

## Phase 1 — AWS data lake: S3 + Glue + Apache Iceberg

**Objective:** ย้าย data path ไปใช้ AWS managed services จริง โดยยังไม่ต้องมี Airflow บน AWS

| หัวข้อ | ทำอะไร |
|---|---|
| Services | S3, IAM, Glue Data Catalog, Glue Spark job, Apache Iceberg, Trino, CloudWatch Logs |
| Storage layout | `raw/`, `staging/`, `warehouse/`; curated เก็บเป็น Iceberg table บน S3 |
| ETL | เขียน PySpark job รับ parameter เช่น `run_date`; อ่าน raw และทำ `MERGE INTO`/append ไปยัง Iceberg table |
| Query/validation | ใช้ Trino Iceberg connector กับ Glue Catalog สำหรับ SQL query; ใช้ Glue Spark SQL ตรวจ write path, snapshot history และ maintenance |
| Security | least-privilege IAM role สำหรับ Glue; จำกัดสิทธิ์ที่ S3 warehouse และ Glue Catalog |
| Learning goals | IAM role, Glue job, Glue Catalog, Iceberg catalog/table/snapshot, Trino Iceberg connector, schema/partition evolution, time travel |

**ค่าใช้จ่าย lab:** โดยมาก **$1–10/เดือน** หากรัน job/data เล็กและลบ log/data เก่าตามเหมาะสม. ค่าใช้จ่ายหลักคือ Glue ETL ตาม DPU-hour (ตัวอย่างราคา $0.44/DPU-hour), S3 storage/requests และ CloudWatch logs; Trino local ยังไม่มี AWS compute cost. [Glue pricing](https://aws.amazon.com/glue/pricing/)

**Definition of done:** `aws`/Terraform deploy job ได้, รัน Glue สำเร็จ, Iceberg table มี snapshot และ Trino query/validation ผ่าน

## Phase 2 — Orchestration and query: Airflow + Trino บน ECS Fargate

**Objective:** ให้ Airflow เป็น orchestrator ไม่ใช่ที่รัน Spark หนัก ๆ

```text
Airflow on ECS Fargate                 Trino on ECS Fargate
  ├─ start/wait AWS Glue Spark job
  ├─ run Trino / Iceberg validation ────────┘
  └─ notify/log result

S3 raw → Glue/Spark → S3 Iceberg warehouse → Glue Catalog
                                           ↑
                                        Trino SQL
```

| หัวข้อ | ทำอะไร |
|---|---|
| Services | ECS Fargate, ECR, CloudWatch Logs, IAM; database สำหรับ Airflow metadata ตาม design ที่เลือก |
| Container | build Airflow image และ deploy Trino coordinator เป็น ECS service; push images ไป ECR ตามที่จำเป็น |
| Catalog | Trino Iceberg connector ชี้ไปยัง S3 warehouse + AWS Glue Data Catalog; ให้ Trino task role อ่าน table/data ที่ต้องใช้เท่านั้น |
| DAG | GlueJobOperator/deferrable pattern (หรือ equivalent), Trino SQL validation, retry/alert, parameterized date |
| Ops | remote logging, health check, secrets via AWS-native mechanism, task definition revision |
| Learning goals | ECS task definition, container registry, Airflow scheduling/retries, Trino catalog/query, task IAM role, CloudWatch troubleshooting |

**ค่าใช้จ่าย lab:** ถ้าสั่งเปิดเฉพาะตอนฝึก ค่า Fargate มักเป็นหลักหน่วยถึงสิบต้น ๆ USD/เดือน; ถ้าเปิด Airflow, Trino coordinator และ metadata database ตลอด 24/7 ให้เผื่องบ **ประมาณ $45–130+/เดือน** ก่อน network/DB choices. Fargate คิด vCPU และ memory ตามเวลาที่ task/pod ทำงาน. [Fargate pricing](https://aws.amazon.com/fargate/pricing/)

**ข้อควรระวัง:** หลีกเลี่ยง NAT Gateway ใน lab ถ้ายังไม่จำเป็น เพราะอาจกลายเป็น fixed cost ที่เด่นกว่า workload; ออกแบบ network แบบ cost-aware ก่อน

**Definition of done:** DAG schedule ได้, trigger Glue, รอผล, รัน Trino SQL ตรวจ Iceberg data/snapshot และดู log/retry ได้จาก CloudWatch

## Phase 3 — Terraform/IaC และ CI/CD

**Objective:** สร้างและทำลาย environment ได้อย่าง reproducible; ลด click-ops

| หัวข้อ | ทำอะไร |
|---|---|
| Terraform | modules ขั้นต่ำสำหรับ S3/IAM/Glue Catalog/ECR/ECS; `dev` environment ก่อน |
| State | remote state + locking ตาม backend ที่เลือก และห้ามเก็บ secret ใน state/code โดยไม่ตั้งใจ |
| CI | lint/test DAG + PySpark test → build image → Terraform plan → apply ที่มี approval |
| Deployment | image tag เป็น Git SHA; Airflow DAG/code version สอดคล้องกับ image ที่ deploy |
| GitOps prep | เก็บ Helm values/manifests แยกตาม environment และให้ CI เปิด PR เปลี่ยน image tag แทนการ `kubectl apply` จาก CI |
| Learning goals | plan/apply/destroy, state, IAM as code, reviewable infrastructure changes, GitOps handoff, rollback |

**ค่าใช้จ่ายเพิ่ม:** Terraform ไม่มีค่า AWS โดยตรง; จ่ายตาม resources ที่มันสร้าง. Budget ได้ผลที่สุดเมื่อ workflow มี `destroy` สำหรับ lab environment

**Definition of done:** clone repo ใหม่แล้ว deploy dev ได้ด้วย documented commands; `terraform destroy` เก็บกวาด resources ที่สร้างทั้งหมด

## Phase 4 — EKS production-like deployment + Argo CD GitOps

**Objective:** ฝึก Kubernetes operational model หลังเข้าใจ Airflow/ECS/infra แล้ว

| หัวข้อ | ทำอะไร |
|---|---|
| Services | EKS, node group หรือ Fargate profiles, ECR, IAM Roles for Service Accounts (IRSA), Argo CD, CloudWatch/metrics |
| Bootstrap | Terraform สร้าง EKS/IAM และติดตั้ง Argo CD หนึ่งครั้ง; จากนั้น Argo CD เป็นผู้ deploy application |
| Deploy | Argo CD `Application` ชี้ไปยัง Helm chart/values สำหรับ Airflow และ Trino; namespace, ConfigMap/Secret, resource requests/limits |
| Sync policy | เริ่ม manual sync + PR approval เพื่อเห็น flow ชัด; เปลี่ยนเป็น automated sync เฉพาะหลัง rollback และ drift check ผ่านแล้ว |
| Spark option | เริ่มด้วย Glue + Iceberg ต่อได้; ค่อยทดลอง Spark on Kubernetes อ่าน/เขียน Iceberg เมื่อ Phase 2 เสถียร |
| Operations | rolling update, autoscaling, pod logs, RBAC, ingress only when needed; ใช้ Argo CD ดู sync status, history และ rollback |
| Learning goals | Kubernetes primitives, Helm, IRSA, Argo CD Application/sync/rollback, Trino coordinator/worker model, observability, capacity/cost trade-off |

**ค่าใช้จ่าย lab:** EKS control plane เพียงอย่างเดียว **$0.10/hour ≈ $73/เดือน** ใน standard support, แล้วบวก node/Fargate, EBS, load balancer และ network. Argo CD ไม่มี license cost สำหรับ open-source install แต่ใช้ CPU/memory บน cluster. จึงเหมาะกับการเปิดช่วงฝึกเป็นวัน/สัปดาห์และ destroy หลังจบ มากกว่าปล่อย 24/7. [EKS pricing](https://aws.amazon.com/eks/pricing/)

**Definition of done:** merge Helm values ที่เปลี่ยน image tag แล้ว Argo CD sync Airflow/Trino ได้, DAG รัน Glue/Iceberg/Trino flow เดิมผ่าน IRSA และ rollback จาก Git/Argo CD ได้

## Phase 5 — Astronomer Astro: เปรียบเทียบ managed Airflow

**Objective:** เข้าใจ trade-off ของ managed platform หลังจากรู้สิ่งที่มันช่วยจัดการแทนเรา

| หัวข้อ | ทำอะไร |
|---|---|
| Migration exercise | ย้าย DAG เดิมไป Astro; ให้ Spark ยังทำงานที่ Glue ไม่ใช่ Astro worker |
| Compare | deploy experience, observability, team workflow, permission/network requirements, cost |
| Learning goals | managed Airflow lifecycle, worker queues/scale-to-zero, platform-vs-self-managed decision |

**ค่าใช้จ่าย:** Astro Developer deployment เริ่ม $0.35/hour (ฐาน us-east-1/us-east-2); หากเปิด 24/7 จะราว **$252/เดือน** ก่อน worker/network. A5 worker (1 vCPU/2 GiB) $0.13/hour และ worker scale-to-zero เมื่อ idle. ใช้ hibernation/เปิดตอนฝึกเท่านั้นเพื่อคุมงบ. ราคา region อื่นอาจมี uplift. [Astro pricing](https://www.astronomer.io/pricing/compare/) · [rate sheet](https://llms.astronomer.io/astro-pricing-rate-sheet)

**ข้อสรุป:** Astro ไม่ควรเป็นจุดเริ่มต้นถ้าเป้าหมายคือเรียน ECS/EKS/IAM/infra; ใช้เป็น Phase comparison เพื่อเห็นว่าค่า managed service แลกกับ operational burden อะไร

## Phase 6 — Repo strategy: ทบทวนการแยก repo เมื่อ lifecycle แยกจริง

โครงสร้าง monorepo นี้ควรถูกสร้างตั้งแต่ Phase 0 ตาม `AGENTS.md`; ใน Phase 6 ให้ทบทวนว่าจำเป็นต้องแยกจริงหรือไม่:

```text
data-platform/
├── airflow/
│   ├── dags/
│   └── tests/
├── spark/
│   ├── jobs/
│   └── tests/
├── docker/
│   └── Dockerfile
├── local/
│   └── compose.yaml              # Airflow + Trino + LocalStack dev only
├── infra/
│   └── terraform/
│       ├── modules/
│       └── environments/
│           ├── dev/
│           └── lab/
├── gitops/
│   ├── applications/             # Argo CD Application definitions
│   └── values/                   # Helm values per environment
└── .github/workflows/
```

แยกเป็น `data-platform-core` (DAGs, PySpark, image, tests) และ `data-platform-infra` (Terraform, EKS/ECS, IAM, networking, deployment pipelines) **เมื่อมีอย่างน้อยหนึ่งข้อ**:

- คน/ทีมที่ดูแล application ต่างจากคนที่ดูแล infrastructure
- DAG deploy ถี่ แต่ VPC/IAM/EKS เปลี่ยนไม่ถี่
- ต้องใช้ permission หรือ approval ที่ต่างกัน
- หลาย application ใช้ shared platform/infra เดียวกัน

ก่อนถึงจุดนั้น ใช้ directory boundary, separate CI paths และ `CODEOWNERS` ก็เพียงพอ—ไม่ต้องเพิ่ม cross-repo coordination เร็วเกินไป

## Suggested execution order (9–11 lab sessions)

1. อ่าน `AGENTS.md`, สร้าง monorepo skeleton และตั้ง budget/tagging
2. เพิ่ม local Docker/PySpark/Airflow skeleton
3. เพิ่ม LocalStack และ Trino: S3 + Glue Catalog + Iceberg/Spark/Trino test path
4. สร้าง S3/IAM/Glue Catalog บน AWS dev; รัน PySpark/Glue job จริง
5. ทำ Iceberg table, `MERGE`, schema evolution, snapshot/time-travel และ Trino data-quality query
6. containerize Airflow + Trino และ deploy ECS Fargate; ให้ DAG orchestration ทำงาน end-to-end
7. ย้ายทุก AWS resource เป็น Terraform และเพิ่ม CI `plan`; เก็บ Helm values ใน Git
8. ทำ teardown/recreate drill และเขียน runbook สั้น ๆ
9. สร้าง EKS ชั่วคราว, bootstrap Argo CD, deploy Airflow/Trino ผ่าน Helm + IRSA + Argo CD, แล้ว destroy
10. ทดลอง Astro ระยะสั้นด้วย DAG เดิม และบันทึก cost/ops comparison
11. ทบทวนว่า monorepo ยังพอหรือมีเหตุผลให้แยก core/infra แล้ว

## เกณฑ์จบ lab นี้

- Pipeline รันได้จาก raw data ถึง Iceberg snapshot และ Trino data-quality validation
- ทุก resource สำคัญสร้างได้จาก IaC และทำลายได้อย่างปลอดภัย
- DAG มี retry, logging, parameter และ idempotent output
- รู้ค่าใช้จ่ายหลักและมี budget alert
- เปรียบเทียบ ECS, EKS และ Astro จากของที่ทดลองเอง—not from theory only
