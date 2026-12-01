"""
01 — Upload Contoso Pharma SOPs to Azure Blob Storage and build a Hybrid + Semantic
Azure AI Search index using Entra ID authentication (zero static API keys!).

Usage:
    python 01_upload_and_index_sops.py
    python 01_upload_and_index_sops.py --index-name contoso-sops-hackuser01
"""

import argparse
import os
import re
from pathlib import Path
from dotenv import load_dotenv
from azure.identity import AzureCliCredential, DefaultAzureCredential, get_bearer_token_provider


def get_credential():
    """Prefer AzureCliCredential pinned to AZURE_TENANT_ID so corporate VS Code logins never collide with the hackathon tenant."""
    tenant_id = os.getenv("AZURE_TENANT_ID", "").strip() or None
    try:
        cred = AzureCliCredential(tenant_id=tenant_id)
        cred.get_token("https://management.azure.com/.default")
        return cred
    except Exception:
        return DefaultAzureCredential(
            exclude_visual_studio_code_credential=True,
            exclude_shared_token_cache_credential=True,
        )
from azure.storage.blob import BlobServiceClient
from azure.search.documents import SearchClient
from azure.search.documents.indexes import SearchIndexClient
from azure.search.documents.indexes.models import (
    SearchIndex,
    SearchField,
    SearchFieldDataType,
    SimpleField,
    SearchableField,
    VectorSearch,
    HnswAlgorithmConfiguration,
    VectorSearchProfile,
    SemanticConfiguration,
    SemanticField,
    SemanticPrioritizedFields,
    SemanticSearch,
)
from openai import AzureOpenAI

REPO_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(REPO_ROOT / ".env", override=True)

SOP_DIR = Path(__file__).resolve().parents[1] / "data" / "sops"


def chunk_markdown(file_path: Path) -> list[dict]:
    """Split each SOP markdown file by section headers for high-precision citations."""
    text = file_path.read_text(encoding="utf-8")
    doc_id = file_path.stem.split("-", 3)[:3]
    sop_code = "-".join(doc_id)
    title_line = text.splitlines()[0].lstrip("# ").strip()

    sections = re.split(r"\n(?=## )", text)
    chunks = []
    for idx, section in enumerate(sections):
        sec_lines = section.strip().splitlines()
        if not sec_lines:
            continue
        sec_title = sec_lines[0].lstrip("# ").strip()
        chunks.append({
            "id": f"{sop_code.lower()}-sec-{idx:02d}",
            "sop_code": sop_code,
            "title": title_line,
            "section": sec_title,
            "source_file": file_path.name,
            "content": section.strip(),
        })
    return chunks


def upload_sops_to_blob(credential: DefaultAzureCredential) -> None:
    account = os.getenv("AZURE_STORAGE_ACCOUNT_NAME", "").strip()
    container = os.getenv("AZURE_STORAGE_CONTAINER_NAME", "contoso-sops").strip()
    if not account:
        print("[Blob] AZURE_STORAGE_ACCOUNT_NAME not set — skipping blob upload.")
        return

    blob_url = f"https://{account}.blob.core.windows.net"
    client = BlobServiceClient(account_url=blob_url, credential=credential)
    container_client = client.get_container_client(container)
    try:
        for md_file in sorted(SOP_DIR.glob("*.md")):
            blob_client = container_client.get_blob_client(md_file.name)
            blob_client.upload_blob(md_file.read_bytes(), overwrite=True)
            print(f"[Blob] Uploaded {md_file.name} -> {account}/{container}")
    except Exception as exc:
        print(f"[Blob] Warning: Blob upload skipped ({exc.__class__.__name__}: {exc}). Continuing with AI Search indexing...")


