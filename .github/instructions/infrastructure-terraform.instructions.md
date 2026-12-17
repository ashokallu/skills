---
description: Infrastructure, Terraform, Docker, and local development conventions — covering Cloud Run on GCP, a local reverse proxy, databases, CI/CD, secrets, and container orchestration.
applyTo: "infrastructure/**/*.tf, infrastructure/**/*.sh, infrastructure/**/Caddyfile, docker-compose*, Dockerfile*, app/Dockerfile*, .storybook/Dockerfile*, backend/services/**/Dockerfile*, backend/jobs/**/Dockerfile*"
---

<!-- Last verified: 2026-12-17 for internal consistency; project facts must be discovered in the adopting checkout -->
<!-- markdownlint-disable MD013 MD060 -->

# Infrastructure & Terraform instructions

## Purpose

Infrastructure guidance for projects that run containers on Cloud Run with Terraform and Docker Compose.
Covers Terraform (GCP), Docker Compose, Caddy reverse proxy, database infrastructure, secrets management, CI/CD pipelines, TLS, container networking, and the local dev environment — with examples drawn from `infrastructure/`, `docker-compose*.yml`, `Dockerfile*`, and `.github/workflows/`.

Paths, service names, versions, sizes, and domains below describe an example layout. Discover the real values from the checkout (see Quick Start) and follow them when they differ. Skip sections for tools the project does not use, and do not create missing files only to match this guide.

## Scope

- All Terraform under `infrastructure/` (modules and environment roots).
- Docker Compose files at repo root (`docker-compose.dev.yml` is the primary orchestration file).
- All Dockerfiles (`app/Dockerfile*`, `backend/services/**/Dockerfile*`, `backend/jobs/**/Dockerfile*`).
- Caddy config: `infrastructure/caddy/Caddyfile`.
- CI/CD workflows: `.github/workflows/build-and-deploy.yml`, `manual-deploy.yml`, `manual-release.yml`, `copy-and-deploy.yml`.
- Out of scope: Go backend application code (see `backend-go.instructions.md`), frontend TypeScript/Next.js code.

---

## Quick Start (Get Up to Speed Fast)

When dropped into an infrastructure task, do this first:

1. **Identify the layer** — is this Terraform (cloud), Docker Compose (local dev), reverse proxy (routing), CI/CD (workflows), or Dockerfile (build)?
2. **Find the primary compose file** — `ls docker-compose*.yml compose*.yml`, then check which one the README, task runner, or CI uses. Examples below use `docker-compose.dev.yml`.
3. **Find the local proxy config** — for example `infrastructure/caddy/Caddyfile`.
4. **Find the Terraform roots and modules** — `rg -l 'backend "|required_version' infrastructure` locates roots; `rg -n 'source *=' infrastructure` shows module composition.
5. **Compare environment roots** — for example `infrastructure/stg/main.tf` and `infrastructure/prd/main.tf` compose one module with environment-specific values.
6. **Read the project's Terraform policy** if it has one, for example `infrastructure/terraform.md`.
7. **Check deploy workflow parity** — Cloud Run resources should have matching deploy entries in the release and manual-deploy workflows unless a resource is intentionally Terraform-only.
8. **Do not run `docker compose down` on a shared stack** — stop individual services; shared databases and caches may hold state other work depends on.

**Primary local dev command:**

```bash
docker compose -f docker-compose.dev.yml up -d
```

**Example service dependency chain** (verify with `docker compose -f docker-compose.dev.yml config`):

```
nextjs (port 3000)
  └─ api (port 8080)
       └─ postgres (port 5432)
       └─ pgadmin (port 8888)
       └─ mongo-express (port 8081)
       └─ redis-insight (port 5540)
       └─ caddy (ports 4443, 4444, 443)
```

**Example local URLs** (read the real hosts and ports from the proxy config):

| What            | URL                                          | Proxies to      |
| --------------- | -------------------------------------------- | --------------- |
| App UI          | `https://app.example.test:4443/`        | `nextjs:3000`   |
| App API         | `https://app.example.test:4444/api/...` | `api:8080` |

**Hosts file entry, if the local hostname does not resolve to loopback:**

```
127.0.0.1 app.example.test
```

---

## Fast Task Playbooks

### Start the local dev environment

1. Start any sibling services the project documents as prerequisites. Resolve their location from configuration, such as an environment variable, rather than assuming a directory name:

   ```bash
   : "${DEPENDENCY_ROOT:?Set DEPENDENCY_ROOT to the sibling service checkout}"
   docker compose -f "$DEPENDENCY_ROOT/docker-compose.yml" up -d
   ```

2. Copy `backend/.env.dist` to `backend/.env.docker` if not present; fill in secrets.
3. Export host UID/GID for the nextjs container: `export LOCAL_UID="$(id -u)" LOCAL_GID="$(id -g)"`.
4. Start the stack: `docker compose -f docker-compose.dev.yml up -d`.
5. Verify: browse `https://app.example.test:4443/` (accept self-signed cert).

### Restart a single service (without tearing down the stack)

```bash
# Rebuild + restart only nextjs:
docker compose -f docker-compose.dev.yml up -d --build --no-deps nextjs

# Stop only api:
docker compose -f docker-compose.dev.yml stop api

# View logs:
docker compose -f docker-compose.dev.yml logs -f --tail=200 nextjs
```

