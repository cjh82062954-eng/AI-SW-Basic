from __future__ import annotations

from collections.abc import Callable, Iterator
from dataclasses import dataclass, field
from datetime import datetime
from functools import wraps
import json
import os
from pathlib import Path
import sys
import tempfile
import time
from typing import ParamSpec, TypeVar
import uuid

P = ParamSpec("P")
R = TypeVar("R")

DEFAULT_CATEGORIES = ["food", "transport", "rent", "utilities", "etc"]


class BudgetAppError(Exception):
    def __init__(self, message: str, hint: str = "", exit_code: int = 1) -> None:
        super().__init__(message)
        self.message = message
        self.hint = hint
        self.exit_code = exit_code


class ValidationError(BudgetAppError):
    def __init__(self, message: str, hint: str = "입력 형식을 다시 확인해 주세요.") -> None:
        super().__init__(message=message, hint=hint, exit_code=2)


class NotFoundError(BudgetAppError):
    def __init__(self, message: str, hint: str = "ID나 대상 항목이 존재하는지 확인해 주세요.") -> None:
        super().__init__(message=message, hint=hint, exit_code=3)


class ConflictError(BudgetAppError):
    def __init__(self, message: str, hint: str = "관련 데이터를 먼저 정리해 주세요.") -> None:
        super().__init__(message=message, hint=hint, exit_code=4)


def validate_date(date_str: str) -> str:
    value = date_str.strip()
    try:
        datetime.strptime(value, "%Y-%m-%d")
    except ValueError as exc:
        raise ValidationError(
            f"잘못된 날짜 형식입니다: '{date_str}'",
            "YYYY-MM-DD 형식(예: 2026-12-21)으로 입력하세요.",
        ) from exc
    return value


def validate_month(month_str: str) -> str:
    value = month_str.strip()
    try:
        datetime.strptime(value, "%Y-%m")
    except ValueError as exc:
        raise ValidationError(
            f"잘못된 월 형식입니다: '{month_str}'",
            "YYYY-MM 형식(예: 2026-12)으로 입력하세요.",
        ) from exc
    return value


def validate_tx_type(tx_type: str) -> str:
    value = tx_type.strip().lower()
    if value not in {"income", "expense"}:
        raise ValidationError(
            f"허용되지 않은 거래 타입입니다: '{tx_type}'",
            "'income' 또는 'expense' 중 하나를 입력하세요.",
        )
    return value


def validate_amount(amount: int | str) -> int:
    try:
        value = int(str(amount).strip())
    except ValueError as exc:
        raise ValidationError(f"금액은 정수여야 합니다: '{amount}'", "0보다 큰 정수를 입력하세요.") from exc
    if value <= 0:
        raise ValidationError(f"금액은 양수여야 합니다: {value}", "1 이상의 정수를 입력하세요.")
    return value


def parse_tags(raw: str | list[str] | None) -> list[str]:
    if raw is None:
        return []
    if isinstance(raw, list):
        return [t.strip() for t in raw if t and t.strip()]
    return [t.strip() for t in raw.split(",") if t.strip()]


def handle_cli_errors(func: Callable[P, int]) -> Callable[P, int]:
    @wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> int:
        try:
            return func(*args, **kwargs)
        except BudgetAppError as exc:
            print(f"[오류] {exc.message}", file=sys.stderr)
            if exc.hint:
                print(f"[해결 힌트] {exc.hint}", file=sys.stderr)
            return exc.exit_code
        except json.JSONDecodeError as exc:
            print(f"[오류] 저장 파일 파싱 실패 (line {exc.lineno}).", file=sys.stderr)
            print("[해결 힌트] JSONL 라인을 점검하거나 복구하세요.", file=sys.stderr)
            return 5
        except OSError as exc:
            print(f"[오류] 파일 입출력 오류: {exc.strerror or exc}", file=sys.stderr)
            print("[해결 힌트] -data-dir 권한과 디스크 공간을 확인하세요.", file=sys.stderr)
            return 6

    return wrapper


def measure_time(label: str) -> Callable[[Callable[P, R]], Callable[P, R]]:
    def decorator(func: Callable[P, R]) -> Callable[P, R]:
        @wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            start = time.perf_counter()
            try:
                return func(*args, **kwargs)
            finally:
                print(f"[timing:{label}] {(time.perf_counter() - start) * 1000:.2f} ms", file=sys.stderr)

        return wrapper

    return decorator


def audit_log(action: str) -> Callable[[Callable[P, R]], Callable[P, R]]:
    def decorator(func: Callable[P, R]) -> Callable[P, R]:
        @wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            print(f"[log] {action} 시작", file=sys.stderr)
            res = func(*args, **kwargs)
            print(f"[log] {action} 완료", file=sys.stderr)
            return res

        return wrapper

    return decorator


