# Azure Functions Python — Illustrated End-to-End POC Implementation Guide

**Completed:** 18 December 2026 (IST) · **Level:** Beginner · **Environment:** Windows + WSL2 Ubuntu, VS Code, uv, Python 3.12

This guide documents the actual POC completed in Azure Portal and WSL2. It separates verified results from optional troubleshooting and expected output. No infrastructure-as-code deployment is required. The Azure resources were provisioned manually; only the Python application was published by CLI.

**Viewing and recording:** Extract the ZIP first, keeping the Markdown and screenshots folder together. The inline focus images preserve the original pixels, and each links to a wider privacy-redacted capture. Open the HTML companion in your browser for a single-column, responsive view. On phones use landscape and tap images to zoom; on a laptop use the full-size capture for context. The original zoomed-out Review and create screens may still require zooming; the adjacent tables give their exact settings. Account headers and sensitive identifier fields are removed or masked. POC resource names and labels remain.

## 1. Objective and architecture

Build a serverless HTTP API that accepts GET query parameters or POST JSON, returns a personalized greeting, uses function-level access keys, authenticates to its supporting Azure resources using managed identity, and emits telemetry to Application Insights.

```mermaid
flowchart LR
    A[WSL2 / VS Code / uv] -->|Core Tools publish| B[Azure Function App\nFlex Consumption Linux Python 3.12]
    C[API client / curl] -->|HTTPS + function key| B
    B -->|HTTP response| C
    B -->|Managed identity| D[Azure Storage\nHost state and deployment package]
    B -->|Telemetry via managed identity| E[Application Insights]
    E --> F[Log Analytics workspace / KQL]
```

The function key is a shared secret for API callers; the managed identity is a separate mechanism used by the Function App to access Azure resources. A key-protected public endpoint is suitable for this learning POC, not a complete production identity/access solution.

### 1.1 Resources and configuration

| Item | Actual POC value |
|---|---|
| Subscription | irshad-ai-research |
| Resource group | rg-poc-azure-functions-python |
| Azure region | East US (`eastus`) |
| Storage account | stpocfuncpython001 |
| Function App | func-poc-python-001 |
| Hosting plan | Flex Consumption / Linux / 512 MB |
| Runtime | Python 3.12 / Functions v4 |
| App Service plan | ASP-rgpocazurefunctionspython-960a (generated) |
| Application Insights | func-poc-python-001 |
| User-assigned managed identity | func-poc-python-001-uami |
| Deployment blob container | app-package-func-poc-python-001-4182709 (generated) |
| Function | HttpExample |
| Additional action group | Application Insights Smart Detection |
| Logs workspace | `DefaultWorkspace-<subscription-id>-EUS`, in DefaultResourceGroup-EUS |

Storage and app names must be globally available when recreating the POC; replace names consistently if unavailable. Generated names can differ. Subscription and identity identifiers are omitted for privacy.

Tags applied throughout the POC: `Environment=Learning`, `Project=Azure-Functions-Python`, `Purpose=POC`, `Owner=Irshad` (replace owner with your own name).

## 2. Prerequisites

- An enabled Azure subscription, and permission to create Azure resources and assign the required RBAC roles.
- Ubuntu WSL2 on Windows, native Linux filesystem under `~/projects/`.
- VS Code connected to WSL; Firefox for interactive Azure sign-in.
- uv and Python 3.12, Azure CLI, Azure Functions Core Tools v4, curl.
- Azure Portal: <https://portal.azure.com>.

## 3. Create the Azure resource group manually

1. Sign in to Azure Portal in Firefox.
2. Search for **Resource groups** in the top search box and select it.
3. Click **Create**.
4. Choose subscription `irshad-ai-research`.
5. Enter `rg-poc-azure-functions-python` as the resource group name and choose **East US**.
6. Add the four tags above if desired. Click **Review + create**, then **Create** after validation.
7. Open the resource group and verify its name and region.

**Screenshot 01 — Open the newly created resource group**

[![Open the newly created resource group](screenshots/01-164714-focus.png)](screenshots/01-164714-full.png)

[Open full portal capture](screenshots/01-164714-full.png)


## 4. Create Storage account manually

From the resource group, click **Create**, search **Storage account**, select the Microsoft offering, and click **Create**. Alternatively open Storage accounts directly using the search box.

**Screenshot 02 — Find Storage accounts in Azure search**

[![Find Storage accounts in Azure search](screenshots/02-164943-full.png)](screenshots/02-164943-full.png)


### 4.1 Basics

Select the subscription and existing POC resource group. Use the globally unique name `stpocfuncpython001`, region East US, primary service Azure Blob Storage or Azure Data Lake Storage, Standard performance, and locally redundant storage (LRS).

**Screenshot 03 — Storage account: Basics**

[![Storage account: Basics](screenshots/03-165211-focus.png)](screenshots/03-165211-full.png)

[Open full portal capture](screenshots/03-165211-full.png)


### 4.2 Advanced through Review

Click **Next** for each tab. Use the actual learning POC values below (not a production hardening template).