### Switch the frontend dev bundler

Use this only when the compose file defines a bundler switch such as `DEV_BUNDLER`.

```bash
# Default (Turbopack):
docker compose -f docker-compose.dev.yml up -d --build --no-deps nextjs

# Opt-out to Webpack:
DEV_BUNDLER=webpack docker compose -f docker-compose.dev.yml up -d --build --no-deps nextjs

# Try Rspack:
DEV_BUNDLER=rspack docker compose -f docker-compose.dev.yml up -d --build --no-deps nextjs
```

### Run a Terraform plan (staging)

```bash
# Login to Terraform Cloud first
terraform login

# Init
terraform -chdir=infrastructure/stg init

# Format check
terraform fmt -check -recursive infrastructure/

# Validate
terraform -chdir=infrastructure/stg validate

# Plan
terraform -chdir=infrastructure/stg plan -out=tfplan
```

### Add a new secret for a Cloud Run service

1. Add `google_secret_manager_secret`, `_iam_member`, and `_version` resources to `infrastructure/modules/app/secrets.tf` — follow the triple-block pattern (secret → IAM → version).
2. Add an `env` block referencing the secret in the relevant `.tf` service file (e.g., `api.tf`, `consumers.tf`).
3. Add the secret name as a `depends_on` entry in the service resource.
4. Run `terraform plan` to verify.

### Deploy to staging via CI

Deploy only when the user has asked for it. In this example, trigger the **Manual Release** workflow from `main`, or use **Manual Deploy** with the target environment and ref.

- `manual-release.yml`: semantic-release → build all services → deploy to staging → copy + deploy to production.
- `manual-deploy.yml`: build + deploy a specific ref to a chosen environment.

---

## Critical Gotchas

| # | Gotcha | Correct pattern |
| --- | --- | --- |
| 1 | `docker compose down` removes shared databases and caches | Stop or restart individual services |
| 2 | Repositories often carry several compose files | Use the one the README, task runner, or CI uses; treat the others as special-purpose |
| 3 | `credentials = file("...")` in a Terraform provider | Use WIF/OIDC or ADC; remove static keys if found |
| 4 | New production deploy paths that rely on `:latest` | Pass immutable release tags, SHAs, or digests |
| 5 | Local TLS certificates are self-signed | Keep the certificate and key local and ignored; never reuse them in production |
| 6 | A container that writes to a bind mount as root | Map the host UID/GID, for example `LOCAL_UID` and `LOCAL_GID`, or build artifacts become root-owned |
| 7 | Terraform creates Cloud Run with a placeholder image | CI/CD overrides `image`; `lifecycle.ignore_changes` prevents drift |
| 8 | Cloud Run reaches Cloud SQL through a unix socket | Mount the volume at `/cloudsql/<CONNECTION_NAME>` rather than assuming TCP |
| 9 | Secret versions in Terraform contain placeholders | Set real values in Secret Manager after the first apply; anything in Terraform also lands in state |
| 10 | An `external: true` network must already exist | Start the stack that owns it, or create it, before starting this one |
| 11 | Frontend public variables are baked into images | Rebuild the frontend for production instead of promoting the staging image |
| 12 | Terraform state is remote | Confirm the backend and workspace before `init`, `plan`, or any state operation |
| 13 | Provider versions drift between roots | Pin them in environment roots and commit the lock file |
| 14 | Stateful resources can have `prevent_destroy = true` | A destroy plan fails by design; do not remove the guard to make a plan pass |

---

## Directory Structure

### Example Terraform layout

```
infrastructure/
├── terraform.md                 # Project Terraform policy
├── caddy/Caddyfile              # Local reverse proxy
├── modules/
│   ├── app/                     # Application stack
│   │   ├── main.tf              # Provider requirements, project data sources
│   │   ├── variables.tf         # Input contract
│   │   ├── outputs.tf           # Output contract
│   │   ├── api.tf               # Cloud Run service: app-backend
│   │   ├── nextjs.tf            # Cloud Run service: app-frontend
│   │   ├── consumers.tf         # Cloud Run service: app-consumers
│   │   ├── email-job.tf         # Cloud Run job
│   │   ├── sql.tf               # Cloud SQL primary and read replica
│   │   ├── redis.tf             # Redis
│   │   ├── secrets.tf           # Secret Manager secrets and IAM
│   │   ├── service-accounts.tf  # Deployment identity and WIF/OIDC
│   │   ├── artifact-registry.tf # Image repositories
│   │   └── storage.tf           # Bucket, CDN backend, HTTPS proxy
│   └── certmap/                 # Certificate Manager map and DNS authorization
├── stg/                         # Staging root: main.tf, locals.tf, iam.tf
└── prd/                         # Production root: main.tf, locals.tf
```

### Dockerfiles

Read base image tags from the Dockerfile on the active branch. Do not copy a tag from another branch or from memory.

| Example Dockerfile | Builds | Typical base |
| --- | --- | --- |
| `app/Dockerfile` | Frontend production image | Node alpine |
| `app/Dockerfile.dev` | Frontend development image | Node alpine |
| `backend/services/<name>/Dockerfile` | Backend service image | Go builder with a minimal runtime |
| `backend/jobs/<name>/Dockerfile` | Backend job image | Go builder with a minimal runtime |
| `.storybook/Dockerfile` | Static Storybook build | Node builder with unprivileged nginx |

