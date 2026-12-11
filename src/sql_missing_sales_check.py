"""Rehearse the missing-sales report on an empty SQL Server database, rolling each case back."""
import argparse
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


REPORT = Path(__file__).resolve().parents[1] / "examples/sql-reports/products-without-sales.sql"
NOT_IN = """SELECT p.Id, p.ProductNo
FROM dbo.Products AS p
WHERE NULLIF(LTRIM(RTRIM(p.ProductNo)), '') IS NOT NULL
  AND p.ProductNo NOT IN (SELECT d.ProductNo FROM dbo.SalesDetail AS d)
ORDER BY p.Id;"""
# Developer predictions, recorded before running the two queries on SQL Server.
PRODUCTS = ((33, "C"), (11, "A"), (55, ""), (22, "B"), (44, None), (66, "   "))
CASES = (
    # name, detail keys, expected report IDs, expected NOT IN IDs
    ("no-details", (), (11, 22, 33), (11, 22, 33)),
    ("one-match", ("B",), (11, 33), (11, 33)),
    ("duplicate-and-orphan", ("B", "B", "outside"), (11, 33), (11, 33)),
    ("same-plus-null", ("B", "B", "outside", None), (11, 33), ()),
    ("only-null", (None,), (11, 22, 33), ()),
    ("all-sold", ("A", "B", "C", None), (), ()),
)


def literal(value):
    return "NULL" if value is None else "'" + value.replace("'", "''") + "'"


def run_cases(server, database):
    report = REPORT.read_text(encoding="utf-8")
    products = ", ".join(f"({key}, {literal(code)})" for key, code in PRODUCTS)
    codes = dict(PRODUCTS)
    with TemporaryDirectory(prefix="sql312-") as folder:
        script = Path(folder) / "case.sql"
        for name, detail_keys, report_ids, not_in_ids in CASES:
            details = ", ".join(f"({literal(code)})" for code in detail_keys)
            seed = "INSERT dbo.SalesDetail VALUES " + details + ";" if details else ""
            # Existing databases and the lesson baseline are protected. Test objects are transactional.
            sql = f""":ON ERROR EXIT
SET NOCOUNT ON;
SET XACT_ABORT ON;
IF DB_ID() <= 4 OR DB_NAME() = N'sqldemo' OR EXISTS (SELECT 1 FROM sys.objects WHERE is_ms_shipped = 0)
    THROW 51312, 'Choose a dedicated empty exercise database.', 1;
BEGIN TRANSACTION;
CREATE TABLE dbo.Products (Id int NOT NULL PRIMARY KEY, ProductNo nvarchar(50) NULL);
CREATE TABLE dbo.SalesDetail (ProductNo nvarchar(50) NULL);
INSERT dbo.Products VALUES {products};
{seed}
PRINT 'REPORT';
{report}
PRINT 'NOT_IN';
{NOT_IN}
ROLLBACK TRANSACTION;
IF OBJECT_ID(N'dbo.Products') IS NOT NULL OR OBJECT_ID(N'dbo.SalesDetail') IS NOT NULL
    THROW 51313, 'Fixture cleanup failed.', 1;
PRINT 'END';
GO
"""
            script.write_bytes(sql.encode("utf-8-sig"))
            result = subprocess.run(
                ["sqlcmd", "-S", server, "-E", "-d", database, "-l", "15", "-b", "-V", "11",
                 "-x", "-f", "65001", "-h", "-1", "-W", "-s", "|", "-i", str(script)],
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=60,
            )
            output = result.stdout.decode("utf-8-sig", errors="replace").strip()
            if result.returncode:
                raise RuntimeError(output or f"sqlcmd exit {result.returncode}")
            expected = ["REPORT", *(f"{key}|{codes[key]}" for key in report_ids),
                        "NOT_IN", *(f"{key}|{codes[key]}" for key in not_in_ids), "END"]
            actual = [line.strip() for line in output.splitlines() if line.strip()]
            if actual != expected:
                raise ValueError(f"{name}: expected {expected}, got {actual}")
            print(f"{name}: report={list(report_ids)} not_in={list(not_in_ids)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--server", required=True)
    parser.add_argument("--empty-database", required=True)
    args = parser.parse_args()
    try:
        run_cases(args.server, args.empty_database)
    except (OSError, ValueError, RuntimeError, subprocess.TimeoutExpired) as exc:
        print(exc, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
