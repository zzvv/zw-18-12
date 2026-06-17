-- 迁移脚本：为 dispatch_orders 表添加 fuel_amount 字段
-- 执行日期: 2024-06-17
-- 说明: 添加加油量字段用于计算真实平均油耗（升/百公里）

-- 检查列是否已存在，不存在则添加
SET @dbname = DATABASE();
SET @tablename = 'dispatch_orders';
SET @columnname = 'fuel_amount';
SET @preparedStatement = (SELECT IF(
  (
    SELECT COUNT(*) FROM INFORMATION_SCHEMA.COLUMNS
    WHERE
      (table_schema = @dbname)
      AND (table_name = @tablename)
      AND (column_name = @columnname)
  ) > 0,
  'SELECT 1',
  CONCAT('ALTER TABLE ', @tablename, ' ADD COLUMN ', @columnname, ' DECIMAL(8,2) DEFAULT 0 AFTER end_mileage')
));
PREPARE alterIfNotExists FROM @preparedStatement;
EXECUTE alterIfNotExists;
DEALLOCATE PREPARE alterIfNotExists;