---

## Naming Conventions

| Concern                     | Convention                      | Example                                                       |
| --------------------------- | ------------------------------- | ------------------------------------------------------------- |
| GCP projects                | `<project-prefix>-{env}` | `example-project-stg`                                 |
| Cloud Run services          | kebab-case                      | `app-backend`, `app-frontend`, `app-consumers`          |
| Cloud Run jobs              | kebab-case                      | `email-job`, `document-export` |
| Terraform files (modules)   | Functional names, kebab-case    | `api.tf`, `redis.tf`, `secrets.tf`                      |
| Terraform files (env roots) | `main.tf` + `locals.tf`         | `infrastructure/stg/main.tf`                                  |
| Terraform variables         | snake_case                      | `project`, `app_backend_min_instances`                      |
| Terraform outputs           | snake_case                      | `github_actions_service_account_email`                        |
| Terraform resources         | snake_case with dots            | `google_cloud_run_v2_service.app_backend`                   |
| Docker containers           | snake_case with prefix          | `app_nextjs`, `api`, `app_postgres`                  |
| Docker volumes              | kebab-case                      | `go-mod-cache`, `nextjs-node-modules`               |
| Secrets in GSM              | SCREAMING_SNAKE_CASE            | `SQL_URI`, `JWT_SECRET`, `MONGO_URI`                          |
| GAR repository              | kebab-case                      | `app`                                                         |
| Labels                      | per organization policy         | `owner_team`, `environment`, `cost_center`                    |

---

## Terraform Patterns

### Version and Provider Policy

Pin the Terraform CLI range and provider versions in each environment root. Read the current values from the root and its lock file; the versions here only show the shape:

```hcl
terraform {
  required_version = "~> 1.7.0"

  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "5.33.0"
    }
  }
}
```

Commit `.terraform.lock.hcl`. Upgrade via explicit PRs with plan diffs.

Terraform 1.10 added ephemeral values and 1.11 added write-only arguments. Both can keep secrets out of state. Use them only after an explicit upgrade PR updates `required_version`, providers, CI, and plans together.

### State Management

Use the remote backend the project already configures, with one workspace or state prefix per environment. Example with HCP Terraform:

```hcl
terraform {
  backend "remote" {
    hostname     = "app.terraform.io"
    organization = "example-org"
    workspaces {
      name = "app-stg"  # or app-prd
    }
  }
}
```

### Module Composition Pattern

Environment roots are thin composition layers. Shared resource definitions live in a module such as `modules/app/`:

```hcl
module "app" {
  source                     = "../modules/app"
  project                    = local.project
  region                     = local.region
  environment                = local.environment
  vpc_connector              = local.vpc_connector
  app_backend_min_instances  = 1
  app_backend_max_instances  = 1
  app_frontend_min_instances = 1
  app_frontend_max_instances = 1
  frontend_domain            = local.frontend_domain
  # ... additional vars
}
```

### Variable and Output Contract Pattern

Treat module interfaces as stable contracts:

- Define explicit `type` and `description` for every input variable.
- Define explicit `description` for outputs and keep output names stable.
- Mark values as `sensitive = true` when they can expose credentials, tokens, or connection data.
- Prefer narrowly scoped outputs (only what downstream roots/workflows need).
- Add validation or lifecycle preconditions when a variable combination is illegal or only valid for one environment. Example: enabling an optional access toggle requires a non-empty service account ID.
- Keep env-specific values in `stg/`, `prd/`, or `test/`; do not hide production behavior behind module defaults.

This keeps module upgrades safer and reduces accidental secret exposure in CLI output and logs.

### Change Safety Pattern

Before changing infrastructure semantics, trace both sides of the contract:

- For a Cloud Run service or job, inspect its `.tf` resource, Dockerfile, workflow entries, secrets, IAM bindings, and runtime env vars together.
- For IAM changes, prefer additive `google_project_iam_member` or scoped service-account IAM resources. Avoid authoritative bindings unless replacing the full policy is the verified intent.
- For databases, Redis, storage buckets, DNS, certs, and CDN resources, treat deletion, replacement, location, tier, and retention changes as high risk. Call out the plan impact and rollback path in the PR.
- For `lifecycle.ignore_changes`, use it only for fields intentionally owned outside Terraform, such as Cloud Run image fields deployed by CI or dashboard JSON edited in the console.
- For import, state moves, and `moved` blocks, include a clear migration/reconciliation rationale and run plans for every affected environment.

### Data Source Minimization

Prefer direct references to resources managed in the same root/module instead of redundant data lookups.

- Use managed resource attributes directly when available (for example, from `google_*` resources created in the same graph).
- Use data sources only when reading truly external resources or cross-project state that is not managed in the current Terraform graph.
- Avoid duplicate data-source reads for resources already declared in configuration; duplicate lookups increase plan noise and drift risk.

### Cloud Run Service Pattern

Follow the existing service resource in the module. A typical shape:

