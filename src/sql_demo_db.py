"""Build and verify lesson 3.1.1 on an empty SQL Server database using sqlcmd."""
import argparse
from hashlib import sha256
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory


SOURCE_DIGESTS = {
    "schema": "1888f769f5cd1411e4c76137d3571cbd73a7af70bd2374c2d5472b063f892ce2",
    "data": "d3d16ce1c4b434bc32aee297f9e388f7f896a450d407c918b76a3dedb19c2f03",
}
# Per-table totals derived from the two pinned lesson previews. No source rows are distributed.
EXPECTED_ROWS = {
    "Customers": 50, "CustomersType": 4, "Departments": 10,
    "Employees": 50, "InvDetail": 0, "InvMaster": 0,
    "Inventorys": 0, "InventorysDetail": 0, "InventorysType": 9,
    "Overtimes": 93, "Places": 3, "Products": 10,
    "ProductsPrice": 10, "ProductsType": 3, "Purchases": 2,
    "PurchasesDetail": 4, "Sales": 20, "SalesDetail": 40,
    "SalesRecord": 27, "SchoolsKaohsiung": 8, "SchoolsTaichung": 8,
    "SchoolsTaipei": 8, "Scores": 12, "Students": 6,
    "Subjects": 4, "Teachers": 2, "Units": 13,
    "Users": 11, "Vendors": 50, "VendorsType": 11,
    "Warehouses": 3,
}

CONTEXT = """SET NOCOUNT ON;
SET XACT_ABORT ON;
IF DB_NAME() COLLATE Latin1_General_100_BIN2 <> N'sqldemo'
    THROW 51001, 'Select the training database sqldemo.', 1;
GO
"""
BEGIN = """BEGIN TRANSACTION;
DECLARE @lock_result int;
EXEC @lock_result = sys.sp_getapplock @Resource=N'rsb.sql-demo-bootstrap',
    @LockMode='Exclusive', @LockOwner='Transaction', @LockTimeout=0;
IF @lock_result < 0
    THROW 51002, 'Another training initialization is running.', 1;
IF COALESCE(HAS_PERMS_BY_NAME(DB_NAME(), 'DATABASE', 'VIEW DEFINITION'), 0) <> 1
    THROW 51003, 'Full database metadata visibility is required to verify the empty target.', 1;
IF EXISTS (SELECT 1 FROM sys.objects WHERE is_ms_shipped = 0)
    THROW 51004, 'The training database already contains objects. Use verify or a fresh database.', 1;
GO
"""


def source_batch(path, kind):
    # HackMD exports use UTF-8. Windows editors may add a BOM or change line endings.
    content = path.read_text(encoding="utf-8-sig")
    if sha256(content.encode("utf-8")).hexdigest() != SOURCE_DIGESTS[kind]:
        raise ValueError(f"The {kind} preview differs from the reviewed lesson version.")
    match = re.search(r"^\x60{3}sql=\n(.*?)^\x60{3}[ \t]*$", content, re.M | re.S)
    if not match:
        raise ValueError(f"The {kind} preview has no SQL block.")
    block = match.group(1).rstrip()
    if block.splitlines()[-1].strip().upper() != "GO":
        block += "\nGO"
    return block + "\n"


def verification(commit=False):
    # Identifiers come exclusively from EXPECTED_ROWS, never from command-line input.
    counts = "\nUNION ALL\n".join(
        f"SELECT N'{name}', COUNT_BIG(*) FROM dbo.[{name}]"
        for name in EXPECTED_ROWS
    )
    expected = ", ".join(f"(N'{name}', {count})" for name, count in EXPECTED_ROWS.items())
    finish = "COMMIT TRANSACTION;" if commit else ""
    return f"""DECLARE @actual TABLE (name sysname PRIMARY KEY, n bigint NOT NULL);
INSERT INTO @actual {counts};
IF (SELECT COUNT(*) FROM sys.tables WHERE is_ms_shipped = 0) <> {len(EXPECTED_ROWS)}
    THROW 51005, 'Unexpected set of lesson tables.', 1;
IF EXISTS (SELECT name, n FROM (VALUES {expected}) AS expected(name, n)
           EXCEPT SELECT name, n FROM @actual)
    THROW 51006, 'The lesson row counts differ.', 1;
DECLARE @keys int = (SELECT COUNT(*) FROM sys.key_constraints
                     WHERE type = 'PK' AND is_ms_shipped = 0);
IF @keys <> {len(EXPECTED_ROWS)}
    THROW 51007, 'The lesson primary keys differ.', 1;
{finish}
SELECT CONCAT('SQL311 tables=', COUNT(*), ' populated=',
              SUM(CASE WHEN n > 0 THEN 1 ELSE 0 END),
              ' rows=', SUM(n), ' primary_keys=', @keys) FROM @actual;
GO
"""


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    commands = cli.add_subparsers(dest="command", required=True)
    init = commands.add_parser("init", help="Load the two reviewed Markdown previews into a fresh sqldemo.")
    verify = commands.add_parser("verify", help="Read back the lesson counts and primary keys.")
    for command in (init, verify):
        command.add_argument("--server", required=True, help="SQL Server instance for this exercise")
        command.add_argument("--database", default="sqldemo")
    init.add_argument("--schema", required=True, type=Path)
    init.add_argument("--data", required=True, type=Path)
    args = cli.parse_args(argv)
    try:
        sql = ":ON ERROR EXIT\n" + CONTEXT
        if args.command == "init":
            sql += BEGIN + source_batch(args.schema, "schema") + source_batch(args.data, "data")
        sql += verification(commit=args.command == "init")
        # File mode consumes all GO batches on Windows ODBC sqlcmd in one connection.
        with TemporaryDirectory(prefix="sql311-") as scratch:
            batch_file = Path(scratch) / "lesson.sql"
            batch_file.write_bytes(sql.encode("utf-8-sig"))
            result = subprocess.run(
                ["sqlcmd", "-S", args.server, "-d", args.database, "-E", "-b", "-V", "11",
                 "-x", "-f", "65001", "-l", "15", "-h", "-1", "-W", "-i", str(batch_file)],
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            )
        output = result.stdout.decode("utf-8-sig", errors="replace")
        if result.returncode:
            print(output.strip(), file=sys.stderr)
            return result.returncode
        count = len(EXPECTED_ROWS)
        populated = sum(n > 0 for n in EXPECTED_ROWS.values())
        receipt = (f"SQL311 tables={count} populated={populated} "
                   f"rows={sum(EXPECTED_ROWS.values())} primary_keys={count}")
        if receipt not in {line.strip() for line in output.splitlines()}:
            raise ValueError("The server did not confirm completion. Run verify before another init.")
        print(receipt)
        return 0
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
