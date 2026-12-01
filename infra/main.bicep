// ============================================================================
// Contoso Pharma IT AI Immersion Session — Shared Hackathon Infrastructure (Bicep)
// Deploys:
//   - Azure Storage Account (Entra ID only) + 'contoso-sops' blob container
//   - Azure AI Search (Standard, Semantic enabled, Entra ID only)
//   - Microsoft Foundry Account (AIServices, Entra ID only) + Project
//   - Model Deployments: gpt-4.1 + text-embedding-3-large
//   - Optional Microsoft Fabric Capacity (F8 default for Ontology Graph builds)
//   - Role assignments for Facilitator & Managed Identities
// ============================================================================

@description('Primary Azure region for AI Foundry, AI Search, and Storage')
param location string = 'swedencentral'

@description('Entra ID Object ID of the facilitator / deploying admin')
param adminPrincipalId string

@description('UPN/email of the Fabric capacity administrator (e.g. admin@contosopharma.onmicrosoft.com)')
param fabricAdminUpn string

@description('Short prefix for all resource names')
param resourcePrefix string = 'pharma'

@description('Deploy a Microsoft Fabric capacity in this resource group')
param deployFabricCapacity bool = true

@description('Fabric capacity SKU (F8 recommended for smooth Ontology Graph builds across 10 attendees)')
@allowed(['F2', 'F4', 'F8', 'F16', 'F32', 'F64'])
param fabricCapacitySku string = 'F8'

@description('Azure region for Fabric Capacity (defaults to location)')
param fabricLocation string = location

@description('Azure AI Search SKU')
@allowed(['basic', 'standard', 'standard2'])
param searchSku string = 'standard'

@description('Chat / reasoning model name')
param chatModelName string = 'gpt-4.1'

@description('Chat / reasoning model version')
param chatModelVersion string = '2025-04-14'

@description('Chat model TPM capacity (in thousands)')
param chatModelCapacity int = 50

@description('Embedding model name')
param embeddingModelName string = 'text-embedding-3-large'

@description('Embedding model version')
param embeddingModelVersion string = '1'

@description('Embedding model TPM capacity (in thousands)')
param embeddingModelCapacity int = 30

var suffix = uniqueString(resourceGroup().id)
var storageName = toLower('st${resourcePrefix}${take(suffix, 10)}')
var searchName = toLower('srch-${resourcePrefix}-${take(suffix, 8)}')
var foundryName = toLower('ai-${resourcePrefix}-${take(suffix, 8)}')
var foundryProjectName = 'proj-${resourcePrefix}-iq'
var fabricName = toLower('fabric${resourcePrefix}${take(suffix, 8)}')

// Built-in Role Definition IDs
var roleAzureAIUser = '53ca6127-db72-4b80-b1b0-d745d6d5456d'
var roleAzureAIProjectManager = 'eadc314b-1a2d-4efa-be10-5d325db5065e'
var roleOpenAIUser = '5e0bd9bd-7b93-4f28-af87-19fc36ad61bd'
var roleSearchServiceContributor = '7ca78c08-252a-4471-8644-bb5ff32d4ba0'
var roleSearchIndexDataContributor = '8ebe5a00-799e-43f5-93ac-243d3dce84a7'
var roleSearchIndexDataReader = '1407120a-92aa-4202-b7e9-c0e197c71c8f'
var roleStorageBlobDataContributor = 'ba92f5b4-2d11-453d-a403-e96b0029c9fe'

// ============================================================================
// 1. AZURE STORAGE ACCOUNT (Unstructured SOP Documents)
// ============================================================================
resource storageAccount 'Microsoft.Storage/storageAccounts@2023-05-01' = {
  name: storageName
  location: location
  sku: {
    name: 'Standard_LRS'
  }
  kind: 'StorageV2'
  properties: {
    minimumTlsVersion: 'TLS1_2'
    supportsHttpsTrafficOnly: true
    allowBlobPublicAccess: false
    allowSharedKeyAccess: false
    publicNetworkAccess: 'Enabled'
  }
}

