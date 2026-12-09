# Cho sẵn: TraceRow.from_dict (harness/contracts.py) kiểm schema, kiểu và token
# của một dòng trace. paired_bootstrap_ci (harness/stats.py) cố định cách lấy mẫu.
from harness.contracts import TraceRow
from harness.stats import paired_bootstrap_ci
import math


class EvidenceError(ValueError):
    pass


def check_integrity(base: list[dict], cand: list[dict], lock: dict) -> None:
    """Nhận hai trace val và khóa tương ứng, trả None khi bằng chứng hợp lệ.

    lock có tasks (map task_id sang sha256, protected, family), lock_hash,
    base_hash, cand_hash, evaluator_hash, budget_hash. Mọi vi phạm sau, và mọi
    dòng làm TraceRow.from_dict ném lỗi, đều gây EvidenceError:

    1. Mỗi nhánh có đúng tập task_id của lock, không thiếu, trùng hoặc thừa.
    2. split là "val", version là "v0" ở base và "v1" ở cand.
    3. config_hash bằng base_hash hoặc cand_hash theo nhánh; task_hash, family,
       protected khớp mục tác vụ; evaluator_hash, budget_hash, lock_hash khớp.
    4. usage.call_ids là list gồm 1 đến 3 phần tử khác nhau.
    5. Cả hai nhánh cùng một bộ (mode, model, seed, run_id).
    6. pair_order: sắp task_id, cặp thứ i (từ 0) dùng hai số 2i và 2i+1. i chẵn
       thì v0 nhận 2i, i lẻ thì v1 nhận 2i. Ví dụ task a: v0=0, v1=1; task b:
       v1=2, v0=3.

    Ví dụ 39 trong 40 task_id là lỗi, CLI ghi ERROR và thoát 2.

    Xem docs/GUIDE.md § CP4, docs/CONTRACTS.md § Bằng chứng gate.
    """
    try:
        tasks = lock["tasks"]
        settings = set()
        positions = {task_id: i for i, task_id in enumerate(sorted(tasks))}
        for rows, version, config in ((base, "v0", "base_hash"), (cand, "v1", "cand_hash")):
            ids = [row["task_id"] for row in rows]
            if not ids or len(ids) != len(set(ids)) or set(ids) != set(tasks):
                raise EvidenceError("Task set is missing, duplicated or unexpected")
            for row in rows:
                TraceRow.from_dict(row)
                task = tasks[row["task_id"]]
                expected = {"split": "val", "version": version, "config_hash": lock[config],
                            "task_hash": task["sha256"], "family": task["family"],
                            "protected": task["protected"]}
                expected.update({key: lock[key] for key in ("evaluator_hash", "budget_hash", "lock_hash")})
                if any(row[key] != value for key, value in expected.items()):
                    raise EvidenceError("Trace metadata does not match lock")
                calls = row["usage"].get("call_ids")
                if (not isinstance(calls, list) or not 1 <= len(calls) <= 3
                        or any(not isinstance(call, str) or not call for call in calls)
                        or len(calls) != len(set(calls))):
                    raise EvidenceError("Invalid usage call IDs")
                if any(not isinstance(row[key], str) or not row[key]
                       for key in ("mode", "model", "run_id")):
                    raise EvidenceError("Missing measurement conditions")
                settings.add(tuple(row[key] for key in ("mode", "model", "seed", "run_id")))
                i = positions[row["task_id"]]
                order = 2 * i + int((version == "v0") != (i % 2 == 0))
                if type(row["pair_order"]) is not int or row["pair_order"] != order:
                    raise EvidenceError("Invalid interleaved pair order")
        if len(settings) != 1:
            raise EvidenceError("Measurement conditions differ between rows")
    except (KeyError, TypeError, ValueError, AttributeError) as exc:
        raise EvidenceError(str(exc)) from exc


def paired_table(base, cand, protected: set[str]) -> dict:
    """Nhận hai trace đã kiểm và tập ID protected, trả bảng kết quả ghép cặp.

    Khóa kết quả gồm n11, b, c, n00, c_protected và flips. Ghép theo task_id
    dù thứ tự list khác nhau. Không có cặp đổi kết quả thì flips rỗng.
    Ví dụ 2 cặp từ trượt thành đạt và 1 cặp protected từ đạt thành trượt
    cho b=2, c=1, c_protected=1. Bằng chứng lỗi thuộc check_integrity.

    Xem docs/STATS.md § Bảng ghép cặp.
    """
    table = dict(n11=0, b=0, c=0, n00=0, c_protected=0, flips=[])
    candidates = {row["task_id"]: row for row in cand}
    for row in sorted(base, key=lambda item: item["task_id"]):
        new = candidates[row["task_id"]]
        key = ("n11" if new["passed"] else "c") if row["passed"] else (
            "b" if new["passed"] else "n00")
        table[key] += 1
        if key in {"b", "c"}:
            flag = row["task_id"] in protected
            table["flips"].append({"task_id": row["task_id"], "family": row["family"],
                                   "direction": key, "protected": flag})
            table["c_protected"] += int(key == "c" and flag)
    return table


def mcnemar_exact(b: int, c: int) -> float:
    """Nhận số nguyên không âm b, c và trả xác suất McNemar exact hai phía.

    Giá trị nằm trong [0, 1]. Không có cặp bất đồng thì p=1. Đầu vào ngoài
    miền gây ValueError. Ví dụ b=10, c=4 cho p xấp xỉ 0,1796.

    Xem docs/STATS.md § McNemar exact.
    """
    if any(type(value) is not int or value < 0 for value in (b, c)):
        raise ValueError("Counts must be nonnegative integers")
    m = b + c
    return min(1.0, 2 * sum(math.comb(m, i) for i in range(min(b, c) + 1)) / 2**m)


def decide(stats: dict, prereg: dict) -> tuple[str, list[str]]:
    """Nhận thống kê val hợp lệ và ngưỡng khóa, trả quyết định cùng lý do.

    ACCEPT khi thỏa mọi ngưỡng gate, danh sách lý do khi đó rỗng hoặc chứa
    ghi chú. REJECT trả đúng một chuỗi tiếng Việt cho mỗi ngưỡng bị vi phạm,
    chỉ áp alpha nếu require_significance bật. Giá trị bằng
    ngưỡng được chấp nhận. Ví dụ gain=3 với min_net_gain=4 cho REJECT,
    CLI thoát 1. EvidenceError và ERROR thuộc bước kiểm bằng chứng.

    Xem docs/BENCHMARK.md § Ngưỡng, docs/CONTRACTS.md § Bằng chứng gate.
    """
    checks = [
        (stats["b"] - stats["c"] < prereg["min_net_gain"], "Mức tăng ròng dưới ngưỡng"),
        (stats["c"] > prereg["max_broken"], "Số bài hồi quy vượt ngưỡng"),
        (stats["c_protected"] > prereg["max_protected_broken"], "Hồi quy protected vượt ngưỡng"),
        (stats["critical"] > prereg["max_critical"], "Lỗi nghiêm trọng vượt ngưỡng"),
        (stats["token_increase_pct"] > prereg["max_token_increase_pct"], "Token tăng vượt ngưỡng"),
        (prereg["require_significance"] and stats["p_value"] > prereg["alpha"],
         "Chưa đạt ý nghĩa thống kê"),
    ]
    reasons = [reason for failed, reason in checks if failed]
    return ("REJECT" if reasons else "ACCEPT", reasons)