```hcl
resource "google_cloud_run_v2_service" "app_backend" {
  name     = "app-backend"
  location = var.region
  ingress  = "INGRESS_TRAFFIC_ALL"

  template {
    scaling {
      min_instance_count = var.app_backend_min_instances
      max_instance_count = var.app_backend_max_instances
    }

    volumes {
      name = "cloudsql"
      cloud_sql_instance {
        instances = [
          google_sql_database_instance.app_backend_instance.connection_name,
          google_sql_database_instance.app_backend_read_replica_instance.connection_name
        ]
      }
    }

    containers {
      image = "us-docker.pkg.dev/cloudrun/container/hello"  # Placeholder; overridden at deploy

      startup_probe {
        initial_delay_seconds = 10
        http_get {
          path = "/health-check"
        }
      }

      liveness_probe {
        initial_delay_seconds = 10
        http_get {
          path = "/health-check"
        }
      }

      # Env vars: mix of plain values and secret references
      env {
        name  = "ADDRESS"
        value = ":8080"
      }
      env {
        name = "SQL_URI"
        value_source {
          secret_key_ref {
            secret  = google_secret_manager_secret.sql_uri.id
            version = "latest"
          }
        }
      }
    }

    vpc_access {
      connector = var.vpc_connector
      egress    = "PRIVATE_RANGES_ONLY"
    }
  }

  lifecycle {
    ignore_changes = [template[0].containers[0].image]  # Image managed by CI/CD
  }

  traffic {
    type    = "TRAFFIC_TARGET_ALLOCATION_TYPE_LATEST"
    percent = 100
  }
}
```

Key patterns:

- **Placeholder image**: `us-docker.pkg.dev/cloudrun/container/hello` — CI/CD deploys the real image.
- **`ignore_changes` on image**: prevents Terraform from reverting CI/CD deployments.
- **VPC access**: services that reach private resources use the configured connector; pass it in as a variable.
- **Traffic**: `percent = 100` on the latest revision exposes all users at once. Plan detection and rollback accordingly.
- **Cloud SQL unix socket**: mounted as volume at `/cloudsql/<connection_name>`.

### Cloud Run Job Pattern

One-off and scheduled jobs use `google_cloud_run_v2_job`:

```hcl
resource "google_cloud_run_v2_job" "email_job" {
  name     = "email-job"
  location = var.region

  template {
    template {
      volumes {
        name = "cloudsql"
        cloud_sql_instance {
          instances = [
            google_sql_database_instance.app_backend_instance.connection_name
          ]
        }
      }

      containers {
        image = "us-docker.pkg.dev/cloudrun/container/hello"
        env {
          name = "SQL_URI"
          value_source {
            secret_key_ref {
              secret  = google_secret_manager_secret.sql_uri.id
              version = "latest"
            }
          }
        }
        volume_mounts {
          name       = "cloudsql"
          mount_path = "/cloudsql"
        }
      }

      vpc_access {
        connector = var.vpc_connector
        egress    = "PRIVATE_RANGES_ONLY"
      }
    }
  }

  lifecycle {
    ignore_changes = [template[0].template[0].containers[0].image]
  }
}
```

Include the `cloudsql` volume mount and `vpc_access` blocks whenever the job connects to Cloud SQL or private VPC resources. Set the job's task timeout, retry count, and parallelism deliberately, and make retried work idempotent.

### Secret Management Pattern

Define each application secret with three blocks, for example in `secrets.tf`:

```hcl
# 1. Define the secret
resource "google_secret_manager_secret" "sql_uri" {
  secret_id = "SQL_URI"
  replication { auto {} }
  depends_on = [google_project_iam_member.tf-sa-secret-manager-admin]
}

# 2. Grant access to the service's runtime identity
resource "google_secret_manager_secret_iam_member" "sql_uri-access" {
  secret_id  = google_secret_manager_secret.sql_uri.id
  role       = "roles/secretmanager.secretAccessor"
  member     = "serviceAccount:${google_service_account.app_backend.email}"
}

# 3. Set initial placeholder value
resource "google_secret_manager_secret_version" "sql_uri-version-data" {
  secret      = google_secret_manager_secret.sql_uri.id
  secret_data = "CHANGE_ME" # pragma: allowlist secret
}
```

Derive the secret inventory from source rather than copying a list into documentation:

```bash
rg -n 'secret_id *=' infrastructure
rg -n 'secret_key_ref' infrastructure
```

Operational notes:

- Initial `secret_version` values are placeholders or bootstrap values. Do not paste real secret values into Terraform, docs, PR comments, logs, or chat.
- When a service reads a new secret, add both the `value_source.secret_key_ref` and the secret version dependency so first apply/deploy ordering is explicit.
- Prefer a dedicated runtime service account per service over the default compute account, so each secret has the fewest readers.
- Prefer a separate secret when a batch or migration job needs different access from the long-running services.

---

## Database Infrastructure

Read instance tiers, versions, connection limits, and backup settings from Terraform before reasoning about capacity or recovery.

### Cloud SQL (Postgres)

- **Read replica**: route only queries that tolerate replication lag to it.
- **Connection**: unix socket through the Cloud SQL integration (volume mount `/cloudsql/<connection_name>`).
- **Connection budget**: maximum service instances multiplied by pool size, plus jobs and migrations, must stay below the instance limit.
- **SSL**: require encrypted connections, for example `ssl_mode = "ENCRYPTED_ONLY"`.
- **Backups**: enable automated backups and point-in-time recovery in production, and rehearse a restore.
- **Deletion protection**: enable on production primaries and replicas.

