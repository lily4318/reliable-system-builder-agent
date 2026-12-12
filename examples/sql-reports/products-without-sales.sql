-- Coded products with no matching sales line. Return one row per eligible product.
SELECT p.Id, p.ProductNo
FROM dbo.Products AS p
WHERE NULLIF(LTRIM(RTRIM(p.ProductNo)), '') IS NOT NULL
  AND NOT EXISTS (
      SELECT 1
      FROM dbo.SalesDetail AS d
      WHERE d.ProductNo = p.ProductNo
  )
ORDER BY p.Id;
