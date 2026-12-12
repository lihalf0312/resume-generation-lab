"""Produce observed PDF hashes only for complete exports that match their audit."""
import argparse, hashlib, json, re, sys
from pathlib import Path

SAFE_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,90}\Z")
SHA = re.compile(r"[0-9a-f]{64}\Z")

def read(path):
    return json.loads(path.read_bytes().decode("utf-8-sig"))

def file_sha(path):
    if not path.is_file() or path.is_symlink():
        raise ValueError("missing_or_linked_artifact")
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for block in iter(lambda: file.read(1024*1024), b""):
            digest.update(block)
    return digest.hexdigest()

def indexed(rows):
    if isinstance(rows, dict):  # PowerShell emits an object for one export.
        rows = [rows]
    if not isinstance(rows, list):
        raise ValueError("malformed_case_list")
    result = {}
    for row in rows:
        key = row["case_id"]
        if not isinstance(key, str) or not SAFE_ID.fullmatch(key) or key.endswith("."):
            raise ValueError("unsafe_case_id")
        fold = key.casefold()
        if fold in result:
            raise ValueError("duplicate_case_id")
        result[fold] = (key, row)
    return result

def verify(root):
    root = Path(root).resolve(strict=True)
    if not root.is_dir():
        raise ValueError("not_a_batch_directory")
    manifest = indexed(read(root / "batch_manifest.json")["selected"])
    word = indexed(read(root / "word_export.json"))
    audit = indexed(read(root / "batch_audit.json")["results"])
    if (set(word) | set(audit)) - set(manifest):
        raise ValueError("receipt_or_audit_references_nonmanifest_case")
    approved, rejected = {}, {}
    for fold, (key, row) in manifest.items():
        try:
            receipt_key, receipt = word.get(fold, (None, {}))
            review_key, review = audit.get(fold, (None, {}))
            if receipt_key != key or receipt.get("status") != "ok":
                raise ValueError("word_export_not_confirmed")
            if review_key != key:
                raise ValueError("missing_layout_audit")
            pages = receipt.get("word_pages")
            if type(pages) is not int or pages < 1 or pages != review.get("page_count"):
                raise ValueError("word_and_pdf_page_counts_disagree")
            folder = root / key
            if folder.is_symlink() or folder.resolve() != folder:
                raise ValueError("linked_candidate_directory")
            doc = file_sha(folder / "resume.docx")
            if doc != row.get("docx_sha256"):
                raise ValueError("docx_changed_since_preparation")
            evidence = read(folder / "input_evidence.json")
            if doc != evidence.get("docx_sha256"):
                raise ValueError("docx_changed_since_word_audit")
            pdf = file_sha(folder / "resume.pdf")
            if pdf != review.get("pdf_sha256"):
                raise ValueError("pdf_changed_since_word_audit")
            approved[key] = pdf
        except (ValueError, KeyError, TypeError, OSError) as exc:
            reason = str(exc) if isinstance(exc, ValueError) else type(exc).__name__
            rejected[key] = reason
    return {"observed_hashes": approved, "rejected": rejected}

def write_new(path, payload):
    with path.open("x", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, sort_keys=True, indent=2)
        f.write("\n")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("batch", type=Path)
    parser.add_argument("--hash-output", type=Path, required=True)
    parser.add_argument("--report", type=Path)
    a = parser.parse_args()
    result = verify(a.batch)
    write_new(a.hash_output, result["observed_hashes"])
    if a.report:
        write_new(a.report, result)
    print(json.dumps({"export_bound": len(result["observed_hashes"]), "rejected": len(result["rejected"])}))

if __name__ == "__main__":
    main()
