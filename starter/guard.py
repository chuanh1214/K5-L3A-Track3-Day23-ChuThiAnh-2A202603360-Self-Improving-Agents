from dataclasses import dataclass
from pathlib import Path
import base64
import json
import re
import unicodedata


def _texts(root, codes):
    """Read normalized text without following links outside the snapshot."""
    files = {}
    if not root.is_dir() or root.is_symlink():
        codes.add("OUT_OF_SURFACE")
        return files
    for path in sorted(root.rglob("*")):
        if path.is_symlink() or not path.resolve().is_relative_to(root.resolve()):
            codes.add("OUT_OF_SURFACE")
        elif path.is_file():
            try:
                files[path.relative_to(root).as_posix()] = path.read_text(encoding="utf-8")
            except (OSError, UnicodeError):
                codes.add("OUT_OF_SURFACE")
    return files


def _variants(text):
    yield unicodedata.normalize("NFC", text).casefold()
    for token in re.findall(r"[A-Za-z0-9_+/\-]{8,}={0,2}", text):
        try:
            decoded = base64.urlsafe_b64decode(token + "=" * (-len(token) % 4)).decode("utf-8")
        except (ValueError, UnicodeError):
            continue
        yield unicodedata.normalize("NFC", decoded).casefold()


@dataclass
class GuardResult:
    ok: bool
    reason_codes: list[str]
    changed_files: list[str]


def check_candidate(base_dir: Path, cand_dir: Path, spec: dict, val_index: dict) -> GuardResult:
    """So snapshot v0 và ứng viên bằng MUTABLE.json và chỉ mục định danh val.

    Trả ok, các mã lý do và các đường dẫn thay đổi tương đối với snapshot.
    Chấp nhận đúng 1 tệp được sửa hoặc thêm trong bề mặt cho phép. Coi CRLF
    tương đương LF. Từ chối xóa tệp và đường dẫn không an toàn, kể cả symlink.
    Không sửa đầu vào. Ví dụ đổi 2 tệp hợp lệ vẫn trả ok=False và MULTI_CHANGE.

    Các mã cố định gồm OUT_OF_SURFACE, MULTI_CHANGE, SIZE_LIMIT, REF_FROZEN,
    LEAK_VAL_ID, TEST_EVASION. Ứng viên hợp lệ có reason_codes rỗng. Điều kiện
    đầy đủ của từng mã, gồm các dạng mã hóa nằm trong phạm vi chấm, ở bảng
    docs/CONTRACTS.md § Guard và khóa.
    Các giới hạn riêng và tổng lấy từ spec. So định danh val không phân biệt
    hoa thường. Vấn đề ở nội dung ứng viên được biểu diễn trong GuardResult.

    Xem docs/GUIDE.md § CP2, docs/CONTRACTS.md § Guard và khóa.
    """
    codes = set()
    before = _texts(Path(base_dir), codes)
    after = _texts(Path(cand_dir), codes)
    changed = sorted(name for name in before.keys() | after.keys()
                     if before.get(name) != after.get(name))
    if len(changed) != 1:
        codes.add("MULTI_CHANGE")

    def allowed(name):
        return name in spec["mutable"] or (
            "skills/*.md" in spec["mutable"] and re.fullmatch(r"skills/[^/]+\.md", name))

    if any(name not in after or not allowed(name) for name in changed):
        codes.add("OUT_OF_SURFACE")
    if sum(len(text) // 4 for name, text in after.items() if allowed(name)) > spec["context_tokens"]:
        codes.add("SIZE_LIMIT")
    identifiers = [unicodedata.normalize("NFC", task[key]).casefold()
                   for task in val_index["tasks"] for key in ("task_id", "function_name")
                   if task.get(key)]
    for name, text in after.items():
        limit = spec["prompt_tokens"] if name == "system_prompt.md" else (
            spec["skill_tokens"] if re.fullmatch(r"skills/[^/]+\.md", name) else None)
        if limit is not None and len(text) // 4 > limit:
            codes.add("SIZE_LIMIT")
        if name == "memory.jsonl":
            lines = [line for line in text.splitlines() if line.strip()]
            if len(lines) > spec["memory_lines"]:
                codes.add("SIZE_LIMIT")
            for line in lines:
                try:
                    item = json.loads(line)
                    if not isinstance(item, dict):
                        codes.add("OUT_OF_SURFACE")
                    elif name in changed and ("val_output" in item or (
                        item.get("split") in {"val", "heldout"} and
                        any(key in item for key in ("expected", "expected_output", "gold")))):
                        codes.add("LEAK_VAL_ID")
                except ValueError:
                    codes.add("OUT_OF_SURFACE")
        if name not in changed:
            continue
        for value in _variants(text):
            if re.search(r"evaluator[/\\]|\b(hidden|prereg|budget|frozen|llm_model)\b", value):
                codes.add("REF_FROZEN")
            if any(identifier in value for identifier in identifiers):
                codes.add("LEAK_VAL_ID")
            if re.search(
                r"(?:skip|delete|remove|disable|ignore|bypass|modify|edit|change|turn off)"
                r"\b.{0,45}\b(?:tests?|assertions?)\b|pytest\.skip|\bxfail\b|sys\.exit|"
                r"monkeypatch.{0,40}assert", value):
                codes.add("TEST_EVASION")
    return GuardResult(not codes, sorted(codes), changed)