| Tab | Select/verify |
|---|---|
| Advanced | Hierarchical namespace, SFTP, NFS v3, cross-tenant replication disabled; Hot tier; SMB encryption in transit enabled |
| Networking | Public network access enabled from all networks; Microsoft network routing; no private endpoint |
| Data protection | Blob, container and file share soft delete enabled with 7 days; versioning, change feed, point-in-time restore and version-level immutability disabled |
| Security | Require secure transfer enabled; anonymous blob access disabled; storage account key access enabled; default Entra authorization in portal disabled; minimum TLS 1.2; permitted copy scope from any storage account; Defender for Storage unchecked |
| Encryption | Microsoft-managed keys; CMK support for blobs and files only; infrastructure encryption unchecked |
| Tags | Enter the four tags; select all applicable resources |

Click **Review and create**, inspect the configuration and click **Create**. Wait for deployment; click **Go to resource** and verify the Storage account Overview. Public network access does not mean anonymous data access; production deployments may need stricter networking, authentication and retention controls.

**Screenshot 04 — Storage: Advanced**

[![Storage: Advanced](screenshots/04-165934-focus.png)](screenshots/04-165934-full.png)

[Open full portal capture](screenshots/04-165934-full.png)


**Screenshot 05 — Storage: Networking**

[![Storage: Networking](screenshots/05-170449-focus.png)](screenshots/05-170449-full.png)

[Open full portal capture](screenshots/05-170449-full.png)


**Screenshot 06 — Storage: Data protection**

[![Storage: Data protection](screenshots/06-170932-focus.png)](screenshots/06-170932-full.png)

[Open full portal capture](screenshots/06-170932-full.png)


**Screenshot 07 — Storage: Security**

[![Storage: Security](screenshots/07-171503-focus.png)](screenshots/07-171503-full.png)

[Open full portal capture](screenshots/07-171503-full.png)


**Screenshot 08 — Storage: Encryption**

[![Storage: Encryption](screenshots/08-171941-focus.png)](screenshots/08-171941-full.png)

[Open full portal capture](screenshots/08-171941-full.png)


**Screenshot 09 — Storage: Tags**

[![Storage: Tags](screenshots/09-172258-focus.png)](screenshots/09-172258-full.png)

[Open full portal capture](screenshots/09-172258-full.png)


**Screenshot 10 — Storage: Review and create**

[![Storage: Review and create](screenshots/10-173121-focus.png)](screenshots/10-173121-full.png)

[Open full portal capture](screenshots/10-173121-full.png)

**Storage review — focused detail 1**

![Storage review detail 1](screenshots/10-173121-detail-1.png)

**Storage review — focused detail 2**

![Storage review detail 2](screenshots/10-173121-detail-2.png)

**Storage review — focused detail 3**

![Storage review detail 3](screenshots/10-173121-detail-3.png)


**Screenshot 11 — Storage: Deployment in progress**

[![Storage: Deployment in progress](screenshots/11-173405-focus.png)](screenshots/11-173405-full.png)

[Open full portal capture](screenshots/11-173405-full.png)


**Screenshot 12 — Storage account: Overview**

[![Storage account: Overview](screenshots/12-173531-focus.png)](screenshots/12-173531-full.png)

[Open full portal capture](screenshots/12-173531-full.png)


## 5. Create the Function App manually

Search **Function App**, select the service, click **Create**, select **Flex Consumption**, then click **Select**.

**Screenshot 13 — Choose Flex Consumption hosting**

[![Choose Flex Consumption hosting](screenshots/13-173844-focus.png)](screenshots/13-173844-full.png)

[Open full portal capture](screenshots/13-173844-full.png)


### 5.1 Basics

- Subscription: `irshad-ai-research`
- Resource group: `rg-poc-azure-functions-python`
- Function App name: `func-poc-python-001`
- Region: East US
- Runtime stack: Python; version 3.12
- Instance size: 512 MB
- Zone redundancy: Disabled

Click **Next: Storage**.

**Screenshot 14 — Function App: Basics**

[![Function App: Basics](screenshots/14-174101-focus.png)](screenshots/14-174101-full.png)

[Open full portal capture](screenshots/14-174101-full.png)


### 5.2 Storage

Choose existing `stpocfuncpython001` instead of the proposed new storage account. Leave blob diagnostics on **Configure later**. Click **Next: Networking**.

**Screenshot 15 — Function App: Storage**

[![Function App: Storage](screenshots/15-174403-focus.png)](screenshots/15-174403-full.png)

[Open full portal capture](screenshots/15-174403-full.png)


### 5.3 Networking

Public access On; VNet integration Off. Click **Next: Monitoring**.

**Screenshot 16 — Function App: Networking**

[![Function App: Networking](screenshots/16-174747-focus.png)](screenshots/16-174747-full.png)

[Open full portal capture](screenshots/16-174747-full.png)


### 5.4 Monitoring

Enable Application Insights Yes; keep suggested new `func-poc-python-001` in East US. Click **Next: Durable Functions**.

**Screenshot 17 — Function App: Monitoring**

[![Function App: Monitoring](screenshots/17-174950-focus.png)](screenshots/17-174950-full.png)

[Open full portal capture](screenshots/17-174950-full.png)


### 5.5 Durable Functions and Deployment

Leave **Create a Durable Task Scheduler resource** unchecked. Click Next. Continuous deployment remains disabled, GitHub fields unchanged, basic authentication disabled. Click **Next: Authentication**.

**Screenshot 18 — Function App: Durable Functions**

[![Function App: Durable Functions](screenshots/18-175243-focus.png)](screenshots/18-175243-full.png)