Differences between environments deserve an explicit comparison, because a staging result does not transfer when they differ:

| Setting | Compare |
| --- | --- |
| Service memory and CPU | Per service and environment |
| Minimum and maximum instances | Cold starts, connection count, and cost |
| SQL tier and backups | Query timing and recovery |
| Cache TTLs | Staging can disable caches that production relies on |
| CDN and custom domains | Present in only some environments |

### Redis

- Decide whether the data is disposable. A basic, non-replicated tier loses it on failure or maintenance.
- Protect instances that hold sessions or other durable state with `prevent_destroy = true`.

### MongoDB

- When the cluster is managed externally, pass the connection string as a secret and manage organization-level settings in a separate Terraform root.

### Local databases

Read images, ports, and development credentials from the compose file. Use throwaway local credentials, bind published ports to loopback, and never reuse a shared-environment password.

---

## Container Networking and Port Map

### Docker Compose Networks

```yaml
networks:
    backend:
        driver: bridge # Internal application services
    shared:
        external: true # Created by another stack
```

### Example Port Map (Local Dev)

Verify with `docker compose -f docker-compose.dev.yml ps`.

| Port | Service |
| --- | --- |
| 3000 | Next.js frontend |
| 4443 | Proxy to the frontend (HTTPS) |
| 4444 | Proxy to the API (HTTPS) |
| 5432 | PostgreSQL |
| 8080 | API |
| 9229 | Node.js debugger |

---

## Volume Management

### Named Volumes

Example named volumes for heavy or volatile directories:

| Volume                   | Purpose                      | Mount Point         |
| ------------------------ | ---------------------------- | ------------------- |
| `go-mod-cache` | Go module cache (api)   | `/go/pkg/mod`       |
| `nextjs-node-modules`    | Node modules (nextjs)        | `/app/node_modules` |
| `nextjs-next-cache`      | Next.js build cache (nextjs) | `/app/.next`        |
| `nextjs-yarn-cache`      | Yarn cache (nextjs)          | `/tmp/.yarn-cache`  |

### Bind Mounts

| Host Path                          | Container Path             | Service  |
| ---------------------------------- | -------------------------- | -------- |
| `./app`                            | `/app`                     | nextjs   |
| `./backend/internal`               | `/app/internal`            | api |
| `./backend/.air.docker.toml`       | `/app/.air.docker.toml`    | api |
| `./backend/.env.docker`            | `/app/.env`                | api |
| `./backend/services/api/main.go`   | `/app/main.go`             | api |
| `./.data/postgres`                 | `/var/lib/postgresql/data` | postgres |
| `./infrastructure/caddy/Caddyfile` | `/etc/caddy/Caddyfile`     | caddy    |
| `./infrastructure/caddy/`          | `/etc/ssl/private`         | caddy    |

---

## Environment Variable Management

### Frontend Environment Files

In this example, env files under `app/env/` are baked into the Docker image at build time. Commit only non-secret public configuration:

| File                            | Environment       | Used By                                  |
| ------------------------------- | ----------------- | ---------------------------------------- |
| `app/env/.localdevelopment.env` | Local dev         | Docker Compose nextjs                    |
| `app/env/.staging.env`          | Staging           | Cloud Run build                          |
| `app/env/.production.env`       | Production        | Cloud Run build                          |
| `app/.env.test`                 | CI test           | GitHub Actions (`frontend-validate.yml`) |

A compose service can set `APP_ENV=localdevelopment` to select the matching file.

### Backend Environment

Copy the committed template, such as `backend/.env.dist`, to the ignored local file and fill in development values. Typical keys cover the runtime environment, CORS origins, database and cache connection strings, token-signing secrets, CMS credentials, and cache TTLs. Read the actual keys from the template and the configuration loader.

### Cloud Run Environment Variables

Define plain values inline in the service's Terraform resource and reference secrets through `secret_key_ref`. A Sentry DSN is not an access credential, but pass it through a variable so each environment and adopting project sets its own.

When a variable is added, update the configuration loader, the env template, the Terraform resource for every environment, and any job that loads the same configuration.

---

## TLS and Certificate Configuration

### Local Dev (Self-Signed)

```
tls /etc/ssl/private/local.crt /etc/ssl/private/local.key
```

- Cert/key files: `infrastructure/caddy/local.crt`, `infrastructure/caddy/local.key`. Generate them locally and keep the key out of Git.
- Mounted into Caddy container at `/etc/ssl/private/`.
- Prefer trusting the local CA in containers with `NODE_EXTRA_CA_CERTS`. `NODE_TLS_REJECT_UNAUTHORIZED=0` disables all certificate checks for the process; never set it outside local development.

### Production (GCP Certificate Manager)

- Uses `google_certificate_manager_certificate` with DNS authorization.
- Certificate maps link domains to managed certs.
- Set a TLS policy with a minimum version of 1.2 or later.

---

## Caddy Reverse Proxy Configuration

Example Caddyfile:

```caddyfile
{
  servers {
    protocols h1 h2
  }
}

# Frontend proxy — port 4443
https://app.example.test:4443 {
  tls /etc/ssl/private/local.crt /etc/ssl/private/local.key

  reverse_proxy nextjs:3000
}

# API proxy — port 4444
https://app.example.test:4444 {
  tls /etc/ssl/private/local.crt /etc/ssl/private/local.key

  route /api/* {
    uri strip_prefix /api
    reverse_proxy api:8080
  }
}
```

