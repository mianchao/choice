from stock_daily_quote import StockDailyQuote


def print_separator(title):
    print(f"\n{'='*60}")
    print(f" {title}")
    print(f"{'='*60}")


def print_record(record):
    if record:
        for key, value in record.items():
            print(f"  {key}: {value}")
    else:
        print("  记录为空")


def main():
    stock_quote = StockDailyQuote()

    print_separator("1. 插入单条记录")
    new_record = {
        'code': '600000.SH',
        'trade_date': '2024-01-15',
        'open': 15.20,
        'high': 15.50,
        'low': 15.10,
        'close': 15.35,
        'pre_close': 15.18,
        'change': 0.17,
        'pct_change': 1.12,
        'volume': 12500000,
        'amount': 191875000.00,
        'turnover': 2.35,
        'avg_price': 15.3496
    }
    insert_id = stock_quote.insert(new_record)
    print(f"插入成功，ID: {insert_id}")

    print_separator("2. 批量插入记录")
    batch_records = [
        {
            'code': '600000.SH',
            'trade_date': '2024-01-16',
            'open': 15.40,
            'high': 15.60,
            'low': 15.25,
            'close': 15.45,
            'pre_close': 15.35,
            'change': 0.10,
            'pct_change': 0.65,
            'volume': 10800000,
            'amount': 166860000.00,
            'turnover': 2.01,
            'avg_price': 15.45
        },
        {
            'code': '000001.SZ',
            'trade_date': '2024-01-15',
            'open': 10.80,
            'high': 11.00,
            'low': 10.70,
            'close': 10.92,
            'pre_close': 10.75,
            'change': 0.17,
            'pct_change': 1.58,
            'volume': 25600000,
            'amount': 279552000.00,
            'turnover': 3.20,
            'avg_price': 10.92
        },
        {
            'code': '000001.SZ',
            'trade_date': '2024-01-16',
            'open': 10.95,
            'high': 11.15,
            'low': 10.90,
            'close': 11.08,
            'pre_close': 10.92,
            'change': 0.16,
            'pct_change': 1.47,
            'volume': 22400000,
            'amount': 248192000.00,
            'turnover': 2.80,
            'avg_price': 11.08
        }
    ]
    inserted_count = stock_quote.batch_insert(batch_records)
    print(f"批量插入成功，共插入 {inserted_count} 条记录")

    print_separator("3. 查询单条记录（按ID）")
    record = stock_quote.get_by_id(insert_id)
    print_record(record)

    print_separator("4. 查询单条记录（按代码和日期）")
    record = stock_quote.get_by_code_date('600000.SH', '2024-01-16')
    print_record(record)

    print_separator("5. 查询某股票所有记录")
    records = stock_quote.get_by_code('600000.SH')
    print(f"共查询到 {len(records)} 条记录")
    for rec in records:
        print(f"  日期: {rec['trade_date']}, 收盘价: {rec['close']}, 涨跌幅: {rec['pct_change']}%")

    print_separator("6. 查询日期范围内的记录")
    records = stock_quote.get_by_date_range('2024-01-15', '2024-01-16')
    print(f"共查询到 {len(records)} 条记录")
    for rec in records:
        print(f"  股票: {rec['code']}, 日期: {rec['trade_date']}, 收盘价: {rec['close']}")

    print_separator("7. 查询所有记录（限制5条）")
    records = stock_quote.get_all(limit=5)
    print(f"共查询到 {len(records)} 条记录")
    for rec in records:
        print(f"  ID: {rec['id']}, 股票: {rec['code']}, 日期: {rec['trade_date']}, 收盘价: {rec['close']}")

    print_separator("8. 更新记录（按ID）")
    update_data = {
        'close': 15.40,
        'change': 0.22,
        'pct_change': 1.43
    }
    updated_count = stock_quote.update(insert_id, update_data)
    print(f"更新成功，影响 {updated_count} 条记录")
    
    record = stock_quote.get_by_id(insert_id)
    print("更新后的记录:")
    print_record(record)

    print_separator("9. 更新记录（按代码和日期）")
    update_data = {
        'high': 15.65,
        'low': 15.20
    }
    updated_count = stock_quote.update_by_code_date('600000.SH', '2024-01-16', update_data)
    print(f"更新成功，影响 {updated_count} 条记录")

    print_separator("10. 检查记录是否存在")
    exists = stock_quote.exists('600000.SH', '2024-01-15')
    print(f"600000.SH 2024-01-15 是否存在: {exists}")
    
    exists = stock_quote.exists('600000.SH', '2025-01-01')
    print(f"600000.SH 2025-01-01 是否存在: {exists}")

    print_separator("11. 统计记录数")
    total_count = stock_quote.count()
    print(f"总记录数: {total_count}")
    
    code_count = stock_quote.count('000001.SZ')
    print(f"000001.SZ 的记录数: {code_count}")

    print_separator("12. 删除记录（按代码和日期）")
    deleted_count = stock_quote.delete_by_code_date('000001.SZ', '2024-01-16')
    print(f"删除成功，影响 {deleted_count} 条记录")

    print_separator("13. 删除记录（按ID）")
    deleted_count = stock_quote.delete_by_id(insert_id)
    print(f"删除成功，影响 {deleted_count} 条记录")

    print_separator("14. 最终统计")
    total_count = stock_quote.count()
    print(f"最终总记录数: {total_count}")

    print("\n" + "="*60)
    print(" CRUD 示例程序执行完成！")
    print("="*60)


if __name__ == "__main__":
    main()
