from __future__ import annotations

from collections import Counter
from collections.abc import Iterator
import csv
from dataclasses import dataclass
from pathlib import Path

from storage import (
    BudgetAppError,
    BudgetStore,
    CategoryStore,
    ConflictError,
    NotFoundError,
    Transaction,
    TransactionRepository,
    ValidationError,
    parse_tags,
    validate_amount,
    validate_date,
    validate_month,
    validate_tx_type,
)

CSV_COLUMNS = ["date", "type", "category", "amount", "memo", "tags"]


@dataclass(slots=True)
class SummaryReport:
    month: str
    count: int
    total_income: int
    total_expense: int
    balance: int
    top_expenses: list[tuple[str, int]]
    budget: int | None
    usage_rate: float | None
    is_over_budget: bool


class BudgetService:
    def __init__(self, data_dir: Path) -> None:
        self.data_dir = data_dir
        self.tx_repo = TransactionRepository(data_dir)
        self.cat_store = CategoryStore(data_dir)
        self.budget_store = BudgetStore(data_dir)

    def init_storage(self) -> list[str]:
        created: list[str] = []
        if self.tx_repo.ensure_exists([]):
            created.append(self.tx_repo.path.name)
        if self.cat_store.initialize_if_missing():
            created.append(self.cat_store.path.name)
        if self.budget_store.ensure_exists([]):
            created.append(self.budget_store.path.name)
        return created

    def add_transaction(
        self,
        tx_type: str,
        date: str,
        amount: int | str,
        category: str,
        memo: str = "",
        tags: str | list[str] | None = None,
    ) -> Transaction:
        categories = self.cat_store.list_categories()
        clean_cat = category.strip()
        if clean_cat not in categories:
            raise ValidationError(
                f"등록되지 않은 카테고리입니다: '{clean_cat}'",
                f"사용 가능: {', '.join(categories)}",
            )
        tx = Transaction.create(tx_type, date, amount, clean_cat, memo, tags)
        self.tx_repo.append(tx)
        return tx

    def stream_recent(self, limit: int = 20) -> list[Transaction]:
        if limit <= 0:
            raise ValidationError("-limit 값은 1 이상이어야 합니다.")
        items = list(self.tx_repo.stream_all())
        items.sort(key=lambda t: (t.date, t.id), reverse=True)
        return items[:limit]

    def _iter_filtered(
        self,
        date_from: str | None = None,
        date_to: str | None = None,
        category: str | None = None,
        tx_type: str | None = None,
        query: str | None = None,
        tag: str | None = None,
    ) -> Iterator[Transaction]:
        c_from = validate_date(date_from) if date_from else None
        c_to = validate_date(date_to) if date_to else None
        c_type = validate_tx_type(tx_type) if tx_type else None
        c_cat = category.strip() if category else None
        c_q = query.strip().lower() if query else None
        c_tag = tag.strip().lower() if tag else None

        for tx in self.tx_repo.stream_all():
            if c_from and tx.date < c_from:
                continue
            if c_to and tx.date > c_to:
                continue
            if c_type and tx.type != c_type:
                continue
            if c_cat and tx.category != c_cat:
                continue
            if c_q and c_q not in tx.memo.lower() and c_q not in tx.category.lower():
                continue
            if c_tag and c_tag not in {t.lower() for t in tx.tags}:
                continue
            yield tx

    def search(
        self,
        date_from: str | None = None,
        date_to: str | None = None,
        category: str | None = None,
        tx_type: str | None = None,
        query: str | None = None,
        tag: str | None = None,
    ) -> list[Transaction]:
        matched = list(self._iter_filtered(date_from, date_to, category, tx_type, query, tag))
        matched.sort(key=lambda t: (t.date, t.id), reverse=True)
        return matched

    def summary(self, month: str, top_n: int = 5) -> SummaryReport:
        clean_month = validate_month(month)
        if top_n <= 0:
            raise ValidationError("-top 값은 1 이상이어야 합니다.")

        total_income = total_expense = count = 0
        expense_by_cat: Counter[str] = Counter()

        for tx in self.tx_repo.stream_all():
            if not tx.date.startswith(clean_month):
                continue
            count += 1
            if tx.type == "income":
                total_income += tx.amount
            else:
                total_expense += tx.amount
                expense_by_cat[tx.category] += tx.amount

        budget = self.budget_store.get_budget(clean_month)
        usage_rate = (total_expense / budget) * 100.0 if budget and budget > 0 else None
        is_over_budget = budget is not None and total_expense > budget

        return SummaryReport(
            month=clean_month,
            count=count,
            total_income=total_income,
            total_expense=total_expense,
            balance=total_income - total_expense,
            top_expenses=expense_by_cat.most_common(top_n),
            budget=budget,
            usage_rate=usage_rate,
            is_over_budget=is_over_budget,
        )

    def set_budget(self, month: str, amount: int | str) -> tuple[str, int]:
        clean_month = validate_month(month)
        clean_amount = validate_amount(amount)
        self.budget_store.set_budget(clean_month, clean_amount)
        return clean_month, clean_amount

    def list_categories(self) -> list[str]:
        return self.cat_store.list_categories()

    def add_category(self, name: str) -> str:
        self.cat_store.add(name)
        return name.strip()

    def remove_category(self, name: str, replacement: str | None = None) -> tuple[str, int]:
        clean_name = name.strip()
        used_count = self.tx_repo.count_by_category(clean_name)
        if used_count > 0 and not replacement:
            raise ConflictError(
                f"카테고리 '{clean_name}' 사용 거래 {used_count}건 존재",
                f"category remove {clean_name} -replace <대체카테고리>",
            )
        migrated = 0
        if used_count > 0 and replacement:
            clean_rep = replacement.strip()
            cats = self.cat_store.list_categories()
            if clean_rep not in cats or clean_rep == clean_name:
                raise ValidationError(f"유효하지 않은 대체 카테고리: '{clean_rep}'")
            for tx in list(self.tx_repo.stream_all()):
                if tx.category == clean_name:
                    self.tx_repo.update(
                        Transaction(tx.id, tx.type, tx.date, tx.amount, clean_rep, tx.memo, tx.tags)
                    )
                    migrated += 1
        self.cat_store.remove(clean_name)
        return clean_name, migrated

    def update_transaction(
        self,
        tx_id: str,
        date: str | None = None,
        tx_type: str | None = None,
        category: str | None = None,
        amount: int | str | None = None,
        memo: str | None = None,
        tags: str | None = None,
    ) -> Transaction:
        existing = self.tx_repo.get_by_id(tx_id)
        if existing is None:
            raise NotFoundError(f"거래 ID '{tx_id}'를 찾을 수 없습니다.")
        new_cat = existing.category
        if category is not None:
            clean_cat = category.strip()
            if clean_cat not in self.cat_store.list_categories():
                raise ValidationError(f"등록되지 않은 카테고리: '{clean_cat}'")
            new_cat = clean_cat
        updated = Transaction(
            id=existing.id,
            type=validate_tx_type(tx_type) if tx_type is not None else existing.type,
            date=validate_date(date) if date is not None else existing.date,
            amount=validate_amount(amount) if amount is not None else existing.amount,
            category=new_cat,
            memo=memo.strip() if memo is not None else existing.memo,
            tags=parse_tags(tags) if tags is not None else existing.tags,
        )
        self.tx_repo.update(updated)
        return updated

    def delete_transaction(self, tx_id: str) -> str:
        if not self.tx_repo.delete(tx_id):
            raise NotFoundError(f"거래 ID '{tx_id}'를 찾을 수 없습니다.")
        return tx_id

    def import_csv(self, csv_path: Path) -> int:
        if not csv_path.exists():
            raise NotFoundError(f"CSV 파일 없음: '{csv_path}'")
        imported = 0
        with csv_path.open("r", encoding="utf-8-sig", newline="") as fh:
            reader = csv.DictReader(fh)
            if not reader.fieldnames or not {"date", "type", "category", "amount"}.issubset(set(reader.fieldnames)):
                raise ValidationError("CSV 헤더 오류", "필수: date,type,category,amount")
            for row_idx, row in enumerate(reader, start=2):
                try:
                    self.add_transaction(
                        row.get("type", ""),
                        row.get("date", ""),
                        row.get("amount", ""),
                        row.get("category", ""),
                        row.get("memo", "") or "",
                        row.get("tags", "") or "",
                    )
                    imported += 1
                except BudgetAppError as exc:
                    raise ValidationError(f"CSV {row_idx}행 실패: {exc.message}", exc.hint) from exc
        return imported

    def export_csv(
        self,
        out_path: Path,
        month: str | None = None,
        date_from: str | None = None,
        date_to: str | None = None,
    ) -> int:
        if month:
            clean_month = validate_month(month)
            date_from, date_to = f"{clean_month}-01", f"{clean_month}-31"
        elif not (date_from and date_to):
            raise ValidationError("export에는 -month 또는 (-from, -to)가 필요합니다.")

        rows = sorted(self._iter_filtered(date_from=date_from, date_to=date_to), key=lambda t: (t.date, t.id))
        out_path.parent.mkdir(parents=True, exist_ok=True)
        with out_path.open("w", encoding="utf-8", newline="") as fh:
            writer = csv.DictWriter(fh, fieldnames=CSV_COLUMNS)
            writer.writeheader()
            for tx in rows:
                writer.writerow(
                    {
                        "date": tx.date,
                        "type": tx.type,
                        "category": tx.category,
                        "amount": tx.amount,
                        "memo": tx.memo,
                        "tags": ",".join(tx.tags),
                    }
                )
        return len(rows)
# service update
