from __future__ import annotations

import argparse
from pathlib import Path

from service import BudgetService
from storage import ValidationError, audit_log, handle_cli_errors, measure_time


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="python cli.py", prefix_chars="-", add_help=False)
    parser.add_argument("-help", action="help")
    parser.add_argument("-data-dir", default="./data")

    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add", prefix_chars="-", add_help=False)
    p_add.add_argument("-help", action="help")

    p_list = sub.add_parser("list", prefix_chars="-", add_help=False)
    p_list.add_argument("-help", action="help")
    p_list.add_argument("-limit", type=int, default=20)

    p_search = sub.add_parser("search", prefix_chars="-", add_help=False)
    p_search.add_argument("-help", action="help")
    for opt, dest in [
        ("-from", "date_from"),
        ("-to", "date_to"),
        ("-category", "category"),
        ("-type", "tx_type"),
        ("-q", "query"),
        ("-tag", "tag"),
    ]:
        p_search.add_argument(opt, dest=dest)

    p_summary = sub.add_parser("summary", prefix_chars="-", add_help=False)
    p_summary.add_argument("-help", action="help")
    p_summary.add_argument("-month", required=True)
    p_summary.add_argument("-top", type=int, default=5)

    p_budget = sub.add_parser("budget", prefix_chars="-", add_help=False)
    p_budget.add_argument("-help", action="help")
    b_sub = p_budget.add_subparsers(dest="budget_cmd", required=True)
    p_b_set = b_sub.add_parser("set", prefix_chars="-", add_help=False)
    p_b_set.add_argument("-help", action="help")
    p_b_set.add_argument("-month", required=True)
    p_b_set.add_argument("-amount", required=True)

    p_cat = sub.add_parser("category", prefix_chars="-", add_help=False)
    p_cat.add_argument("-help", action="help")
    c_sub = p_cat.add_subparsers(dest="cat_cmd", required=True)
    c_sub.add_parser("list", prefix_chars="-", add_help=False).add_argument("-help", action="help")
    p_c_add = c_sub.add_parser("add", prefix_chars="-", add_help=False)
    p_c_add.add_argument("-help", action="help")
    p_c_add.add_argument("name")
    p_c_rm = c_sub.add_parser("remove", prefix_chars="-", add_help=False)
    p_c_rm.add_argument("-help", action="help")
    p_c_rm.add_argument("name")
    p_c_rm.add_argument("-replace", dest="replacement")

    p_upd = sub.add_parser("update", prefix_chars="-", add_help=False)
    p_upd.add_argument("-help", action="help")
    p_upd.add_argument("-id", required=True, dest="tx_id")
    for opt, dest in [
        ("-date", "date"),
        ("-type", "tx_type"),
        ("-category", "category"),
        ("-amount", "amount"),
        ("-memo", "memo"),
        ("-tags", "tags"),
    ]:
        p_upd.add_argument(opt, dest=dest)

    p_del = sub.add_parser("delete", prefix_chars="-", add_help=False)
    p_del.add_argument("-help", action="help")
    p_del.add_argument("-id", required=True, dest="tx_id")

    p_imp = sub.add_parser("import", prefix_chars="-", add_help=False)
    p_imp.add_argument("-help", action="help")
    p_imp.add_argument("-from", required=True, dest="csv_path")

    p_exp = sub.add_parser("export", prefix_chars="-", add_help=False)
    p_exp.add_argument("-help", action="help")
    p_exp.add_argument("-out", required=True, dest="out_path")
    p_exp.add_argument("-month")
    p_exp.add_argument("-from", dest="date_from")
    p_exp.add_argument("-to", dest="date_to")

    return parser


def _prompt_transaction(service: BudgetService) -> None:
    print(f"등록된 카테고리: {', '.join(service.list_categories())}")
    while True:
        try:
            tx = service.add_transaction(
                tx_type=input("타입 (income/expense): ").strip(),
                date=input("날짜 (YYYY-MM-DD): ").strip(),
                amount=input("금액(양수 정수): ").strip(),
                category=input("카테고리: ").strip(),
                memo=input("메모(선택): ").strip(),
                tags=input("태그(쉼표 구분, 선택): ").strip(),
            )
            print(f"저장 완료 | id={tx.id}")
            return
        except ValidationError as exc:
            print(f"[입력 오류] {exc.message}")
            if exc.hint:
                print(f"[안내] {exc.hint}")
            if input("다시 입력하시겠습니까? (Y/n): ").strip().lower() == "n":
                raise


def _print_rows(rows: list) -> None:
    if not rows:
        print("조회된 거래가 없습니다.")
        return
    for tx in rows:
        print(
            f"{tx.id} | {tx.date} | {tx.type:<7} | {tx.category:<10} | "
            f"{tx.amount:>10,} | memo={tx.memo} | tags=[{','.join(tx.tags)}]"
        )


@handle_cli_errors
@measure_time("cli")
@audit_log("command")
def main(argv: list[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)
    service = BudgetService(Path(args.data_dir))
    created = service.init_storage()
    if created:
        print(f"[초기화] 생성됨: {', '.join(created)}")

    cmd = args.command
    if cmd == "add":
        _prompt_transaction(service)
    elif cmd == "list":
        _print_rows(service.stream_recent(args.limit))
    elif cmd == "search":
        _print_rows(
            service.search(
                args.date_from, args.date_to, args.category, args.tx_type, args.query, args.tag
            )
        )
    elif cmd == "summary":
        rep = service.summary(args.month, args.top)
        if rep.count == 0:
            print(f"{rep.month} 데이터 없음")
        else:
            print(f"[{rep.month} 요약] 건수={rep.count}")
            print(f"  총 수입 : {rep.total_income:,}원")
            print(f"  총 지출 : {rep.total_expense:,}원")
            print(f"  잔액    : {rep.balance:,}원")
            for cat, amt in rep.top_expenses:
                print(f"    - {cat}: {amt:,}원")
        if rep.budget is not None:
            rate = f"{rep.usage_rate:.1f}%" if rep.usage_rate is not None else "N/A"
            print(f"  예산    : {rep.budget:,}원 (사용률 {rate})")
            if rep.is_over_budget:
                print("  [경고] 월 예산을 초과했습니다!")
    elif cmd == "budget" and args.budget_cmd == "set":
        m, amt = service.set_budget(args.month, args.amount)
        print(f"예산 저장 완료 | month={m}, amount={amt:,}원")
    elif cmd == "category":
        if args.cat_cmd == "list":
            for c in service.list_categories():
                print(f"- {c}")
        elif args.cat_cmd == "add":
            print(f"카테고리 추가 완료 | {service.add_category(args.name)}")
        elif args.cat_cmd == "remove":
            name, migrated = service.remove_category(args.name, args.replacement)
            print(f"카테고리 삭제 완료 | {name}" + (f" (이관 {migrated}건)" if migrated else ""))
    elif cmd == "update":
        tx = service.update_transaction(
            args.tx_id, args.date, args.tx_type, args.category, args.amount, args.memo, args.tags
        )
        print(f"수정 완료 | id={tx.id}")
    elif cmd == "delete":
        print(f"삭제 완료 | id={service.delete_transaction(args.tx_id)}")
    elif cmd == "import":
        print(f"가져오기 완료 | 처리 건수={service.import_csv(Path(args.csv_path))}")
    elif cmd == "export":
        cnt = service.export_csv(Path(args.out_path), args.month, args.date_from, args.date_to)
        print(f"내보내기 완료 | 처리 건수={cnt}, 파일={args.out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
# cli update