def create_or_update_index(
    index_client: SearchIndexClient, index_name: str, embedding_dim: int
) -> None:
    fields = [
        SimpleField(name="id", type=SearchFieldDataType.String, key=True),
        SimpleField(name="sop_code", type=SearchFieldDataType.String, filterable=True, facetable=True),
        SearchableField(name="title", type=SearchFieldDataType.String),
        SearchableField(name="section", type=SearchFieldDataType.String),
        SimpleField(name="source_file", type=SearchFieldDataType.String, filterable=True),
        SearchableField(name="content", type=SearchFieldDataType.String),
        SearchField(
            name="content_vector",
            type=SearchFieldDataType.Collection(SearchFieldDataType.Single),
            searchable=True,
            vector_search_dimensions=embedding_dim,
            vector_search_profile_name="pharma-hnsw-profile",
        ),
    ]

    vector_search = VectorSearch(
        algorithms=[HnswAlgorithmConfiguration(name="pharma-hnsw")],
        profiles=[
            VectorSearchProfile(
                name="pharma-hnsw-profile",
                algorithm_configuration_name="pharma-hnsw",
            )
        ],
    )

    semantic_search = SemanticSearch(
        default_configuration_name="pharma-semantic-config",
        configurations=[
            SemanticConfiguration(
                name="pharma-semantic-config",
                prioritized_fields=SemanticPrioritizedFields(
                    title_field=SemanticField(field_name="title"),
                    content_fields=[
                        SemanticField(field_name="content"),
                        SemanticField(field_name="section"),
                    ],
                ),
            )
        ],
    )

    index = SearchIndex(
        name=index_name,
        fields=fields,
        vector_search=vector_search,
        semantic_search=semantic_search,
    )
    index_client.create_or_update_index(index)
    print(f"[Search] Created/updated hybrid + semantic index '{index_name}' (dim={embedding_dim})")


def main() -> None:
    parser = argparse.ArgumentParser(description="Upload and index Contoso Pharma SOPs into Foundry IQ / Azure AI Search")
    parser.add_argument("--index-name", default=os.getenv("AZURE_SEARCH_INDEX_NAME", "contoso-pharma-sops"))
    args = parser.parse_args()

    search_endpoint = os.environ["AZURE_SEARCH_SERVICE_ENDPOINT"]
    openai_endpoint = os.environ["AZURE_OPENAI_ENDPOINT"]
    embedding_deployment = os.getenv("AZURE_OPENAI_EMBEDDING_DEPLOYMENT", "text-embedding-3-large")

    credential = get_credential()
    upload_sops_to_blob(credential)

    token_provider = get_bearer_token_provider(
        credential, "https://cognitiveservices.azure.com/.default"
    )
    aoai = AzureOpenAI(
        azure_endpoint=openai_endpoint,
        azure_ad_token_provider=token_provider,
        api_version="2024-10-21",
    )

    all_chunks = []
    for md_file in sorted(SOP_DIR.glob("*.md")):
        all_chunks.extend(chunk_markdown(md_file))
    print(f"[Chunking] Prepared {len(all_chunks)} SOP sections from {SOP_DIR}")

    # Generate embeddings via Entra ID authenticated Foundry endpoint
    texts = [f"{c['title']} — {c['section']}\n{c['content']}" for c in all_chunks]
    emb_resp = aoai.embeddings.create(model=embedding_deployment, input=texts)
    embedding_dim = len(emb_resp.data[0].embedding)
    for chunk, item in zip(all_chunks, emb_resp.data):
        chunk["content_vector"] = item.embedding

    index_client = SearchIndexClient(endpoint=search_endpoint, credential=credential)
    create_or_update_index(index_client, args.index_name, embedding_dim)

    search_client = SearchClient(
        endpoint=search_endpoint, index_name=args.index_name, credential=credential
    )
    result = search_client.upload_documents(documents=all_chunks)
    succeeded = sum(1 for r in result if r.succeeded)
    print(f"[Search] Indexed {succeeded}/{len(all_chunks)} SOP chunks into '{args.index_name}' successfully!")


if __name__ == "__main__":
    main()