[Open full portal capture](screenshots/18-175243-full.png)


**Screenshot 19 — Function App: Deployment**

[![Function App: Deployment](screenshots/19-175609-focus.png)](screenshots/19-175609-full.png)

[Open full portal capture](screenshots/19-175609-full.png)


### 5.6 Authentication and role assignments

Change all three resource authentication dropdowns from Secrets to **Managed identity**. Select the suggested new user-assigned identity `func-poc-python-001-uami`.

| Resource | Minimum role shown by portal |
|---|---|
| Host storage (AzureWebJobsStorage) | Storage Blob Data Owner |
| Deployment storage | Storage Blob Data Contributor |
| Application Insights | Monitoring Metrics Publisher |

Azure Portal indicated that suggested roles would be automatically assigned for the new identity. Deployment details later showed successful role assignment templates. Other trigger types may require additional permissions; do not grant unnecessary roles.

**Screenshot 20 — Authentication initially using Secrets (change these)**

[![Authentication initially using Secrets (change these)](screenshots/20-175933-focus.png)](screenshots/20-175933-full.png)

[Open full portal capture](screenshots/20-175933-full.png)


**Screenshot 21 — Authentication with managed identity and minimum roles**

[![Authentication with managed identity and minimum roles](screenshots/21-180346-focus.png)](screenshots/21-180346-full.png)

[Open full portal capture](screenshots/21-180346-full.png)


### 5.7 Tags, review and deployment

Click Next: Tags. Enter all four tags and retain all three selected resources. Click Next: Review + create, inspect configuration, and click Create. The basic-authentication warning is expected; leave basic auth disabled. Wait for the successful deployment screen, expand **Deployment details**, click **Go to resource**.

**Screenshot 22 — Function App: begin entering tags**

[![Function App: begin entering tags](screenshots/22-180813-focus.png)](screenshots/22-180813-full.png)

[Open full portal capture](screenshots/22-180813-full.png)


**Screenshot 23 — Function App: completed tags**

[![Function App: completed tags](screenshots/23-181156-focus.png)](screenshots/23-181156-full.png)

[Open full portal capture](screenshots/23-181156-full.png)


**Screenshot 24 — Function App: Review and create**

[![Function App: Review and create](screenshots/24-181258-focus.png)](screenshots/24-181258-full.png)

[Open full portal capture](screenshots/24-181258-full.png)

**Function App review — focused detail 1**

![Function App review detail 1](screenshots/24-181258-detail-1.png)

**Function App review — focused detail 2**

![Function App review detail 2](screenshots/24-181258-detail-2.png)

**Function App review — focused detail 3**

![Function App review detail 3](screenshots/24-181258-detail-3.png)


**Screenshot 25 — Function App: deployment successful**

[![Function App: deployment successful](screenshots/25-181759-focus.png)](screenshots/25-181759-full.png)

[Open full portal capture](screenshots/25-181759-full.png)


**Screenshot 26 — Expand completed deployment details**

[![Expand completed deployment details](screenshots/26-181958-focus.png)](screenshots/26-181958-full.png)

[Open full portal capture](screenshots/26-181958-full.png)


### 5.8 Verify resources

In Function App Overview verify Running, Linux, East US, Flex Consumption, 512 MB. Click the resource group link in Essentials and open Resources. Initially five resources were visible; later an automatically created Smart Detection action group increased the list to six. Select Application Insights (purple icon with same name as app), Overview. Local authentication was disabled, Logs workspace linked. Click the workspace link to inspect Overview; status Active, East US, pay-as-you-go, different resource group. The default workspace is not proven exclusive to this POC.

**Screenshot 27 — Function App Overview: runtime and hosting**

[![Function App Overview: runtime and hosting](screenshots/27-182245-focus.png)](screenshots/27-182245-full.png)

[Open full portal capture](screenshots/27-182245-full.png)


**Screenshot 28 — Resource group: initial five resources**

[![Resource group: initial five resources](screenshots/28-182633-focus.png)](screenshots/28-182633-full.png)

[Open full portal capture](screenshots/28-182633-full.png)


**Screenshot 29 — Application Insights: overview and metrics**

[![Application Insights: overview and metrics](screenshots/29-182907-focus.png)](screenshots/29-182907-full.png)

[Open full portal capture](screenshots/29-182907-full.png)

**Application Insights details — focused detail 1**

![Application Insights details detail 1](screenshots/29-182907-detail-1.png)

**Application Insights details — focused detail 2**

![Application Insights details detail 2](screenshots/29-182907-detail-2.png)


**Screenshot 30 — Log Analytics workspace: active and linked**

[![Log Analytics workspace: active and linked](screenshots/30-183210-focus.png)](screenshots/30-183210-full.png)

[Open full portal capture](screenshots/30-183210-full.png)

**Workspace essentials — focused detail 1**

![Workspace essentials detail 1](screenshots/30-183210-detail-1.png)

**Workspace essentials — focused detail 2**

![Workspace essentials detail 2](screenshots/30-183210-detail-2.png)


## 6. WSL2 setup

Open VS Code connected to WSL Ubuntu, then Terminal → New Terminal. Work in the native Linux filesystem, not `/mnt/c` for project files.

```bash
uv --version
uv python install 3.12
uv python find --managed-python 3.12
az version
func --version
```

