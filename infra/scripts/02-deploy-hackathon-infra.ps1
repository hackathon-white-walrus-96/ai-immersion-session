<#
.SYNOPSIS
    Deploys the shared Contoso Pharma IT AI Immersion infrastructure, assigns RBAC to the 10
    attendees, writes local .env, and seeds the Foundry IQ SOP index & Knowledge Base.
#>
[CmdletBinding()]
param(
    [string]$ResourceGroup = "rg-pharma-ai-immersion",
    [string]$Location = "swedencentral",
    [string]$FabricLocation = "",
    [bool]$DeployFabricCapacity = $true,
    [string]$FabricCapacitySku = "F8",
    [string]$CredentialsCsv = (Join-Path (Resolve-Path "$PSScriptRoot\..\..").Path "attendees-credentials.csv"),
    [switch]$SkipSeeding
)

$ErrorActionPreference = "Stop"
$repoRoot = (Resolve-Path "$PSScriptRoot\..\..").Path
$bicepFile = Join-Path $repoRoot "infra\main.bicep"

if ([string]::IsNullOrWhiteSpace($FabricLocation)) {
    $FabricLocation = $Location
}

$account = az account show -o json | ConvertFrom-Json
$signedInUser = az ad signed-in-user show -o json | ConvertFrom-Json

Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host " Contoso Pharma IT AI Immersion — Deploying Shared Infrastructure"   -ForegroundColor Cyan
Write-Host " Subscription: $($account.name) ($($account.id))"          -ForegroundColor Cyan
Write-Host " Resource Group: $ResourceGroup ($Location)"              -ForegroundColor Cyan
Write-Host " Admin: $($signedInUser.userPrincipalName)"                -ForegroundColor Cyan
Write-Host "==========================================================" -ForegroundColor Cyan

# Ensure resource providers are registered
foreach ($ns in @("Microsoft.CognitiveServices", "Microsoft.Search", "Microsoft.Storage", "Microsoft.Fabric")) {
    az provider register --namespace $ns --only-show-errors | Out-Null
}

Write-Host "`n[1/4] Creating Resource Group '$ResourceGroup'..." -ForegroundColor Green
az group create --name $ResourceGroup --location $Location -o none

Write-Host "`n[2/4] Deploying Bicep template (AI Foundry, AI Search, Storage, Fabric Capacity)..." -ForegroundColor Green
$deployJson = az deployment group create `
    --resource-group $ResourceGroup `
    --name "pharma-ai-immersion-$(Get-Date -Format 'yyyyMMddHHmm')" `
    --template-file $bicepFile `
    --parameters `
        location=$Location `
        fabricLocation=$FabricLocation `
        adminPrincipalId=$($signedInUser.id) `
        fabricAdminUpn=$($signedInUser.userPrincipalName) `
        deployFabricCapacity=$DeployFabricCapacity `
        fabricCapacitySku=$FabricCapacitySku `
    -o json

$deploy = $deployJson | ConvertFrom-Json
$out = $deploy.properties.outputs

Write-Host "`nDeployment succeeded!" -ForegroundColor Green
Write-Host "  Foundry Project: $($out.MICROSOFT_FOUNDRY_PROJECT_ENDPOINT.value)"
Write-Host "  OpenAI Endpoint: $($out.AZURE_OPENAI_ENDPOINT.value)"
Write-Host "  AI Search:       $($out.AZURE_SEARCH_SERVICE_ENDPOINT.value)"
Write-Host "  Storage Account: $($out.AZURE_STORAGE_ACCOUNT_NAME.value)"
Write-Host "  Fabric Capacity: $($out.FABRIC_CAPACITY_NAME.value)"

# Write local gitignored .env
$envPath = Join-Path $repoRoot ".env"
@"
AZURE_TENANT_ID=$($account.tenantId)
AZURE_SUBSCRIPTION_ID=$($account.id)
AZURE_RESOURCE_GROUP=$ResourceGroup
MICROSOFT_FOUNDRY_PROJECT_ENDPOINT=$($out.MICROSOFT_FOUNDRY_PROJECT_ENDPOINT.value)
AZURE_OPENAI_ENDPOINT=$($out.AZURE_OPENAI_ENDPOINT.value)
AZURE_OPENAI_CHAT_DEPLOYMENT=$($out.AZURE_OPENAI_CHAT_DEPLOYMENT.value)
AZURE_OPENAI_EMBEDDING_DEPLOYMENT=$($out.AZURE_OPENAI_EMBEDDING_DEPLOYMENT.value)
AZURE_SEARCH_SERVICE_ENDPOINT=$($out.AZURE_SEARCH_SERVICE_ENDPOINT.value)
AZURE_SEARCH_INDEX_NAME=contoso-pharma-sops
FOUNDRY_IQ_KNOWLEDGE_SOURCE_NAME=contoso-sop-source
FOUNDRY_IQ_KNOWLEDGE_BASE_NAME=contoso-pharma-kb
AZURE_STORAGE_ACCOUNT_NAME=$($out.AZURE_STORAGE_ACCOUNT_NAME.value)
AZURE_STORAGE_CONTAINER_NAME=contoso-sops
FABRIC_WORKSPACE_NAME=ws-pharma-demo-fabric-iq
FABRIC_LAKEHOUSE_NAME=Contoso_Pharma_Lakehouse
FABRIC_ONTOLOGY_NAME=ContosoPharmaSupplyChainOntology
"@ | Set-Content -Path $envPath -Encoding UTF8
Write-Host "Wrote local .env -> $envPath" -ForegroundColor Green

# Grant RBAC to the 10 attendees at RG scope
Write-Host "`n[3/4] Assigning Azure RBAC to attendees on '$ResourceGroup'..." -ForegroundColor Green
if (Test-Path $CredentialsCsv) {
    $rgId = az group show --name $ResourceGroup --query id -o tsv
    $attendees = Import-Csv $CredentialsCsv
    $roles = @(
        "Reader",
        "Azure AI User",
        "Azure AI Project Manager",
        "Search Service Contributor",
        "Search Index Data Contributor",
        "Storage Blob Data Contributor"
    )
    foreach ($att in $attendees) {
        if ([string]::IsNullOrWhiteSpace($att.ObjectId)) { continue }
        Write-Host "  Granting RBAC to $($att.UPN)..."
        foreach ($role in $roles) {
            az role assignment create `
                --assignee-object-id $att.ObjectId `
                --assignee-principal-type User `
                --role $role `
                --scope $rgId `
                --only-show-errors -o none 2>$null
        }
    }
    Write-Host "RBAC assignments completed for $($attendees.Count) attendees." -ForegroundColor Green
} else {
    Write-Warning "Credentials CSV not found at $CredentialsCsv — run 01-create-attendee-users.ps1 first to assign attendee RBAC."
}

# Seed SOPs & Foundry IQ Knowledge Base
if (-not $SkipSeeding) {
    Write-Host "`n[4/4] Waiting 30s for RBAC propagation before seeding Foundry IQ SOP index..." -ForegroundColor Yellow
    Start-Sleep -Seconds 30
    $srcDir = Join-Path $repoRoot "stream-b-foundry-iq\src"
    Push-Location $srcDir
    try {
        if (Get-Command uv -ErrorAction SilentlyContinue) {
            uv run --with-requirements requirements.txt python 01_upload_and_index_sops.py
            uv run --with-requirements requirements.txt python 02_create_foundry_iq_kb.py
        } else {
            python 01_upload_and_index_sops.py
            python 02_create_foundry_iq_kb.py
        }
    } finally {
        Pop-Location
    }
}
