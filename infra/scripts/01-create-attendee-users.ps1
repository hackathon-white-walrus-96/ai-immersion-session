<#
.SYNOPSIS
    Creates 10 attendee Entra ID accounts for the Contoso Pharma IT AI Immersion Session.
.DESCRIPTION
    Idempotently creates attendee accounts (hackuser01..hackuser10@<domain>) on the currently
    logged-in Azure/Entra tenant and writes local gitignored credential files
    (attendees-credentials.csv and attendees-credentials.txt).
#>
[CmdletBinding()]
param(
    [string]$UserPrefix = "hackuser",
    [int]$Count = 10,
    [string]$Domain = "",
    [string]$OutputDir = (Resolve-Path "$PSScriptRoot\..\..").Path
)

$ErrorActionPreference = "Stop"

# Verify Azure CLI login
$account = az account show -o json | ConvertFrom-Json
if (-not $account) {
    throw "Not logged in to Azure CLI. Run: az login --tenant contosopharma.onmicrosoft.com"
}

if ([string]::IsNullOrWhiteSpace($Domain)) {
    $Domain = (az rest --method get --url "https://graph.microsoft.com/v1.0/domains" --query "value[?isDefault].id | [0]" -o tsv 2>$null)
    if ([string]::IsNullOrWhiteSpace($Domain)) {
        $Domain = ($account.user.name -split "@")[1]
    }
}

Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host " Contoso Pharma IT AI Immersion — Attendee Entra ID Provisioning"   -ForegroundColor Cyan
Write-Host " Tenant:  $($account.tenantId) ($Domain)"                  -ForegroundColor Cyan
Write-Host " Sub:     $($account.name)"                               -ForegroundColor Cyan
Write-Host " Users:   ${UserPrefix}01 .. ${UserPrefix}$('{0:D2}' -f $Count)" -ForegroundColor Cyan
Write-Host "==========================================================" -ForegroundColor Cyan

function New-StrongPassword {
    $upper = "ABCDEFGHJKLMNPQRSTUVWXYZ"
    $lower = "abcdefghijkmnopqrstuvwxyz"
    $digits = "23456789"
    $special = "!@#*-_+="
    $rng = [System.Security.Cryptography.RandomNumberGenerator]::Create()
    $bytes = New-Object byte[] 16
    $rng.GetBytes($bytes)
    $chars = @(
        $upper[$bytes[0] % $upper.Length],
        $upper[$bytes[1] % $upper.Length],
        $lower[$bytes[2] % $lower.Length],
        $lower[$bytes[3] % $lower.Length],
        $digits[$bytes[4] % $digits.Length],
        $digits[$bytes[5] % $digits.Length],
        $special[$bytes[6] % $special.Length],
        $special[$bytes[7] % $special.Length]
    )
    $pool = $upper + $lower + $digits
    for ($k = 8; $k -lt 14; $k++) {
        $chars += $pool[$bytes[$k] % $pool.Length]
    }
    return -join ($chars | Sort-Object { Get-Random })
}

$graphToken = az account get-access-token --resource "https://graph.microsoft.com" --query accessToken -o tsv
$graphHeaders = @{
    Authorization  = "Bearer $graphToken"
    "Content-Type" = "application/json"
}

$csvPath = Join-Path $OutputDir "attendees-credentials.csv"
$txtPath = Join-Path $OutputDir "attendees-credentials.txt"

$records = @()
$txtLines = @(
    "Contoso Pharma IT AI Immersion Session — Attendee Credentials",
    "Generated: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')",
    "Tenant Domain: $Domain ($($account.tenantId))",
    "Fabric Portal: https://app.fabric.microsoft.com",
    "Foundry Portal: https://ai.azure.com",
    "==========================================================",
    ""
)

for ($i = 1; $i -le $Count; $i++) {
    $num = "{0:D2}" -f $i
    $username = "${UserPrefix}${num}"
    $upn = "${username}@${Domain}"
    $displayName = "Workshop Attendee $num"
    $workspaceName = "ws-${UserPrefix}-${num}-fabric-iq"

    $existingId = $null
    try {
        $existingUser = Invoke-RestMethod -Method GET -Uri "https://graph.microsoft.com/v1.0/users/$upn`?`$select=id" -Headers $graphHeaders -ErrorAction Stop
        $existingId = $existingUser.id
    } catch {
        $existingId = $null
    }

    if (-not [string]::IsNullOrWhiteSpace($existingId)) {
        Write-Host "[EXISTS] $upn ($existingId)" -ForegroundColor Yellow
        $password = "[EXISTING - RESET IF NEEDED]"
        $userId = $existingId
    } else {
        $password = New-StrongPassword
        Write-Host "[CREATE] $upn ..." -ForegroundColor Green
        $body = @{
            accountEnabled    = $true
            displayName       = $displayName
            mailNickname      = $username
            userPrincipalName = $upn
            passwordProfile   = @{
                forceChangePasswordNextSignIn = $false
                password                      = $password
            }
        } | ConvertTo-Json -Depth 5
        $created = Invoke-RestMethod -Method POST -Uri "https://graph.microsoft.com/v1.0/users" -Headers $graphHeaders -Body $body
        $userId = $created.id
        Start-Sleep -Seconds 1
    }

    $records += [PSCustomObject]@{
        AttendeeNumber = $num
        DisplayName    = $displayName
        UPN            = $upn
        Password       = $password
        ObjectId       = $userId
        FabricWorkspace = $workspaceName
    }

    $txtLines += @(
        "Attendee $num ($displayName)",
        "  Username:         $upn",
        "  Password:         $password",
        "  ObjectId:         $userId",
        "  Fabric Workspace: $workspaceName",
        ""
    )
}

$records | Export-Csv -Path $csvPath -NoTypeInformation -Encoding UTF8
$txtLines | Set-Content -Path $txtPath -Encoding UTF8

Write-Host "`nSaved credentials (gitignored):" -ForegroundColor Green
Write-Host "  CSV: $csvPath"
Write-Host "  TXT: $txtPath"