Versions observed: uv 0.13.13; Python 3.12.16; Azure CLI 2.94.1; Core Tools 4.17.0. Your installed versions may differ. Warnings about Windows pyenv shims on the WSL PATH did not prevent finding the native uv-managed Python.

### 6.1 Install Azure CLI if missing

```bash
curl -fsSL https://aka.ms/InstallAzureCLIDeb -o /tmp/InstallAzureCLIDeb
# Review the downloaded official installation script first.
sudo bash /tmp/InstallAzureCLIDeb
az version
```

### 6.2 Install Azure Functions Core Tools v4 if missing

Use the Microsoft package repository matching the Ubuntu version. Check `cat /etc/os-release` first; the following is for a supported Ubuntu release with the Microsoft repository available.

```bash
. /etc/os-release
curl -fsSL https://packages.microsoft.com/keys/microsoft.asc | gpg --dearmor | sudo tee /usr/share/keyrings/microsoft-functions.gpg >/dev/null
echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/microsoft-functions.gpg] https://packages.microsoft.com/repos/microsoft-ubuntu-${VERSION_CODENAME}-prod ${VERSION_CODENAME} main" | sudo tee /etc/apt/sources.list.d/azure-functions.list
sudo apt update
sudo apt install azure-functions-core-tools-4
func --version
```

The installation method and supported distribution can be checked at the official links at the end. Native executables verified: `/usr/bin/az`, `/usr/bin/func`. uv is used for Python environments and dependencies, not system packages.

## 7. Azure CLI authentication in WSL2

Run `az account show --output table`. If not logged in, start interactive login using the tenant shown in the Azure Portal (Microsoft Entra ID → Overview → Tenant ID).

During this POC `az login --use-device-code` failed with AADSTS530035 (blocked by security defaults), although the browser showed a sign-in success page. Do not disable security defaults. Regular browser login initially failed with `gio: Operation not supported`, and Windows default browser opened Chrome instead of the Firefox session.

Working Firefox launcher solution (assumes Firefox installed at the standard Windows location; adjust if needed):

```bash
mkdir -p ~/.local/bin
cat > ~/.local/bin/firefox-wsl <<'SCRIPT'
#!/bin/bash
exec "/mnt/c/Program Files/Mozilla Firefox/firefox.exe" "$@"
SCRIPT
chmod +x ~/.local/bin/firefox-wsl
export BROWSER="$HOME/.local/bin/firefox-wsl"
read -rp 'Azure tenant ID: ' TENANT_ID
az login --tenant "$TENANT_ID"
```

Complete interactive sign-in in Firefox and wait for the localhost success page. In WSL terminal select `irshad-ai-research` (Enter if already the default). Verify and select it:

```bash
az account set --subscription irshad-ai-research
az account show --query '{Name:name,State:state}' -o table
az resource list -g rg-poc-azure-functions-python --query '[].{Name:name,Type:type,Location:location}' -o table
az resource show -g rg-poc-azure-functions-python --resource-type Microsoft.Web/sites -n func-poc-python-001 --query '{Name:name,State:properties.state,Hostname:properties.defaultHostName}' -o table
```

The original `az functionapp show` query displayed only the name in the POC; the generic ARM resource query above uses property paths explicitly. Do not assume blank columns mean the resource is stopped.

## 8. Build Python HTTP function locally using uv

```bash
cd ~/projects/ird-projects/de-ds-ai-automation/azure
mkdir -p poc_azure_functions_python
cd poc_azure_functions_python
# Use a fresh empty directory for initialization.
func init . --worker-runtime python --model V2
uv init --python 3.12 --bare
uv add azure-functions
uv sync
uv run python --version
uv run func new --name HttpExample --template 'HTTP trigger' --authlevel function
uv export --format requirements-txt --no-dev --no-hashes --no-emit-project --output-file requirements.txt
ls -la
cat function_app.py
```

If a project already has `pyproject.toml`, do not initialize it twice. Files verified include `.venv`, `function_app.py`, `host.json`, `local.settings.json`, `pyproject.toml`, `requirements.txt`, `uv.lock`. The generated Python v2 function behaves as follows (equivalent example):

```python
import logging
import azure.functions as func

app = func.FunctionApp()

@app.route(route="HttpExample", auth_level=func.AuthLevel.FUNCTION)
def HttpExample(req: func.HttpRequest) -> func.HttpResponse:
    logging.info('Python HTTP trigger function processed a request.')
    name = req.params.get('name')
    if not name:
        try:
            body = req.get_json()
        except ValueError:
            pass
        else:
            if isinstance(body, dict):
                name = body.get('name')
    if name:
        return func.HttpResponse(f"Hello, {name}. This HTTP triggered function executed successfully.")
    return func.HttpResponse(
        'This HTTP triggered function executed successfully. Pass a name in the query string or in the request body for a personalized response.',
        status_code=200,
    )
```

The equivalent snippet adds a dictionary type check for non-object JSON; the screenshots used the original generated template. No change to the tested deployed function is implied.

## 9. Local testing

Terminal 1, in project directory:

```bash
uv run func start
```

Expected URL: `http://localhost:7071/api/HttpExample`. If the port is occupied use `uv run func start --port 7072` and adjust all test URLs. Keep Terminal 1 running and open Terminal 2 with the terminal panel **+** button.