resource blobService 'Microsoft.Storage/storageAccounts/blobServices@2023-05-01' = {
  parent: storageAccount
  name: 'default'
}

resource sopsContainer 'Microsoft.Storage/storageAccounts/blobServices/containers@2023-05-01' = {
  parent: blobService
  name: 'contoso-sops'
  properties: {
    publicAccess: 'None'
  }
}

resource adminStorageRole 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  name: guid(storageAccount.id, adminPrincipalId, roleStorageBlobDataContributor)
  scope: storageAccount
  properties: {
    principalId: adminPrincipalId
    principalType: 'User'
    roleDefinitionId: subscriptionResourceId('Microsoft.Authorization/roleDefinitions', roleStorageBlobDataContributor)
  }
}

// ============================================================================
// 2. AZURE AI SEARCH (Foundry IQ Knowledge Base Engine)
// ============================================================================
resource searchService 'Microsoft.Search/searchServices@2023-11-01' = {
  name: searchName
  location: location
  sku: {
    name: searchSku
  }
  identity: {
    type: 'SystemAssigned'
  }
  properties: {
    replicaCount: 1
    partitionCount: 1
    hostingMode: 'default'
    publicNetworkAccess: 'enabled'
    disableLocalAuth: true
    semanticSearch: 'standard'
  }
}

resource adminSearchContributor 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  name: guid(searchService.id, adminPrincipalId, roleSearchServiceContributor)
  scope: searchService
  properties: {
    principalId: adminPrincipalId
    principalType: 'User'
    roleDefinitionId: subscriptionResourceId('Microsoft.Authorization/roleDefinitions', roleSearchServiceContributor)
  }
}

resource adminSearchIndexContributor 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  name: guid(searchService.id, adminPrincipalId, roleSearchIndexDataContributor)
  scope: searchService
  properties: {
    principalId: adminPrincipalId
    principalType: 'User'
    roleDefinitionId: subscriptionResourceId('Microsoft.Authorization/roleDefinitions', roleSearchIndexDataContributor)
  }
}

resource searchToStorageReader 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  name: guid(storageAccount.id, searchService.id, roleStorageBlobDataContributor)
  scope: storageAccount
  properties: {
    principalId: searchService.identity.principalId
    principalType: 'ServicePrincipal'
    roleDefinitionId: subscriptionResourceId('Microsoft.Authorization/roleDefinitions', roleStorageBlobDataContributor)
  }
}

// ============================================================================
// 3. MICROSOFT FOUNDRY ACCOUNT, MODELS & PROJECT
// ============================================================================
resource foundryAccount 'Microsoft.CognitiveServices/accounts@2025-04-01-preview' = {
  name: foundryName
  location: location
  kind: 'AIServices'
  sku: {
    name: 'S0'
  }
  identity: {
    type: 'SystemAssigned'
  }
  properties: {
    allowProjectManagement: true
    customSubDomainName: foundryName
    publicNetworkAccess: 'Enabled'
    disableLocalAuth: true
    networkAcls: {
      defaultAction: 'Allow'
      virtualNetworkRules: []
      ipRules: []
    }
  }
}

resource embeddingDeployment 'Microsoft.CognitiveServices/accounts/deployments@2025-04-01-preview' = {
  parent: foundryAccount
  name: embeddingModelName
  sku: {
    name: 'GlobalStandard'
    capacity: embeddingModelCapacity
  }
  properties: {
    model: {
      format: 'OpenAI'
      name: embeddingModelName
      version: embeddingModelVersion
    }
  }
}

resource chatDeployment 'Microsoft.CognitiveServices/accounts/deployments@2025-04-01-preview' = {
  parent: foundryAccount
  name: chatModelName
  sku: {
    name: 'GlobalStandard'
    capacity: chatModelCapacity
  }
  properties: {
    model: {
      format: 'OpenAI'
      name: chatModelName
      version: chatModelVersion
    }
  }
  dependsOn: [embeddingDeployment]
}

