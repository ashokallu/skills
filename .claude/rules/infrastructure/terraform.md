---
description: Terraform, container, and local-environment conventions — discovery, module structure, state, secrets, deploy parity, and change safety rules.
paths:
    - "**/*.tf"
    - "**/*.tfvars"
    - "**/*.tftest.hcl"
    - "**/docker-compose*"
    - "**/compose*.y*ml"
    - "**/Dockerfile*"
    - "**/Caddyfile"
---

<!-- markdownlint-disable MD013 MD060 -->

# Infrastructure & Terraform instructions

## Purpose and scope

Guidance for Terraform, Docker Compose, reverse proxies, database
infrastructure, secrets, deploy pipelines, TLS, and container networking.
Project facts such as paths, project IDs, service names, and versions come from
the current checkout. Where this file and a repository's own infrastructure
documentation disagree, follow the repository.

Examples use Google Cloud because its Cloud Run, Secret Manager, and Cloud SQL
resources illustrate the patterns compactly. Apply the same ideas through the
provider the repository actually uses. Names such as `app-api` and `web` are
placeholders.

Out of scope: application code (see the backend and frontend rules) and
workflow syntax (see [github-workflows.md](github-workflows.md)).

---

## Quick start: discover before editing

1. **Identify the layer**: Terraform (cloud), Compose (local dev), proxy
   (routing), CI/CD (workflows), or Dockerfile (build).
2. **Read the repository's own rules** first: `repo.md`, `README.md`, and any
   guide beside the Terraform roots.
3. **Map the roots and modules**:

   ```bash
   git ls-files '*.tf' '*.tfvars' '*.tftest.hcl' | xargs -r -n1 dirname | sort -u
   git grep -nE '^(terraform|module|provider) |backend "|required_version' -- '*.tf'
   ```

4. **Find the active Compose file.** Several often coexist; the one referenced
   by the README, task runner, or scripts is authoritative.

   ```bash
   git ls-files | grep -Ei '(^|/)(docker-)?compose[^/]*\.ya?ml$'
   docker compose -f <compose-file> config --services
   ```

5. **Find the routing layer**: proxy configuration, published ports, and
   upstream service names.
6. **Find deploy ownership**: which workflow builds, which deploys, and which
   fields Terraform deliberately ignores.
7. **Check deploy parity**: each deployable resource should have a matching
   workflow entry unless it is intentionally Terraform-only.

Record what you verified. Do not carry a service name, port, or tag over from
another repository or branch.

---

## Local environment playbooks

### Start the stack

1. Start external prerequisites first. A network declared `external: true` must
   be created by the stack that owns it.
2. Copy the documented env template to its ignored destination and fill in
   development-only values. Never commit the result.
3. Export host UID/GID if the Compose file maps the container user:
   `export LOCAL_UID="$(id -u)" LOCAL_GID="$(id -g)"`.
4. Start: `docker compose -f <compose-file> up -d`.
5. Verify through the documented URL, not only container status.

### Restart one service without tearing down the stack

```bash
# Rebuild and restart only one service:
docker compose -f <compose-file> up -d --build --no-deps <service>

# Stop only one service:
docker compose -f <compose-file> stop <service>

# View logs:
docker compose -f <compose-file> logs -f --tail=200 <service>
```

Do not run `docker compose down` on a shared stack without explicit approval.
It removes containers and networks other work may use, and `down -v` also
removes named volumes, including local databases.

### Run a Terraform plan

```bash
terraform fmt -check -recursive <infrastructure-dir>
terraform -chdir=<environment-root> init
terraform -chdir=<environment-root> validate
terraform -chdir=<environment-root> plan -out=tfplan
```

Initialization and planning can contact remote state and cloud APIs. Confirm
that the task authorizes that access. Treat the saved plan and its JSON form as
sensitive: both can contain secret values. Never apply as part of validation.

### Resolve a sibling repository from a worktree

When local development depends on a separately checked-out service, take its
location from explicit configuration and stop if it is missing:

```bash
: "${DEPENDENCY_ROOT:?Set DEPENDENCY_ROOT to the dependency checkout}"
docker compose -f "$DEPENDENCY_ROOT/<compose-file>" ps
```