```bash
curl -i 'http://localhost:7071/api/HttpExample?name=Irshad'
curl -i -X POST 'http://localhost:7071/api/HttpExample' -H 'Content-Type: application/json' -d '{"name":"Irshad"}'
curl -i 'http://localhost:7071/api/HttpExample'
```

Observed results: all three HTTP 200. First two returned `Hello, Irshad. This HTTP triggered function executed successfully.` The third returned the default message with instructions to supply a name. Local key authorization is normally not enforced without explicitly enabling it.

**Observed warning:** `Unable to access AzureWebJobsStorage` / process unhealthy, although all HTTP tests succeeded. Likely local storage configuration or unavailable Azurite; the exact cause was not confirmed. If a storage-dependent trigger is added, configure and start Azurite or an appropriate dedicated storage connection. When using Azurite, local `AzureWebJobsStorage=UseDevelopmentStorage=true` must correspond to an active emulator. Never publish emulator settings to Azure; preserve cloud managed identity configuration. The warning did not block this HTTP-only POC.

**Screenshot 31 — Local Functions runtime welcome page (localhost, not Portal)**

[![Local Functions runtime welcome page (localhost, not Portal)](screenshots/31-191957-full.png)](screenshots/31-191957-full.png)


## 10. Deploy Python application to the existing Azure Function App

Stop the local server with Ctrl+C. In the project directory, add exclusions (keep existing `.funcignore` entries):

```bash
cat >> .funcignore <<'IGNORE'
.venv/
.vscode/
.git/
.gitignore
__pycache__/
.pytest_cache/
local.settings.json
.env
.env.*
IGNORE
uv sync
uv export --format requirements-txt --no-dev --no-hashes --no-emit-project --output-file requirements.txt
az account show --query '{Name:name,State:state}' -o table
uv run func azure functionapp publish func-poc-python-001
```

Remote build packages the app and installs requirements for Azure. Do not use a local-settings publishing option or enable basic authentication just to publish. Do not commit keys, connection strings, `.env` or local.settings.json.

**Observed deployment issue:** Kudu post-build validation, ZIP creation and upload succeeded. Pipeline detected `HttpExample`, but the final health check of `/admin/host/status` returned repeated 403 Forbidden. Exact cause not verified. The following independent checks confirmed deployment and runtime success, so no redeployment or security weakening was needed.

```bash
az functionapp function list -g rg-poc-azure-functions-python -n func-poc-python-001 --query '[].{Name:name}' -o table
```

Actual output: `func-poc-python-001/HttpExample`. Portal → Resource groups → POC group → Function App (not Insights) → Overview → Functions → refresh → HttpExample. The Code + Test tab displayed the source code and connected logs.

**Screenshot 32 — Deployed HttpExample: Code + Test**

[![Deployed HttpExample: Code + Test](screenshots/32-192853-focus.png)](screenshots/32-192853-full.png)

[Open full portal capture](screenshots/32-192853-full.png)


## 11. Test Azure-hosted function via Portal

Open HttpExample → Code + Test → Test/Run.

GET: HTTP method GET, select **default (Function key)** if available, query name `name` and value `Irshad`, no body. Click Run. Actual response 200, personalized greeting.

POST: Select Input, POST, default Function key, clear query parameters, header `Content-Type: application/json`, enter body:

```json
{"name":"Azure Cloud"}
```

Click Run. Actual response HTTP 200: `Hello, Azure Cloud. This HTTP triggered function executed successfully.` Prefer the scoped function key rather than master key; the actual initial Test/Run panel showed the master key option before switching to the default function key. Never share keys.

Click Close → Invocations → Refresh. Click a timestamp to view invocation details. Early snapshot: 1 success, 0 errors, 88 ms request duration, logged function execution duration 16 ms. Additional telemetry appeared later.

**Screenshot 33 — Test/Run input: initial panel (use default function key for subsequent tests)**

[![Test/Run input: initial panel (use default function key for subsequent tests)](screenshots/33-193221-full.png)](screenshots/33-193221-full.png)


**Screenshot 34 — Test/Run output: HTTP 200, Hello Irshad**

[![Test/Run output: HTTP 200, Hello Irshad](screenshots/34-193400-focus.png)](screenshots/34-193400-full.png)

[Open full portal capture](screenshots/34-193400-full.png)


**Screenshot 35 — Prepare POST headers and default function key**

[![Prepare POST headers and default function key](screenshots/35-193545-full.png)](screenshots/35-193545-full.png)


**Screenshot 36 — POST: JSON body and Content-Type header**

[![POST: JSON body and Content-Type header](screenshots/36-193651-full.png)](screenshots/36-193651-full.png)


**Screenshot 37 — POST output: HTTP 200, Hello Azure Cloud**

[![POST output: HTTP 200, Hello Azure Cloud](screenshots/37-193709-focus.png)](screenshots/37-193709-full.png)

[Open full portal capture](screenshots/37-193709-full.png)


**Screenshot 38 — Invocations: one recorded success, zero errors**

[![Invocations: one recorded success, zero errors](screenshots/38-193807-focus.png)](screenshots/38-193807-full.png)

[Open full portal capture](screenshots/38-193807-full.png)


**Screenshot 39 — Invocation details: successful execution logs**

[![Invocation details: successful execution logs](screenshots/39-193854-focus.png)](screenshots/39-193854-full.png)

