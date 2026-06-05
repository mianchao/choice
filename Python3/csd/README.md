# CSD股票数据获取程序

## 功能说明

本程序用于通过EmQuantAPI的csd方法获取股票历史数据，并将数据保存到日志文件和数据库中。

### 主要功能
- 获取沪深股票的开盘价、收盘价、最高价、最低价数据
- 支持单只股票和多只股票的数据获取
- 将原始数据保存到logs目录下的JSON文件
- 将处理后的数据插入到MySQL数据库的stock_daily_quote表
- 自动处理数据插入和更新（基于股票代码和交易日期的唯一约束）

## 使用方法

### 运行程序
```bash
cd /Users/jia/Downloads/choice/Demo_Python/Python3/csd
python3 csd_stock_data.py
```

### 登录信息
运行程序时会提示输入EmQuantAPI的用户名和密码：
```
请输入用户名: [您的用户名]
请输入密码: [您的密码]
```

## 数据获取配置

### cmd1: 沪深股票数据
- 股票代码: `600332.SH`
- 指标: `OPEN,CLOSE,HIGH,LOW`
- 日期范围: `2026-03-04` 至 `2026-06-04`
- 参数: `period=1,adjustflag=3,curtype=1,order=1,market=CNSESH`

### cmd2: 全球股票数据
- 股票代码: `002507.SZ,002156.SZ`
- 指标: `OPEN,CLOSE,HIGH,LOW`
- 日期范围: `2026-03-04` 至 `2026-06-04`
- 参数: `period=1,adjustflag=3,curtype=1,order=1,market=CNSESH`

## 输出文件

### 日志文件
程序会在`../logs/`目录下生成JSON格式的日志文件：
- `csd_cmd1_[timestamp].json` - cmd1的数据日志
- `csd_cmd2_[timestamp].json` - cmd2的数据日志

日志文件包含以下信息：
- 时间戳
- 股票代码列表
- 指标列表
- 日期列表
- 原始数据

### 数据库
数据会自动插入到`stock_daily_quote`表中，包含以下字段：
- `code`: 股票代码
- `trade_date`: 交易日期
- `open`: 开盘价
- `high`: 最高价
- `low`: 最低价
- `close`: 收盘价
- `pre_close`: 昨收价
- `change`: 涨跌额
- `pct_change`: 涨跌幅
- `volume`: 成交量
- `amount`: 成交额
- `turnover`: 换手率
- `avg_price`: 均价
- `create_time`: 创建时间
- `update_time`: 更新时间

## 数据处理逻辑

1. **数据获取**: 通过EmQuantAPI的csd方法获取原始数据
2. **日志记录**: 将原始数据保存为JSON文件
3. **数据转换**: 将csd数据格式转换为数据库表格式
4. **数据插入**: 
   - 检查记录是否已存在（基于code和trade_date）
   - 如果存在则更新记录
   - 如果不存在则插入新记录
5. **结果统计**: 显示成功和失败的记录数量

## 依赖项

- EmQuantAPI
- pymysql
- data模块（数据库操作）

## 注意事项

1. 确保MySQL数据库连接配置正确（在`data/config.py`中）
2. 确保`stock_daily_quote`表已创建
3. 确保有有效的EmQuantAPI账号和网络连接
4. 程序运行时会自动创建logs目录