resource foundryProject 'Microsoft.CognitiveServices/accounts/projects@2025-04-01-preview' = {
  parent: foundryAccount
  name: foundryProjectName
  location: location
  identity: {
    type: 'SystemAssigned'
  }
  properties: {}
  dependsOn: [chatDeployment]
}

// Cross-service Managed Identity RBAC (Foundry <-> AI Search)
resource searchToFoundryOpenAIUser 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  name: guid(foundryAccount.id, searchService.id, roleOpenAIUser)
  scope: foundryAccount
  properties: {
    principalId: searchService.identity.principalId
    principalType: 'ServicePrincipal'
    roleDefinitionId: subscriptionResourceId('Microsoft.Authorization/roleDefinitions', roleOpenAIUser)
  }
}

resource searchToFoundryAIUser 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  name: guid(foundryAccount.id, searchService.id, roleAzureAIUser)
  scope: foundryAccount
  properties: {
    principalId: searchService.identity.principalId
    principalType: 'ServicePrincipal'
    roleDefinitionId: subscriptionResourceId('Microsoft.Authorization/roleDefinitions', roleAzureAIUser)
  }
}

resource projectToSearchReader 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  name: guid(searchService.id, foundryProject.id, roleSearchIndexDataReader)
  scope: searchService
  properties: {
    principalId: foundryProject.identity.principalId
    principalType: 'ServicePrincipal'
    roleDefinitionId: subscriptionResourceId('Microsoft.Authorization/roleDefinitions', roleSearchIndexDataReader)
  }
}

// Facilitator RBAC on Foundry Account & Project
resource adminFoundryAIUser 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  name: guid(foundryAccount.id, adminPrincipalId, roleAzureAIUser)
  scope: foundryAccount
  properties: {
    principalId: adminPrincipalId
    principalType: 'User'
    roleDefinitionId: subscriptionResourceId('Microsoft.Authorization/roleDefinitions', roleAzureAIUser)
  }
}

resource adminFoundryProjectManager 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  name: guid(foundryAccount.id, adminPrincipalId, roleAzureAIProjectManager)
  scope: foundryAccount
  properties: {
    principalId: adminPrincipalId
    principalType: 'User'
    roleDefinitionId: subscriptionResourceId('Microsoft.Authorization/roleDefinitions', roleAzureAIProjectManager)
  }
}

// ============================================================================
// 4. MICROSOFT FABRIC CAPACITY (Optional)
// ============================================================================
resource fabricCapacity 'Microsoft.Fabric/capacities@2023-11-01' = if (deployFabricCapacity) {
  name: fabricName
  location: fabricLocation
  sku: {
    name: fabricCapacitySku
    tier: 'Fabric'
  }
  properties: {
    administration: {
      members: [
        fabricAdminUpn
      ]
    }
  }
}

// ============================================================================
// OUTPUTS
// ============================================================================
output AZURE_STORAGE_ACCOUNT_NAME string = storageAccount.name
output AZURE_SEARCH_SERVICE_NAME string = searchService.name
output AZURE_SEARCH_SERVICE_ENDPOINT string = 'https://${searchService.name}.search.windows.net'
output AZURE_OPENAI_ENDPOINT string = foundryAccount.properties.endpoint
output MICROSOFT_FOUNDRY_ACCOUNT_NAME string = foundryAccount.name
output MICROSOFT_FOUNDRY_PROJECT_NAME string = foundryProject.name
output MICROSOFT_FOUNDRY_PROJECT_ENDPOINT string = 'https://${foundryAccount.name}.services.ai.azure.com/api/projects/${foundryProject.name}'
output AZURE_OPENAI_CHAT_DEPLOYMENT string = chatDeployment.name
output AZURE_OPENAI_EMBEDDING_DEPLOYMENT string = embeddingDeployment.name
output FABRIC_CAPACITY_NAME string = deployFabricCapacity ? fabricCapacity.name : ''
output FABRIC_CAPACITY_ID string = deployFabricCapacity ? fabricCapacity.id : ''