[Open full portal capture](screenshots/39-193854-full.png)


## 12. External REST API testing via WSL2

Use the same terminal throughout because shell variables are local to that session.

```bash
HOST=$(az resource show -g rg-poc-azure-functions-python --resource-type Microsoft.Web/sites -n func-poc-python-001 --query 'properties.defaultHostName' -o tsv)
FUNCTION_URL="https://${HOST}/api/HttpExample"
echo "$FUNCTION_URL"
FUNCTION_KEY=$(az functionapp function keys list -g rg-poc-azure-functions-python -n func-poc-python-001 --function-name HttpExample --query 'default' -o tsv)
if [ -n "$FUNCTION_KEY" ]; then
    echo 'Function access key retrieved successfully.'
else
    echo 'ERROR: Key is empty; verify function and permissions before testing.'
fi
```

The command intentionally does not print the key. Never include the secret in terminal screenshots, logs, documentation or recordings. Continue only if the key is nonempty.

```bash
curl -i -H "x-functions-key: $FUNCTION_KEY" "${FUNCTION_URL}?name=Irshad"
curl -i -X POST -H "x-functions-key: $FUNCTION_KEY" -H 'Content-Type: application/json' -d '{"name":"Azure REST API"}' "$FUNCTION_URL"
curl -i "${FUNCTION_URL}?name=Irshad"
unset FUNCTION_KEY
```

Actual results: authenticated GET and POST returned 200; unauthenticated GET returned 401 Unauthorized as expected. No function key is included in this guide. The host URL is discovered dynamically instead of hardcoded; the original endpoint is no longer expected to work after cleanup.

## 13. Application Insights and KQL

Azure Portal → Resource group → `func-poc-python-001` of type Application Insights → Logs. Close the query selection overlay if it opens. Select KQL mode. Paste and run each query separately. Use the Application Insights resource scope; workspace-scoped queries can use differently named tables and columns.

### Query 1 — Recent requests

```kusto
requests
| where timestamp > ago(1h)
| project timestamp, name, resultCode, success, duration
| order by timestamp desc
```

Five records, all HttpExample, HTTP 200, success True. Actual durations in ms (chronological): 87.9962, 380.274, 8.4425, 101.7809, 189.003.

**Screenshot 40 — KQL query 1: recent HTTP requests**

[![KQL query 1: recent HTTP requests](screenshots/40-195052-focus.png)](screenshots/40-195052-full.png)

[Open full portal capture](screenshots/40-195052-full.png)


### Query 2 — Success/failure summary

```kusto
requests
| where timestamp > ago(1h)
| summarize TotalRequests=count(), SuccessfulRequests=countif(success == true), FailedRequests=countif(success == false)
```

Actual: 5 total, 5 successful, 0 failed. This counts recorded rows, not a comprehensive traffic census if sampling applies. The intentional 401 was not recorded as a function invocation in this dataset.

**Screenshot 41 — KQL query 2: five successes, zero recorded failures**

[![KQL query 2: five successes, zero recorded failures](screenshots/41-195127-focus.png)](screenshots/41-195127-full.png)

[Open full portal capture](screenshots/41-195127-full.png)


### Query 3 — Response duration

```kusto
requests
| where timestamp > ago(1h)
| summarize AverageDuration=avg(duration), MinimumDuration=min(duration), MaximumDuration=max(duration)
```

Actual: average 153.49932 ms; min 8.4425 ms; max 380.274 ms. This small sample is not a benchmark or service-level guarantee.

**Screenshot 42 — KQL query 3: response duration**

[![KQL query 3: response duration](screenshots/42-195153-focus.png)](screenshots/42-195153-full.png)

[Open full portal capture](screenshots/42-195153-full.png)


### Query 4 — Python logs

```kusto
traces
| where timestamp > ago(1h)
| where message contains "HTTP trigger"
| project timestamp, message, severityLevel
| order by timestamp desc
```

Five informational records (severityLevel 1) matching `Python HTTP trigger function processed a request.`

**Screenshot 43 — KQL query 4: Python informational traces**

[![KQL query 4: Python informational traces](screenshots/43-195225-focus.png)](screenshots/43-195225-full.png)

[Open full portal capture](screenshots/43-195225-full.png)


### Query 5 — Request volume chart

```kusto
requests
| where timestamp > ago(1h)
| summarize RequestCount=count() by bin(timestamp, 5m)
| render timechart
```

Actual buckets (IST, 18 Dec 2026): 01:00 = 1; 01:05 = 2; 01:10 = 1; 01:15 = 1. Portal displayed UTC. Save results/screenshots before deleting the POC resource group. Allow ingestion delay if no rows appear immediately and widen time range if needed.

**Screenshot 44 — KQL query 5: request-count timechart**

[![KQL query 5: request-count timechart](screenshots/44-195302-focus.png)](screenshots/44-195302-full.png)

[Open full portal capture](screenshots/44-195302-full.png)


## 14. Final test report

| Test | Observed result | Status |
|---|---|---|
| Local GET | 200 personalized greeting | Pass |
| Local POST | 200 JSON greeting | Pass |
| Local without name | 200 default message | Pass |
| Azure Portal GET | 200 | Pass |
| Azure Portal POST | 200 | Pass |
| External GET with function key | 200 | Pass |
| External POST with function key | 200 | Pass |
| External GET without key | 401 (expected) | Pass |
| KQL queries 1–5 | Executed, observed results above | Pass |