A path computed relative to the current directory usually breaks inside a
worktree. If a default is useful, derive it from
`git rev-parse --path-format=absolute --git-common-dir`.

---

## Critical gotchas

| # | Gotcha | Correct pattern |
| --- | --- | --- |
| 1 | `docker compose down` on a shared stack | Stop individual services |
| 2 | Assuming any Compose file is current | Confirm which one the README, tasks, or scripts use |
| 3 | `credentials = file("...")` in a provider | Use workload identity (OIDC) or application default credentials |
| 4 | Production deploys that rely on `:latest` | Pass immutable release tags, digests, or reviewed revisions |
| 5 | Reusing local self-signed certificates elsewhere | Local development only; keep private keys out of version control |
| 6 | Dev container writes root-owned build output | Map the host UID/GID; check generated-directory ownership on startup failures |
| 7 | Terraform reverts images deployed by CI | Use a placeholder image and ignore only the image field |
| 8 | Switching a managed database connection from socket to TCP | Preserve the repository's connector and network model |
| 9 | Real secret values in Terraform | Create the container in Terraform; inject the value outside source and state where supported |
| 10 | Copying a staging frontend image to production | Rebuild when public environment values are baked in at build time |
| 11 | Copying base-image tags between branches | Read the Dockerfile and toolchain manifest on the active branch |
| 12 | Assuming state is local | Inspect the `backend` or `cloud` block in each root |
| 13 | Destroying or replacing stateful resources | Check `prevent_destroy`, deletion protection, and every `-/+` in the plan |

---

## Structure and naming

A common layout, as an illustration rather than a requirement:

```text
infrastructure/
├── modules/
│   ├── application/        # Services, jobs, data stores, secrets, IAM
│   │   ├── main.tf         # Provider requirements and shared data sources
│   │   ├── variables.tf
│   │   ├── outputs.tf
│   │   ├── api.tf          # One functional file per service or concern
│   │   ├── secrets.tf
│   │   ├── sql.tf
│   │   └── service-accounts.tf
│   └── cache/              # Small reusable module
├── staging/                # Thin environment root: composition and values
└── production/
```

| Concern | Typical convention | Example |
| --- | --- | --- |
| Services and jobs | kebab-case | `app-api`, `report-export` |
| Module files | Functional kebab-case | `api.tf`, `redis.tf`, `secrets.tf` |
| Variables and outputs | snake_case | `api_min_instances` |
| Resource labels | snake_case | `google_cloud_run_v2_service.api` |
| Volumes | kebab-case | `go-mod-cache`, `web-node-modules` |
| Secret IDs | SCREAMING_SNAKE_CASE | `DATABASE_URL` |

Follow the names already used in the target repository. Renaming a resource
address without a `moved` block plans a destroy and create.

---

## Terraform patterns

### Version and provider policy

Pin providers deliberately and commit `.terraform.lock.hcl`:

```hcl
terraform {
  required_version = "~> <supported-minor>.0"

  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "<exact-version>"
    }
  }
}
```

Upgrade through dedicated changes with plan diffs. Do not use a language
feature newer than the repository's `required_version`; ephemeral values and
write-only arguments, for example, depend on both the CLI and provider version.

### State management

- Use the configured remote backend with isolated state per environment.
- Read the backend block for the workspace or prefix. Do not guess it.
- Serialize applies; overlapping applies contend for the state lock.
- Reserve `terraform state rm`, `mv`, `push`, and `force-unlock` for break-glass
  work with reviewer approval and a rollback note.

### Module composition

Environment roots stay thin. Shared logic lives in modules:

```hcl
module "application" {
  source            = "../modules/application"
  project           = local.project
  region            = local.region
  environment       = local.environment
  api_min_instances = 1
  api_max_instances = 4
}
```

### Variable and output contracts

Treat module interfaces as stable contracts:

- Define an explicit `type` and `description` for every input.
- Describe outputs and keep their names stable.
- Mark values `sensitive = true` when they can expose credentials or connection
  data. This redacts CLI output; it does not remove the value from state.