**Routing rules:**

| URL Pattern         | Action                | Target                     |
| ------------------- | --------------------- | -------------------------- |
| `:4443/*` (default) | Reverse proxy         | `nextjs:3000`              |
| `:4444/api/*`       | Strip `/api`, proxy   | `api:8080`            |

---

## Service Dependency Graph

Build the graph from Terraform references before judging blast radius: for each service and job, list its database, cache, secret, queue, storage, and outbound dependencies. An example:

```
app-frontend ──▶ app-backend ──▶ Cloud SQL (primary + replica)
                      │     └──▶ Redis
                      ├────────▶ Secret Manager
                      └────────▶ topic ──▶ app-consumers ──▶ Cloud SQL

scheduler ──▶ email-job ──▶ Cloud SQL
```

---

## CI/CD Pipeline Infrastructure

### Workflow Overview

| Example workflow | Trigger | Purpose |
| --- | --- | --- |
| `manual-release.yml` | `workflow_dispatch` | Version, build and deploy staging, then promote or build and deploy production |
| `manual-deploy.yml` | `workflow_dispatch` | Build and deploy a specific ref to a chosen environment |
| `build-and-deploy.yml` | `workflow_call` | Build an image, push it, and deploy to Cloud Run |
| `copy-and-deploy.yml` | `workflow_call` | Copy a tested image to the production registry and deploy it |
| `backend-validate.yml` | PR paths under `backend/` | Lint, test, and module tidiness |
| `frontend-validate.yml` | PR paths under `app/` | Lint, type-check, and test |

### Release Flow

```
version tag ──▶ build + deploy staging ──▶ verify ──▶ production
                                                      ├─ backend and jobs: copy tested image
                                                      └─ frontend: rebuild (env baked in)
```

Copying a tested backend image keeps the production artifact identical to the one verified in staging. A frontend with build-time variables needs a production rebuild, so verify it separately.

### Authentication (WIF/OIDC)

1. Create a dedicated deployment service account.
2. Create a Workload Identity Pool with an OIDC provider for `token.actions.githubusercontent.com`.
3. Restrict it with an attribute condition on the repository, not only the owner. An owner-only condition lets any repository in the organization request the identity. Restrict production to the release branch or environment as well.
4. Grant only the roles the deploy needs, typically `artifactregistry.writer`, `run.developer`, and `iam.serviceAccountUser` on the runtime identities.

Usage in a workflow:

The job also needs `permissions: id-token: write`.

```yaml
- uses: google-github-actions/auth@v2
  with:
      workload_identity_provider: projects/${{ vars.PROJECT_NUMBER }}/locations/global/workloadIdentityPools/${{ vars.WIF_POOL }}/providers/${{ vars.WIF_PROVIDER }}
      service_account: ${{ vars.DEPLOY_SERVICE_ACCOUNT }}
```

### Deployment Parity

- New Cloud Run services and jobs need Terraform resources plus entries in each deploy workflow.
- Record for each deployable its type (service or job), Dockerfile, build context, and build arguments, so a missing workflow entry is visible in review.
- If a resource is intentionally limited to one environment, document that in both the Terraform inputs and the workflow.

---

## IAM and Service Accounts

- Keep the Terraform apply identity, the CI deploy identity, and each runtime identity separate.
- Review broad administrative roles on the apply identity, such as secret, network, storage, and service-account administration. Scope them to the resources Terraform manages.
- A cross-environment grant should be read-only and named for its purpose:

```hcl
# The production deploy identity copies tested images from staging.
resource "google_project_iam_member" "prd_deployer_reads_staging_images" {
  project = local.project
  role    = "roles/artifactregistry.reader"
  member  = "serviceAccount:${var.production_deploy_service_account}"
}
```

---

## GCS Storage and CDN

- Name buckets per environment and set location and lifecycle rules explicitly.
- Public buckets should grant object read without listing. Confirm that everything written there is meant to be public.
- Configure CORS origins per environment through a variable.
- Gate optional CDN, HTTPS proxy, and certificate resources on a domain variable.

---

## Artifact Registry

- Keep release-tagged images and expire untagged or old images with a cleanup policy. Confirm that the retention period covers the rollback window.
- Prefer `immutable_tags = true` for release repositories. If mutable tags are enabled, deploy by digest.

---

## Sibling Service Integration

Local development can depend on services owned by another repository.

- Document each dependency, its owner, and how to start it.
- Take its location from configuration, such as `DEPENDENCY_ROOT`. A fixed relative path breaks in worktrees and other checkouts.
- A shared network declared `external: true` must be created by its owning stack first.
- Cookies are scoped by host, not port. Applications on the same local hostname with different ports share them, which can hide or cause authentication problems.

---

## Monitoring and Observability

### Cloud Monitoring Dashboard

- Cover request latency, request count, and error rate for each service.
- Decide who owns the dashboard. If operators edit it in the console, use `ignore_changes = [dashboard_json]`; otherwise keep Terraform authoritative.

### Error tracking and traces

- Configure the DSN, environment, and release per deployment, and set trace sampling explicitly.
- Pass source-map upload tokens as build secrets, not build arguments, because arguments can persist in image history.

---

## Docker Best Practices

