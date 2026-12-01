import re
from pathlib import Path
import yaml

DOCS_DIR = Path("docs")
BASE_URL = "https://nsite.netstack.org"  # Replace with your actual GitHub Pages or custom URL

def parse_markdown(file_path: Path):
    text = file_path.read_text(encoding="utf-8")
    meta = {}
    body = text

    match = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", text, re.DOTALL)
    if match:
        meta = yaml.safe_load(match.group(1)) or {}
        body = match.group(2)

    return meta, body.strip()

def build_indexes():
    llms_index_lines = [
        "# NetStack Federation Documentation",
        "> Reference architecture, network overlay standards, monitoring patterns, and reciprocal backup runbooks for federated IT infrastructure sites.",
        "",
        "## Documentation Index",
    ]
    llms_full_blocks = [
        "# NetStack Federation Complete Knowledge Base",
        "> Consolidated single-file reference bundle for AI indexing (NotebookLM, RAG, and CLI agents).",
        "",
        "---",
    ]

    md_files = sorted(DOCS_DIR.rglob("*.md"))

    for md_file in md_files:
        rel_path = md_file.relative_to(DOCS_DIR)
        url_path = str(rel_path).replace("index.md", "").replace(".md", "/")
        full_url = f"{BASE_URL}/{url_path}".rstrip("/") + "/"

        meta, body = parse_markdown(md_file)
        title = meta.get("title", rel_path.stem.replace("-", " ").title())
        desc = meta.get("description", "NetStack reference documentation.")
        domain = meta.get("domain", "general")
        criticality = meta.get("criticality", "standard")

        llms_index_lines.append(f"- [{title}]({full_url}) [`{domain}`]: {desc}")

        llms_full_blocks.append(
            f"# {title}\n"
            f"- **Source Path:** `{rel_path}`\n"
            f"- **Canonical URL:** {full_url}\n"
            f"- **Domain:** {domain} | **Criticality:** {criticality}\n\n"
            f"{body}\n\n"
            f"---"
        )

    (DOCS_DIR / "llms.txt").write_text("\n".join(llms_index_lines) + "\n", encoding="utf-8")
    (DOCS_DIR / "llms-full.txt").write_text("\n\n".join(llms_full_blocks) + "\n", encoding="utf-8")
    print(f"Successfully generated llms.txt and llms-full.txt from {len(md_files)} files.")

if __name__ == "__main__":
    build_indexes()