- Expose only the outputs that downstream roots or workflows need.
- Add validation or lifecycle preconditions for illegal combinations.
- Keep environment-specific values in environment roots; do not hide production
  behavior behind module defaults.

```hcl
variable "agent_access_enabled" {
  type        = bool
  description = "Whether to grant the diagnostic service account read access."
  default     = false
}

resource "google_project_iam_member" "agent_viewer" {
  count   = var.agent_access_enabled ? 1 : 0
  project = var.project
  role    = "roles/logging.viewer"
  member  = "serviceAccount:${var.agent_service_account_email}"

  lifecycle {
    precondition {
      condition     = var.agent_service_account_email != ""
      error_message = "agent_service_account_email is required when access is enabled."
    }
  }
}
```

### Change safety

Trace both sides of the contract before changing semantics:

- For a service or job, inspect its resource, Dockerfile, workflow entries,
  secrets, IAM bindings, and runtime variables together.
- For IAM, prefer additive, narrowly scoped member resources. Use authoritative
  bindings or policies only when replacing the full member set is the verified
  intent.
- For databases, caches, buckets, DNS, certificates, and CDN resources, treat
  deletion, replacement, location, tier, and retention changes as high risk.
  State the plan impact and recovery path.
- Use `ignore_changes` only for fields intentionally owned outside Terraform.
- For imports, state moves, and `moved` blocks, include the reconciliation
  rationale and plans for every affected environment.

### Data source minimization

- Reference attributes of resources managed in the same graph directly.
- Use data sources only for genuinely external or cross-project resources.
- Avoid looking up a resource that the configuration already declares; it adds
  plan noise and can defer values until apply.

### Service pattern

```hcl
resource "google_cloud_run_v2_service" "api" {
  name                = "app-api"
  location            = var.region
  ingress             = var.api_ingress
  deletion_protection = var.deletion_protection

  template {
    service_account = google_service_account.api.email

    scaling {
      min_instance_count = var.api_min_instances
      max_instance_count = var.api_max_instances
    }

    volumes {
      name = "cloudsql"
      cloud_sql_instance {
        instances = [google_sql_database_instance.primary.connection_name]
      }
    }

    containers {
      image = "us-docker.pkg.dev/cloudrun/container/hello" # Replaced by CI/CD

      startup_probe {
        http_get {
          path = "/health-check"
        }
      }

      env {
        name = "DATABASE_URL"
        value_source {
          secret_key_ref {
            secret  = google_secret_manager_secret.database_url.secret_id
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

  lifecycle {
    ignore_changes = [template[0].containers[0].image] # Image owned by CI/CD
  }

  depends_on = [google_secret_manager_secret_iam_member.database_url_api]
}
```

- **Placeholder image**: lets Terraform create the service before CI has built it.
- **Image-only ignore**: prevents Terraform from reverting a deployment without
  hiding other drift.
- **Public ingress** is an explicit decision reviewed with authentication and
  IAM, never an inherited default.
- **Capacity**: maximum instances multiplied by each instance's connection pool
  must fit the database connection limit, including jobs and migrations.

Jobs follow the same image, secret, identity, and network rules with
`google_cloud_run_v2_job`. Set the timeout, retries, and parallelism explicitly,
and confirm a retried job is idempotent.

### Secret management

Use three parts per secret: the container, narrowly scoped access, and a
version populated through an approved channel.

```hcl
resource "google_secret_manager_secret" "database_url" {
  secret_id = "DATABASE_URL"

  replication {
    auto {}
  }
}

resource "google_secret_manager_secret_iam_member" "database_url_api" {
  secret_id = google_secret_manager_secret.database_url.id
  role      = "roles/secretmanager.secretAccessor"
  member    = "serviceAccount:${google_service_account.api.email}"
}
```

- Grant a dedicated runtime identity rather than a shared default account.
- If a placeholder version is needed for first apply, use an obvious non-secret
  value and replace it outside Terraform before serving traffic.
- Never paste real values into source, variables files, plans, docs, PR
  comments, logs, or chat.