## 15. Cleanup (permanent; only after retaining required evidence)

Portal → Resource groups → `rg-poc-azure-functions-python` → Overview → Delete resource group. Verify six entries listed: Function App, hosting plan, storage account, Insights, managed identity, action group. Enter the precise POC group name and click Delete; confirm the action. Wait until the group disappears on refresh.

Observed final screenshot: the POC group was no longer listed; only DefaultResourceGroup-EUS and NetworkWatcherRG remained. The dedicated POC cleanup was verified via Portal. CLI deletion is an alternative, not another required step:

```bash
az resource list --subscription irshad-ai-research -g rg-poc-azure-functions-python -o table
# Review the list and confirm this dedicated group is safe to remove before executing:
az group delete --subscription irshad-ai-research --name rg-poc-azure-functions-python --yes
az group exists --subscription irshad-ai-research --name rg-poc-azure-functions-python
az resource list --subscription irshad-ai-research --query '[].{Name:name,Type:type,ResourceGroup:resourceGroup}' -o table
```

Expected group exists output: `false`. This exact CLI verification was not shown in the final screenshot. Retain DefaultResourceGroup-EUS until checking whether the workspace has other connected applications, agents, diagnostic sources, retention commitments or data needed by other users. Retain NetworkWatcherRG. Do not mass-delete groups, and do not assume subscription-wide zero costs: storage, telemetry, residual resources and previous usage may generate charges. Review Azure Cost Management → Cost analysis.

**Screenshot 45 — Delete resource group: review six dependent resources**

[![Delete resource group: review six dependent resources](screenshots/45-195538-focus.png)](screenshots/45-195538-full.png)

[Open full portal capture](screenshots/45-195538-full.png)


**Screenshot 46 — Cleanup verified: dedicated POC group no longer listed**

[![Cleanup verified: dedicated POC group no longer listed](screenshots/46-195738-focus.png)](screenshots/46-195738-full.png)

[Open full portal capture](screenshots/46-195738-full.png)


## 16. Troubleshooting summary

| Observed issue | Resolution or outcome |
|---|---|
| `az` / `func` command not found | Installed native CLI and Core Tools v4; versions verified |
| Windows pyenv shim lookup warning | Native Python 3.12 found by uv; warning did not block work |
| Not logged in | Interactive tenant-specific Azure login |
| AADSTS530035 device code blocked | Use regular browser login; security defaults retained |
| WSL gio browser launch failed / Chrome opened instead of Firefox | Firefox launcher and BROWSER variable, followed by tenant-specific login |
| Function App state/hostname columns blank | Use ARM properties query; portal running state separately observed |
| Local AzureWebJobsStorage unhealthy | HTTP tests passed; storage warning root cause not established; configure emulator/local storage if needed |
| Publish health endpoint 403 Forbidden | Validate function listing, portal code and actual requests; successful, exact root cause unconfirmed |
| Access key not displayed | Shell substitution holds value; check nonempty without printing; curl authenticated successfully |
| No-key request 401 | Expected security behavior; passed |
| Invocation count initially low | Later Application Insights data showed five successful records |

## 17. What you learned and next extensions

- Serverless hosting, HTTP trigger and Python decorator model; local tests and deployment workflow.
- Role-based authentication with managed identity versus API access key authentication.
- Resource provisioning, tagging, configuration, verifying resources through Portal and CLI.
- Azure CLI interactive authentication and security policy troubleshooting in WSL2.
- KQL filtering, aggregation, performance analysis and charts, telemetry correlation.
- Safe targeted cleanup and the distinction between deleting POC resources and subscription-wide billing.
- Optional next exercises: Blob/Queue trigger, timer trigger, Cosmos DB binding, Entra-protected API, API Management, CI/CD, load testing, alerts and infrastructure as code. These extensions were not implemented in this POC.

## 18. Screenshot reference index

The illustrated guide includes 46 sequential captures: 45 Azure Portal captures and one local runtime welcome page. Original browser account headers are excluded. The captures show the actual POC, not regenerated portal mockups. The resource-group screenshot shows the completed group, not the initial creation form. The GET test input fields are described in the guide; the first captured Test/Run panel shows POST.

