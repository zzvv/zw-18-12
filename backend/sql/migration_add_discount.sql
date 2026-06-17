-- 迁移脚本：为 maintenance_records 和 expenses 表添加折扣和实付金额字段
-- 执行日期: 2024-06-17
-- 说明: 添加折扣金额(discount)和实付金额(paid_amount)字段

-- ============================================================
-- 为 maintenance_records 表添加字段
-- ============================================================

-- 添加 discount 字段
SET @dbname = DATABASE();
SET @tablename = 'maintenance_records';
SET @columnname = 'discount';
SET @preparedStatement = (SELECT IF(
  (
    SELECT COUNT(*) FROM INFORMATION_SCHEMA.COLUMNS
    WHERE
      (table_schema = @dbname)
      AND (table_name = @tablename)
      AND (column_name = @columnname)
  ) > 0,
  'SELECT 1',
  CONCAT('ALTER TABLE ', @tablename, ' ADD COLUMN ', @columnname, ' DECIMAL(10,2) DEFAULT 0 AFTER cost')
);
PREPARE alterIfNotExists FROM @preparedStatement;
EXECUTE alterIfNotExists;
DEALLOCATE PREPARE alterIfNotExists;

-- 添加 paid_amount 字段
SET @columnname = 'paid_amount';
SET @preparedStatement = (SELECT IF(
  (
    SELECT COUNT(*) FROM INFORMATION_SCHEMA.COLUMNS
    WHERE
      (table_schema = @dbname)
      AND (table_name = @tablename)
      AND (column_name = @columnname)
  ) > 0,
  'SELECT 1',
  CONCAT('ALTER TABLE ', @tablename, ' ADD COLUMN ', @columnname, ' DECIMAL(10,2) DEFAULT 0 AFTER discount')
);
PREPARE alterIfNotExists FROM @preparedStatement;
EXECUTE alterIfNotExists;
DEALLOCATE PREPARE alterIfNotExists;

-- ============================================================
-- 为 expenses 表添加字段
-- ============================================================

SET @tablename = 'expenses';
SET @columnname = 'discount';
SET @preparedStatement = (SELECT IF(
  (
    SELECT COUNT(*) FROM INFORMATION_SCHEMA.COLUMNS
    WHERE
      (table_schema = @dbname)
      AND (table_name = @tablename)
      AND (column_name = @columnname)
  ) > 0,
  'SELECT 1',
  CONCAT('ALTER TABLE ', @tablename, ' ADD COLUMN ', @columnname, ' DECIMAL(10,2) DEFAULT 0 AFTER amount')
);
PREPARE alterIfNotExists FROM @preparedStatement;
EXECUTE alterIfNotExists;
DEALLOCATE PREPARE alterIfNotExists;

-- 添加 paid_amount 字段
SET @columnname = 'paid_amount';
SET @preparedStatement = (SELECT IF(
  (
    SELECT COUNT(*) FROM INFORMATION_SCHEMA.COLUMNS
    WHERE
      (table_schema = @dbname)
      AND (table_name = @tablename)
      AND (column_name = @columnname)
  ) > 0,
  'SELECT 1',
  CONCAT('ALTER TABLE ', @tablename, ' ADD COLUMN ', @columnname, ' DECIMAL(10,2) DEFAULT 0 AFTER discount')
);
PREPARE alterIfNotExists FROM @preparedStatement;
EXECUTE alterIfNotExists;
DEALLOCATE PREPARE alterIfNotExists;

-- ============================================================
-- 数据修复：更新已有记录的 paid_amount = cost/amount - discount
-- （对于已有数据，discount 默认为 0，paid_amount = cost/amount
-- ============================================================

-- 更新 maintenance_records 实付金额
UPDATE maintenance_records SET paid_amount = cost - IFNULL(discount, 0) WHERE paid_amount = 0 AND cost > 0;

-- 更新 expenses 实付金额
UPDATE expenses SET paid_amount = amount - IFNULL(discount, 0) WHERE paid_amount = 0 AND amount > 0;