- Make ordering explicit when a service reads a newly created secret version.
- Use a separate secret when a migration or batch job needs different access.

---

## Data stores

Discover the engine version, tier, connection limit, replicas, backup policy,
point-in-time recovery, maintenance window, and deletion protection from the
active root. Compare environments before relying on a staging result:

| Question | Why it matters |
| --- | --- |
| Do tier, memory, and instance limits match? | Load and lock behavior may not transfer |
| Are backups and point-in-time recovery enabled in both? | Recovery rehearsal may be impossible in staging |
| Are cache TTLs different? | A short staging TTL can hide production staleness |
| Is there a read replica? | Read-after-write behavior and lag differ |
| Is TLS or a connector enforced? | Connection strings are not interchangeable |

Use deletion protection on production databases and `prevent_destroy` where
accidental replacement would lose data. Neither replaces a tested restore.

Local database credentials, admin consoles, and ports are development-only.
Bind them to loopback where practical and never reuse them elsewhere.

---

## Networking, volumes, and routing

```yaml
networks:
    backend:
        driver: bridge
    shared_dependencies:
        external: true # Owned by another stack; must already exist
```

- Use named volumes for heavy or volatile directories such as dependency
  caches, `node_modules`, and framework build output.
- Use bind mounts for source and configuration that should hot-reload.
- Check published ports for conflicts before starting a second worktree's stack.

A typical local proxy routes the UI and API by port or path:

```caddyfile
https://app.local.example.com:4443 {
  tls /etc/ssl/private/local.crt /etc/ssl/private/local.key
  reverse_proxy web:3000
}

https://app.local.example.com:4444 {
  tls /etc/ssl/private/local.crt /etc/ssl/private/local.key

  handle_path /api/* {
    reverse_proxy api:8080
  }
}
```

When changing routing:

1. Trace the full path through the proxy, including prefix stripping. A stripped
   `/api` prefix means the upstream never sees it.
2. Reload or restart only the proxy.
3. Verify each affected route and one unaffected route.
4. Remember that cookies are scoped by host, not port, so services on different
   ports of one hostname share them.

---

## TLS

**Local development.** Prefer a locally trusted development CA. Disabling
verification, for example with `NODE_TLS_REJECT_UNAUTHORIZED=0` or `curl -k`,
hides real certificate failures; limit it to a named local diagnostic. To create
a short-lived certificate:

```bash
openssl req -x509 -nodes -days 30 -newkey rsa:2048 \
  -keyout <ignored-dir>/local.key -out <ignored-dir>/local.crt \
  -subj "/CN=app.local.example.com" \
  -addext "subjectAltName=DNS:app.local.example.com"
```

**Managed environments.** Use managed certificates with DNS authorization where
available, a modern TLS policy, and an explicit minimum version. For a
certificate change, verify issuance before moving traffic.

---

## Environment variables

| Kind | Where it belongs | Check |
| --- | --- | --- |
| Public build-time value | Build argument or public env file | Rebuild per environment; visible to every user |
| Non-secret runtime value | Service definition or environment root | Same name in code, template, and deploy config |
| Secret | Secret manager reference | Runtime identity has access; never logged |
| Local value | Ignored local file copied from a template | Template lists the name, not a real value |

When adding a variable, update the reader, startup validation, template, local
stack, each deployed environment, and tests together.

---

## Delivery pipeline

```text
release or ref -> build -> deploy staging -> verify -> promote or rebuild -> deploy production
```

- **Promote the same artifact** when configuration is injected at runtime.
- **Rebuild** when environment-specific public values are baked into the image.
- New services and jobs need both infrastructure resources and entries in every
  relevant deploy workflow.
- Document staging-only resources in both the Terraform inputs and workflows.
- Authenticate CI with workload identity. Restrict the provider to the expected
  repository and, for privileged roles, the expected ref or environment; an
  organization-wide condition admits every repository in that organization.
- Give cross-environment image promotion read access to the source registry only.
- Configure registry cleanup so rollback artifacts remain available.

```hcl
attribute_condition = "assertion.repository == '${var.github_repository}' && assertion.ref == 'refs/heads/main'"
```

---

## Observability