@dataclass(slots=True)
class Transaction:
    id: str
    type: str
    date: str
    amount: int
    category: str
    memo: str = ""
    tags: list[str] = field(default_factory=list)

    @classmethod
    def create(
        cls,
        tx_type: str,
        date: str,
        amount: int | str,
        category: str,
        memo: str = "",
        tags: str | list[str] | None = None,
    ) -> Transaction:
        return cls(
            id=f"tx_{uuid.uuid4().hex[:10]}",
            type=validate_tx_type(tx_type),
            date=validate_date(date),
            amount=validate_amount(amount),
            category=category.strip(),
            memo=memo.strip(),
            tags=parse_tags(tags),
        )

    def to_jsonl(self) -> str:
        return json.dumps(
            {
                "id": self.id,
                "type": self.type,
                "date": self.date,
                "amount": self.amount,
                "category": self.category,
                "memo": self.memo,
                "tags": self.tags,
            },
            ensure_ascii=False,
        )

    @classmethod
    def from_jsonl(cls, line: str) -> Transaction:
        data = json.loads(line)
        return cls(
            id=str(data["id"]),
            type=validate_tx_type(str(data["type"])),
            date=validate_date(str(data["date"])),
            amount=validate_amount(data["amount"]),
            category=str(data["category"]).strip(),
            memo=str(data.get("memo", "")),
            tags=parse_tags(data.get("tags", [])),
        )


class BaseJsonlStore:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def ensure_exists(self, default_lines: list[str] | None = None) -> bool:
        if self.path.exists():
            return False
        self._atomic_write_lines(default_lines if default_lines is not None else [])
        return True

    def _atomic_write_lines(self, lines: list[str]) -> None:
        parent = self.path.parent
        fd, tmp_name = tempfile.mkstemp(prefix=f".{self.path.name}.", suffix=".tmp", dir=parent)
        tmp_path = Path(tmp_name)
        try:
            with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
                for line in lines:
                    fh.write(line.rstrip("\n") + "\n")
                fh.flush()
                os.fsync(fh.fileno())
            os.replace(tmp_path, self.path)
        except Exception:
            tmp_path.unlink(missing_ok=True)
            raise


class TransactionRepository(BaseJsonlStore):
    def __init__(self, data_dir: Path) -> None:
        super().__init__(data_dir / "transactions.jsonl")

    def stream_all(self) -> Iterator[Transaction]:
        self.ensure_exists([])
        with self.path.open("r", encoding="utf-8") as fh:
            for raw_line in fh:
                line = raw_line.strip()
                if line:
                    yield Transaction.from_jsonl(line)

    def append(self, tx: Transaction) -> None:
        self.ensure_exists([])
        with self.path.open("a", encoding="utf-8", newline="\n") as fh:
            fh.write(tx.to_jsonl() + "\n")
            fh.flush()

    def get_by_id(self, tx_id: str) -> Transaction | None:
        return next((tx for tx in self.stream_all() if tx.id == tx_id), None)

    def update(self, updated: Transaction) -> bool:
        found = False
        lines: list[str] = []
        for tx in self.stream_all():
            if tx.id == updated.id:
                lines.append(updated.to_jsonl())
                found = True
            else:
                lines.append(tx.to_jsonl())
        if found:
            self._atomic_write_lines(lines)
        return found

    def delete(self, tx_id: str) -> bool:
        found = False
        lines: list[str] = []
        for tx in self.stream_all():
            if tx.id == tx_id:
                found = True
                continue
            lines.append(tx.to_jsonl())
        if found:
            self._atomic_write_lines(lines)
        return found

    def count_by_category(self, category: str) -> int:
        target = category.strip()
        return sum(1 for tx in self.stream_all() if tx.category == target)


class CategoryStore(BaseJsonlStore):
    def __init__(self, data_dir: Path) -> None:
        super().__init__(data_dir / "categories.jsonl")

    def initialize_if_missing(self) -> bool:
        return self.ensure_exists([json.dumps({"name": c}, ensure_ascii=False) for c in DEFAULT_CATEGORIES])

    def list_categories(self) -> list[str]:
        self.initialize_if_missing()
        names: list[str] = []
        with self.path.open("r", encoding="utf-8") as fh:
            for raw_line in fh:
                line = raw_line.strip()
                if not line:
                    continue
                name = str(json.loads(line)["name"]).strip()
                if name and name not in names:
                    names.append(name)
        return names

    def add(self, name: str) -> None:
        clean = name.strip()
        if not clean:
            raise ValidationError("카테고리 이름이 비어 있습니다.")
        current = self.list_categories()
        if clean in current:
            raise ValidationError(f"이미 존재하는 카테고리입니다: '{clean}'")
        current.append(clean)
        self._atomic_write_lines([json.dumps({"name": c}, ensure_ascii=False) for c in current])

    def remove(self, name: str) -> None:
        clean = name.strip()
        current = self.list_categories()
        if clean not in current:
            raise NotFoundError(f"존재하지 않는 카테고리입니다: '{clean}'")
        remaining = [c for c in current if c != clean]
        self._atomic_write_lines([json.dumps({"name": c}, ensure_ascii=False) for c in remaining])


class BudgetStore(BaseJsonlStore):
    def __init__(self, data_dir: Path) -> None:
        super().__init__(data_dir / "budgets.jsonl")

    def load_all(self) -> dict[str, int]:
        self.ensure_exists([])
        budgets: dict[str, int] = {}
        with self.path.open("r", encoding="utf-8") as fh:
            for raw_line in fh:
                line = raw_line.strip()
                if not line:
                    continue
                obj = json.loads(line)
                budgets[validate_month(str(obj["month"]))] = int(obj["amount"])
        return budgets

    def set_budget(self, month: str, amount: int) -> None:
        clean_month = validate_month(month)
        budgets = self.load_all()
        budgets[clean_month] = amount
        lines = [json.dumps({"month": m, "amount": amt}, ensure_ascii=False) for m, amt in sorted(budgets.items())]
        self._atomic_write_lines(lines)

    def get_budget(self, month: str) -> int | None:
        return self.load_all().get(validate_month(month))
# storage update # storage update