### Production Dockerfiles

**Backend** (`backend/services/api/Dockerfile`):

```dockerfile
# Use the Go version from go.mod and the active Dockerfile.
ARG GO_VERSION
FROM golang:${GO_VERSION}-alpine AS build-stage
WORKDIR /app
COPY go.mod go.sum ./
RUN go mod download
COPY internal ./internal
COPY services/api ./services/api
RUN CGO_ENABLED=0 GOOS=linux go build -trimpath -ldflags="-s -w" -o /api ./services/api

FROM gcr.io/distroless/static-debian12:nonroot
COPY --from=build-stage /api /api
EXPOSE 8080
ENTRYPOINT ["/api"]
```

Patterns: multi-stage build, `CGO_ENABLED=0` for static binary, `-trimpath -ldflags="-s -w"` for smaller output, and a minimal non-root runtime stage.

**Frontend** (`app/Dockerfile`):

```dockerfile
FROM node:22-alpine AS deps           # Install deps
FROM node:22-alpine AS builder        # Build with APP_ENV
  COPY /env/.${APP_ENV}.env .env      # Bake env at build time
  RUN yarn build
FROM node:22-alpine AS runner         # Production runtime
  COPY --from=builder /app/.next/standalone ./
  COPY --from=builder /app/.next/static ./.next/static
  USER nextjs
  EXPOSE 3000
  CMD ["node", "server.js"]
```

Patterns: 3-stage build (deps → builder → runner), non-root user, Next.js standalone output.

### Dev Dockerfiles

**Backend dev** (`backend/services/api/Dockerfile.dev`): Go image with digest pin, tools stage for `go generate`, hot-reload via `air`.

**Frontend dev** (`app/Dockerfile.dev`): Minimal `node:22-alpine`, creates empty `.next`/`node_modules` dirs with 1777 perms for named volumes, no code baked in (volumes handle it).

---

## Required Conventions

### Do

1. Use the project's primary compose file for local orchestration.
2. Stop/restart individual services; **never** run `docker compose down` on the full stack.
3. Pin provider versions exactly in environment roots (`= x.y.z`).
4. Keep environment roots thin — composition and variable wiring only.
5. Use the secret triple-block pattern (secret → IAM → version) in `secrets.tf`.
6. Use `lifecycle { ignore_changes = [template[0].containers[0].image] }` on all Cloud Run resources.
7. Use Cloud SQL unix socket connections (volume mount), not TCP.
8. Use VPC access with `PRIVATE_RANGES_ONLY` egress on services that need private resources.
9. Deploy backend images by copying from staging GAR to production GAR.
10. Use WIF/OIDC for CI/CD authentication — no static service account keys.
11. Set `deletion_protection = true` on production database instances.
12. Run `terraform fmt -check -recursive infrastructure/` before committing.
13. Run `terraform validate` before applying.
14. Export `LOCAL_UID`/`LOCAL_GID` before starting the nextjs container.
15. Apply the labels your organization requires to all resources.
16. Add plan-impact notes for changes that replace or resize stateful resources, change public ingress, alter IAM, or change production scaling.
17. Keep Cloud Run image ownership explicit: Terraform creates the resource with the placeholder image; CI/CD owns later image changes.
18. Prefer environment-scoped toggles for optional infrastructure such as Storybook and agent access, and validate illegal toggle combinations with preconditions.

### Don't

- Don't start a special-purpose or legacy compose file for routine local development.
- Don't set `credentials = file("...")` in Terraform providers.
- Don't add new production deploy workflows that depend on mutable tags (`:latest`) instead of release tags, SHAs, or other reviewed immutable refs.
- Don't store secrets in `.tfvars`, `.auto.tfvars`, or variable defaults.
- Don't use local Terraform state or switch the configured remote backend as part of another change.
- Don't use routine `terraform import` workflows; only use import for migration/reconciliation with explicit PR rationale and review notes.
- Don't use `null_resource`, `local-exec`, or `remote-exec` for core provisioning.
- Don't edit dashboard JSON in Terraform when `ignore_changes` gives the console ownership; the change has no effect.
- Don't hardcode project IDs in modules — use variables.
- Don't manually edit `.terraform.lock.hcl` — run `terraform init -upgrade` to update.
- Don't bypass the `build-and-deploy.yml` reusable workflow for deployments.
- Don't grant IAM roles broader than needed — follow least privilege.
- Don't run the nextjs container as root — permission issues cascade.
- Don't run manual `terraform state rm`, `terraform state mv`, or `terraform state push` in normal workflows; break-glass only, with reviewer approval and a rollback note in the PR.
- Don't add authoritative IAM bindings or policy resources unless the PR proves it owns the full member set.

---

## Stack-Specific Examples

### Example A: Add a new Cloud Run service

1. Create `infrastructure/modules/app/new-service.tf` with a `google_cloud_run_v2_service` resource.
2. Follow the Cloud Run service pattern: placeholder image, scaling vars, health checks, VPC access, `lifecycle.ignore_changes`.
3. Add required secrets to `secrets.tf` following the triple-block pattern.
4. Add variables to `variables.tf` for scaling and config.
5. Wire the module inputs in `infrastructure/stg/main.tf` and `infrastructure/prd/main.tf`.
6. Add deploy jobs to `.github/workflows/manual-release.yml` and `manual-deploy.yml`; decide whether production should rebuild or copy from staging.
7. Create a production Dockerfile in `backend/services/<name>/Dockerfile`.
8. Run `terraform plan` in each affected environment to verify replacement, IAM, ingress, and cost impact.