- Keep dashboards and alerts in one owner. If they are edited in the console,
  record that and ignore only the corresponding field.
- Take monitoring DSNs, project identifiers, and sampling rates from
  configuration rather than embedding them in reusable modules.
- Alert on user-visible symptoms: error rate, latency, saturation, queue age, and
  failed jobs.

---

## Container builds

```dockerfile
FROM golang:<version-from-go-mod>-alpine AS build
WORKDIR /src
COPY go.mod go.sum ./
RUN go mod download
COPY . .
RUN CGO_ENABLED=0 GOOS=linux go build -trimpath -ldflags="-s -w" -o /out/api ./<api-package>

FROM gcr.io/distroless/static-debian12:nonroot
COPY --from=build /out/api /api
EXPOSE 8080
ENTRYPOINT ["/api"]
```

- Copy dependency manifests before source to preserve layer caching.
- Use a separate minimal runtime stage and a non-root user.
- For Next.js standalone output, copy `.next/standalone`, `.next/static`, and
  `public` when present.
- Never pass a secret through `ARG` or `ENV`; use a build secret mount.
- Keep development images free of baked-in source when volumes supply it.

---

## Required conventions

### Do

1. Use the repository's documented Compose file and restart single services.
2. Pin providers in environment roots and commit the lock file.
3. Keep roots thin, with composition and variable wiring only.
4. Follow the secret, access, and version pattern with least privilege.
5. Limit `ignore_changes` to externally owned fields.
6. Preserve the configured private connectivity for databases and services.
7. Protect stateful production resources from accidental deletion.
8. Apply the repository's required labels to new resources.
9. Add plan-impact notes for replacement, resize, ingress, IAM, or scaling changes.
10. Gate optional infrastructure with explicit environment toggles.

### Don't

- Don't store secrets in `.tf`, `.tfvars`, or variable defaults.
- Don't hardcode project identifiers in reusable modules.
- Don't use `null_resource`, `local-exec`, or `remote-exec` for core provisioning.
- Don't hand-edit `.terraform.lock.hcl`; use `terraform init -upgrade` deliberately.
- Don't bypass the reusable deployment workflow without a stated reason.
- Don't import or move state as routine work.
- Don't run production containers as root.
- Don't suppress a policy or security finding without scope and justification.

---

## Worked examples

### Add a service

1. Create its resource in a functional module file using the service pattern.
2. Add a dedicated identity, scoped secrets, scaling variables, and probes.
3. Wire inputs in every intended environment root.
4. Add build and deploy entries; decide whether production promotes or rebuilds.
5. Add a non-root production Dockerfile.
6. Plan each affected environment and review replacement, IAM, ingress,
   connection capacity, and cost.

### Add a secret to an existing service

1. Add the secret container and runtime access.
2. Add the service's secret reference and any ordering dependency.
3. Populate the version through the approved channel in each environment.
4. Confirm the version exists before deploying code that requires it.

### Add a local Compose service

1. Add the service with the correct networks, health check, and volumes.
2. Update `depends_on` only for real startup dependencies.
3. Run `docker compose -f <compose-file> config -q`.
4. Start only that service with `up -d --build <service>`.

---

## Verification checklist

- [ ] Formatting passes, and `validate` passes for every affected root.
- [ ] The plan was reviewed for `-/+`, `-`, IAM, ingress, and unrelated changes.
- [ ] The repository's IaC scan passes, such as `tfsec`, `checkov`, or
      `trivy config`.
- [ ] `terraform test` ran if `.tftest.hcl` files exist.
- [ ] Compose configuration parses.
- [ ] No credentials, state, saved plans, or private keys are in the diff.
- [ ] Deploy workflows and infrastructure list the same deployable resources.
- [ ] Stateful changes describe backup, replacement, and recovery impact.
- [ ] Checks that were not run are reported as gaps.

## External references

- [Terraform style guide](https://developer.hashicorp.com/terraform/language/style)
- [Terraform tests](https://developer.hashicorp.com/terraform/language/tests)
- [Managing sensitive data](https://developer.hashicorp.com/terraform/language/manage-sensitive-data)