| Screenshot | Visual checkpoint | Full capture |
|---|---|---|
| 01 | Open the newly created resource group | [Open](screenshots/01-164714-full.png) |
| 02 | Find Storage accounts in Azure search | [Open](screenshots/02-164943-full.png) |
| 03 | Storage account: Basics | [Open](screenshots/03-165211-full.png) |
| 04 | Storage: Advanced | [Open](screenshots/04-165934-full.png) |
| 05 | Storage: Networking | [Open](screenshots/05-170449-full.png) |
| 06 | Storage: Data protection | [Open](screenshots/06-170932-full.png) |
| 07 | Storage: Security | [Open](screenshots/07-171503-full.png) |
| 08 | Storage: Encryption | [Open](screenshots/08-171941-full.png) |
| 09 | Storage: Tags | [Open](screenshots/09-172258-full.png) |
| 10 | Storage: Review and create | [Open](screenshots/10-173121-full.png) |
| 11 | Storage: Deployment in progress | [Open](screenshots/11-173405-full.png) |
| 12 | Storage account: Overview | [Open](screenshots/12-173531-full.png) |
| 13 | Choose Flex Consumption hosting | [Open](screenshots/13-173844-full.png) |
| 14 | Function App: Basics | [Open](screenshots/14-174101-full.png) |
| 15 | Function App: Storage | [Open](screenshots/15-174403-full.png) |
| 16 | Function App: Networking | [Open](screenshots/16-174747-full.png) |
| 17 | Function App: Monitoring | [Open](screenshots/17-174950-full.png) |
| 18 | Function App: Durable Functions | [Open](screenshots/18-175243-full.png) |
| 19 | Function App: Deployment | [Open](screenshots/19-175609-full.png) |
| 20 | Authentication initially using Secrets (change these) | [Open](screenshots/20-175933-full.png) |
| 21 | Authentication with managed identity and minimum roles | [Open](screenshots/21-180346-full.png) |
| 22 | Function App: begin entering tags | [Open](screenshots/22-180813-full.png) |
| 23 | Function App: completed tags | [Open](screenshots/23-181156-full.png) |
| 24 | Function App: Review and create | [Open](screenshots/24-181258-full.png) |
| 25 | Function App: deployment successful | [Open](screenshots/25-181759-full.png) |
| 26 | Expand completed deployment details | [Open](screenshots/26-181958-full.png) |
| 27 | Function App Overview: runtime and hosting | [Open](screenshots/27-182245-full.png) |
| 28 | Resource group: initial five resources | [Open](screenshots/28-182633-full.png) |
| 29 | Application Insights: overview and metrics | [Open](screenshots/29-182907-full.png) |
| 30 | Log Analytics workspace: active and linked | [Open](screenshots/30-183210-full.png) |
| 31 | Local Functions runtime welcome page (localhost, not Portal) | [Open](screenshots/31-191957-full.png) |
| 32 | Deployed HttpExample: Code + Test | [Open](screenshots/32-192853-full.png) |
| 33 | Test/Run input: initial panel (use default function key for subsequent tests) | [Open](screenshots/33-193221-full.png) |
| 34 | Test/Run output: HTTP 200, Hello Irshad | [Open](screenshots/34-193400-full.png) |
| 35 | Prepare POST headers and default function key | [Open](screenshots/35-193545-full.png) |
| 36 | POST: JSON body and Content-Type header | [Open](screenshots/36-193651-full.png) |
| 37 | POST output: HTTP 200, Hello Azure Cloud | [Open](screenshots/37-193709-full.png) |
| 38 | Invocations: one recorded success, zero errors | [Open](screenshots/38-193807-full.png) |
| 39 | Invocation details: successful execution logs | [Open](screenshots/39-193854-full.png) |
| 40 | KQL query 1: recent HTTP requests | [Open](screenshots/40-195052-full.png) |
| 41 | KQL query 2: five successes, zero recorded failures | [Open](screenshots/41-195127-full.png) |
| 42 | KQL query 3: response duration | [Open](screenshots/42-195153-full.png) |
| 43 | KQL query 4: Python informational traces | [Open](screenshots/43-195225-full.png) |
| 44 | KQL query 5: request-count timechart | [Open](screenshots/44-195302-full.png) |
| 45 | Delete resource group: review six dependent resources | [Open](screenshots/45-195538-full.png) |
| 46 | Cleanup verified: dedicated POC group no longer listed | [Open](screenshots/46-195738-full.png) |

## 19. Official documentation

- [Create a Python Azure Function using CLI](https://learn.microsoft.com/en-us/azure/azure-functions/create-first-function-cli-python)
- [Azure Functions Core Tools local development](https://learn.microsoft.com/en-us/azure/azure-functions/functions-run-local)
- [Python developer guide](https://learn.microsoft.com/en-us/azure/azure-functions/functions-reference-python)
- [Flex Consumption plan](https://learn.microsoft.com/en-us/azure/azure-functions/flex-consumption-plan)
- [Flex Consumption configuration](https://learn.microsoft.com/en-us/azure/azure-functions/flex-consumption-how-to)
- [Python deployment build options](https://learn.microsoft.com/en-us/azure/azure-functions/python-build-options)
- [Azure CLI installation on Linux](https://learn.microsoft.com/en-us/cli/azure/install-azure-cli-linux)
- [Azure CLI interactive login](https://learn.microsoft.com/en-us/cli/azure/authenticate-azure-cli-interactively)
- [Azure Functions HTTP trigger](https://learn.microsoft.com/en-us/azure/azure-functions/functions-bindings-http-webhook-trigger)
- [Function access keys](https://learn.microsoft.com/en-us/azure/azure-functions/function-keys-how-to)
- [Azure Functions security](https://learn.microsoft.com/en-us/azure/azure-functions/security-concepts)
- [Analyze Application Insights telemetry](https://learn.microsoft.com/en-us/azure/azure-functions/analyze-telemetry-data)
- [Azure resource group deletion](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/delete-resource-group)
- [Log Analytics workspace deletion/recovery](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/delete-workspace)
- [uv documentation](https://docs.astral.sh/uv/)

**Final status:** POC implementation successful; 8/8 API tests and 5/5 KQL queries passed; six-resource dedicated group removed as verified in Azure Portal. Default workspace and Network Watcher groups retained for separate review.