### Example B: Add a new secret for an existing service

1. Add the secret triple-block (secret + IAM + version) to `infrastructure/modules/app/secrets.tf`.
2. Add the `env` block with `value_source.secret_key_ref` to the service's `.tf` file.
3. Add the secret version to the service's `depends_on` list.
4. Add the `TF_VAR_` or update the value manually in GSM after apply.
5. Run `terraform plan` to verify.

### Example C: Add a new Docker Compose service for local dev

1. Add the service definition to `docker-compose.dev.yml` under the `services:` key.
2. Assign to the `backend` network (and the external shared network only if it needs a sibling service).
3. Add any named volumes to the `volumes:` section at the bottom of the file.
4. Update the `depends_on` chain if other services need this one.
5. Rebuild: `docker compose -f docker-compose.dev.yml up -d --build <service-name>`.

### Example D: Rotate the local dev TLS certificate

1. Generate a new self-signed cert: `openssl req -x509 -nodes -days 365 -newkey rsa:2048 -keyout infrastructure/caddy/local.key -out infrastructure/caddy/local.crt -subj "/CN=app.example.test" -addext "subjectAltName=DNS:app.example.test"`.
2. Restart Caddy: `docker compose -f docker-compose.dev.yml restart caddy`.
3. Trust the new certificate locally and confirm that the key is ignored by Git.

### Example E: Modify Caddy routing

1. Edit `infrastructure/caddy/Caddyfile`.
2. Restart Caddy only: `docker compose -f docker-compose.dev.yml restart caddy`.
3. Verify routing: `curl -k https://app.example.test:4443/` and `curl -k https://app.example.test:4444/api/health-check`.

---

## Verification Checklist

- [ ] `terraform fmt -check -recursive infrastructure/` passes.
- [ ] `terraform -chdir=infrastructure/stg validate` passes.
- [ ] `terraform -chdir=infrastructure/prd validate` passes.
- [ ] IaC security scan gate passes: run `tfsec infrastructure/` or `checkov -d infrastructure/` (optional secondary scan: `trivy config infrastructure/`).
- [ ] Optional Terraform native test gate: if `.tftest.hcl` tests exist, run `terraform -chdir=infrastructure/stg test`; if not, keep `plan` as the default verification path.
- [ ] `docker compose -f docker-compose.dev.yml config -q` passes (compose config validation).
- [ ] No secrets or credentials committed (check `secrets.tf` for `CHANGE_ME` / `REPLACE-ME` placeholders only).
- [ ] All Cloud Run services have `lifecycle.ignore_changes` on `image`.
- [ ] Long-running Cloud Run services have health check probes where the runtime exposes a health endpoint; document intentional exceptions such as static Storybook.
- [ ] All secrets follow the triple-block pattern (secret → IAM → version).
- [ ] Any lint/policy suppressions (Terraform, security scan, policy checks) include explicit justification and scope.
- [ ] Provider versions pinned exactly in environment roots.
- [ ] New services added to both `manual-release.yml` and `manual-deploy.yml`.
- [ ] Optional or staging-only resources have explicit env toggles and workflow coverage notes.
- [ ] IAM changes use additive member resources unless authoritative ownership is intentional and reviewed.
- [ ] Stateful resource changes include plan-impact notes for deletion, replacement, resize, region, backups, and rollback.
- [ ] Docker containers do not run as root in production (use non-root users).
- [ ] Named volumes declared in docker-compose for heavy/volatile directories.
- [ ] `LOCAL_UID`/`LOCAL_GID` exported for nextjs container.
- [ ] Required organization labels attached to all new resources.

## External References

These external style/testing/sensitive-data references are intentionally concise and should be treated as supporting guidance, not repo policy overrides.

- Terraform style guide: [https://developer.hashicorp.com/terraform/language/style](https://developer.hashicorp.com/terraform/language/style)
- Terraform native tests (`terraform test`, `.tftest.hcl`): [https://developer.hashicorp.com/terraform/language/tests](https://developer.hashicorp.com/terraform/language/tests)
- Managing sensitive data (`sensitive`, secret-handling patterns): [https://developer.hashicorp.com/terraform/language/manage-sensitive-data](https://developer.hashicorp.com/terraform/language/manage-sensitive-data)

---

## Change and Maintenance Metadata

- Update `<!-- Last verified: ... -->` on every substantive edit.
- Re-verify when any of the following change:
    - Terraform module structure: `infrastructure/modules/app/*.tf`
    - Environment roots: `infrastructure/stg/main.tf`, `infrastructure/prd/main.tf`
    - Docker Compose: `docker-compose.dev.yml`
    - Caddy config: `infrastructure/caddy/Caddyfile`
    - CI/CD workflows: `.github/workflows/build-and-deploy.yml`, `manual-release.yml`, `manual-deploy.yml`
    - Dockerfiles: `app/Dockerfile*`, `backend/services/**/Dockerfile*`
    - Provider version bumps or Terraform CLI version changes
    - Secret additions/removals in `secrets.tf`
    - Service account role changes in `service-accounts.tf`
